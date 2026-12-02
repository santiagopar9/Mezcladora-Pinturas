# -*- coding: utf-8 -*-
"""
Mezcladora de pinturas v12 en Fusion: importa el ensamble (60 piezas STEP, un componente por pieza, ya en su posicion de montaje) y,
si lo aceptas, lo ANIMA para ver como se mueve: las 3 ruedas dosificadoras (con su iman), la compuerta del SG90 (placa que corre 10 mm
con el brazo y el pasador girando) y la paleta del mezclador.

Como usarlo:
  1. Fusion > Utilities > Add-Ins > Scripts and Add-Ins (Shift+S) > pestana Scripts > "+" > "Script or add-in from device".
  2. Elige ESTA carpeta (mezcladora_v12_fusion; debe contener la subcarpeta piezas_step con los 60 .step).
  3. Selecciona el script y pulsa Run. Si el documento activo ya tiene las piezas importadas, solo anima.

Notas de honestidad (verificado / no verificado):
  - Los STEP vienen en mm y en coordenadas del modelo CadQuery (Z arriba). Fusion respeta esas coordenadas; si tu Fusion usa Y arriba,
    el ensamble se ve "acostado": es solo la vista (Preferences > General > Default modeling orientation = Z up).
  - La animacion mueve componentes con Occurrence.transform2 (sin joints ni restricciones): es una vista cinematica, no una simulacion.
    Los angulos y recorridos salen del modelo CadQuery (datos_anim); los ejes de las ruedas son los de cada modulo.
  - No se ha ejecutado este script dentro de Fusion antes de entregarlo; si algun paso falla, el mensaje de error dice cual.
"""
import adsk.core, adsk.fusion, traceback, os, glob, math, time

# ------------------------------------------------------------------------------------------------------------
# 1. DATOS DE MOVIMIENTO (mm; calculados con el modelo CadQuery v12, ver datos_anim_v11.py)
# ------------------------------------------------------------------------------------------------------------
MM = 0.1                         # la API de Fusion trabaja en centimetros: mm * 0.1
RUEDAS = {                       # eje de giro de cada rueda en coordenadas del mundo (origen mm, direccion unitaria)
    "R": {"origen": (41.5263, 28.0744, 173.08), "eje": (0.5, -0.866025, 0.0)},
    "G": {"origen": (-45.0763, 21.9256, 173.08), "eje": (0.5, 0.866025, 0.0)},
    "B": {"origen": (3.55, -50.0, 173.08), "eje": (-1.0, 0.0, 0.0)},
}
SERVO_EJE_XY = (42.0, -27.0)     # eje vertical del SG90 (mm, mundo)
CARRERA = 10.0                   # recorrido de la placa de la compuerta (mm, a lo largo de +X)
R_H = 9.0                        # radio del brazo del servo (mm)
PHI0 = 0.5890309702162739        # angulo del brazo con la compuerta cerrada (rad)
SENTIDO_BRAZO = -1.0             # el brazo gira en sentido horario (-) al abrir: comprobado en CadQuery (coincidencia 1,0 contra 0,70 del signo contrario)

FRAMES = 240                     # fotogramas por ciclo (puedes bajarlo si tu equipo va lento)
PAUSA_S = 0.02                   # pausa entre fotogramas

# ------------------------------------------------------------------------------------------------------------
def importar(app, ui, carpeta):
    """Importa todos los .step de piezas_step como componentes (sin transformacion: ya vienen en su sitio)."""
    archivos = sorted(glob.glob(os.path.join(carpeta, "piezas_step", "*.step")))
    if not archivos:
        ui.messageBox("No encontre archivos .step en:\n" + os.path.join(carpeta, "piezas_step"))
        return False
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design = adsk.fusion.Design.cast(app.activeProduct)
    design.designType = adsk.fusion.DesignTypes.DirectDesignType        # modelo directo: mas ligero para 60 piezas
    root = design.rootComponent
    imp = app.importManager
    n_ok, fallos = 0, []
    for f in archivos:
        nombre = os.path.splitext(os.path.basename(f))[0]
        try:
            opt = imp.createSTEPImportOptions(f)
            opt.isViewFit = False
            imp.importToTarget(opt, root)
            occ = root.occurrences.item(root.occurrences.count - 1)      # la ultima ocurrencia anadida es la pieza recien importada
            occ.component.name = nombre
            n_ok += 1
        except:
            fallos.append(nombre)
    app.activeViewport.fit()
    msg = "Importadas %d de %d piezas." % (n_ok, len(archivos))
    if fallos:
        msg += "\nFallaron: " + ", ".join(fallos)
    ui.messageBox(msg)
    return n_ok > 0

def mapa_ocurrencias(root):
    """Diccionario nombre de componente -> ocurrencia (solo del nivel raiz)."""
    d = {}
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        d[o.component.name] = o
    return d

def rot(angulo_rad, eje, origen_mm):
    """Matriz de rotacion de 'angulo_rad' alrededor de la recta (origen_mm, eje); el origen va de mm a cm."""
    m = adsk.core.Matrix3D.create()
    m.setToRotation(angulo_rad, adsk.core.Vector3D.create(*eje), adsk.core.Point3D.create(origen_mm[0] * MM, origen_mm[1] * MM, origen_mm[2] * MM))
    return m

def trasl(dx_mm, dy_mm=0.0, dz_mm=0.0):
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(dx_mm * MM, dy_mm * MM, dz_mm * MM)
    return m

def poner(occ, m):
    """Asigna la transformacion absoluta (respecto al raiz). transform2 es la propiedad actual; transform queda de respaldo."""
    try:
        occ.transform2 = m
    except:
        occ.transform = m

def animar(app, ui, root, ciclos=2):
    occ = mapa_ocurrencias(root)
    necesarias = ["rueda_R", "rueda_G", "rueda_B", "iman_R", "iman_G", "iman_B", "compuerta_placa", "sg90_brazo", "pasador", "paleta"]
    faltan = [n for n in necesarias if n not in occ]
    if faltan:
        ui.messageBox("Faltan componentes para animar: " + ", ".join(faltan) + "\n(Los nombres deben ser los de los STEP, p. ej. rueda_R.)")
        return
    # sentido y fase distintos por rueda para que se vea que son independientes
    fase = {"R": 0.0, "G": 1.0 / 3.0, "B": 2.0 / 3.0}
    for ciclo in range(ciclos):
        for k in range(FRAMES):
            t = k / float(FRAMES)                                   # 0..1 dentro del ciclo
            # ruedas + imanes: una vuelta completa por ciclo (cada una con su fase)
            for c, d in RUEDAS.items():
                ang = 2.0 * math.pi * ((t + fase[c]) % 1.0)
                m = rot(ang, d["eje"], d["origen"])
                poner(occ["rueda_" + c], m)
                poner(occ["iman_" + c], m)
            # compuerta: la placa va y vuelve 0 -> CARRERA -> 0; el brazo y el pasador giran alrededor del eje del servo
            u = CARRERA * (1.0 - abs(2.0 * t - 1.0))
            phi = math.asin(min(1.0, u / R_H - math.sin(PHI0)))     # angulo del brazo para ese avance
            poner(occ["compuerta_placa"], trasl(u))
            m_brazo = rot(SENTIDO_BRAZO * (phi + PHI0), (0, 0, 1), (SERVO_EJE_XY[0], SERVO_EJE_XY[1], 0.0))
            poner(occ["sg90_brazo"], m_brazo)
            poner(occ["pasador"], m_brazo)
            # paleta: 4 vueltas por ciclo alrededor del eje vertical del mezclador (x = y = 0)
            poner(occ["paleta"], rot(8.0 * math.pi * t, (0, 0, 1), (0.0, 0.0, 0.0)))
            adsk.doEvents()
            app.activeViewport.refresh()
            time.sleep(PAUSA_S)
    # al terminar, todo vuelve a la pose de ensamble (transformacion identidad)
    ident = adsk.core.Matrix3D.create()
    for n in necesarias:
        poner(occ[n], ident)
    app.activeViewport.refresh()

def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    try:
        carpeta = os.path.dirname(os.path.abspath(__file__))
        design = adsk.fusion.Design.cast(app.activeProduct)
        ya = design is not None and design.rootComponent.occurrences.count >= 50
        if not ya:
            if not importar(app, ui, carpeta):
                return
            design = adsk.fusion.Design.cast(app.activeProduct)
        r = ui.messageBox("Ensamble listo.\n\nAnimar ahora (ruedas, compuerta y paleta, 2 ciclos de ~%d fotogramas)?\nNo cambies de ventana mientras corre." % FRAMES,
                          "Mezcladora v12", adsk.core.MessageBoxButtonTypes.YesNoButtonType)
        if r == adsk.core.DialogResults.DialogYes:
            animar(app, ui, design.rootComponent)
            ui.messageBox("Animacion terminada. Las piezas volvieron a su pose de ensamble.")
    except:
        if ui:
            ui.messageBox("Error:\n" + traceback.format_exc())
