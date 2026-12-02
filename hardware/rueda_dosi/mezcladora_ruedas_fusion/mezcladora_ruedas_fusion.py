# -*- coding: utf-8 -*-
# Mezcladora de pepitas - version de RUEDAS - script de Autodesk Fusion.
#
# Primera vez (diseno vacio): importa el ensamble (67 cuerpos, ya de pie), fija la estructura y crea las uniones:
#   - Giro_rueda_R/G/B ........ rueda sobre el eje del NEMA 17 (revoluta)
#   - Giro_aspa_R/G/B ......... aspa enrasadora sobre su tornillo-eje (revoluta, engranada 100/24 con la rueda)
#   - Corredera_compuerta_R/G/B compuerta de llenado (deslizante, 9 mm)
#   - Giro_servo_R/G/B ........ brazo J de cada SG90 (revoluta, mueve la compuerta por yugo escoces)
#   - Giro_mezclador .......... aspas del vaso (revoluta)
#   - Corredera_compuerta_4 ... barra de salida del vaso (deslizante, 8 mm) y Giro_servo_4
# Despues (o si el diseno ya tiene las uniones): pide una receta "R,G,B" y anima la maquina completa:
#   compuerta abre -> la rueda avanza 7.2 grados por alveolo (4 pasos del NEMA) N veces, el aspa gira engranada ->
#   compuerta cierra -> la rueda sigue 25 alveolos hasta vaciarlos en la salida -> siguiente color ->
#   mezcla rapida -> servo 4 abre -> mezcla lenta (vaciado) -> servo 4 cierra.
# Fusion trabaja en cm y radianes. Los datos de cada union se midieron en el B-rep de CadQuery.
import math
import os
import traceback
import adsk.core
import adsk.fusion

CARPETA = os.path.dirname(os.path.abspath(__file__))
RUTA_STEP = os.path.join(os.path.dirname(CARPETA), "maquina_ruedas", "cad", "mezcladora_ruedas.step")
NOMBRE_DISENO = "Mezcladora_ruedas_completa"
TOL = 0.02          # cm

DATOS = {
 "uniones": [
  {
   "nombre": "Giro_rueda_R",
   "tipo": "rev",
   "movil": "R1_rueda_R",
   "fija": "R2_carcasa_R",
   "radio": 0.8,
   "centro": [
    1.15,
    40.1,
    -8.5
   ],
   "normal": [
    -1.0,
    0,
    -0.0
   ],
   "eje_esperado": [
    -1.0,
    0,
    -0.0
   ]
  },
  {
   "nombre": "Giro_aspa_R",
   "tipo": "rev",
   "movil": "R4_aspa_R",
   "fija": "R2_carcasa_R",
   "radio": 0.165,
   "centro": [
    0.75,
    45.926094,
    -10.620525
   ],
   "normal": [
    -1.0,
    0,
    -0.0
   ],
   "eje_esperado": [
    -1.0,
    0,
    -0.0
   ]
  },
  {
   "nombre": "Corredera_compuerta_R",
   "tipo": "desl",
   "movil": "R6_compuerta_R",
   "fija": "R2_carcasa_R",
   "centro": [
    0.33,
    45.7905,
    -8.39
   ],
   "normal": [
    1.0,
    0,
    0.0
   ],
   "dir_abrir": [
    -1.0,
    0,
    -0.0
   ]
  },
  {
   "nombre": "Giro_servo_R",
   "tipo": "rev",
   "movil": "J_brazo_R",
   "fija": "servo_SG90_R",
   "radio": 0.12,
   "centro": [
    -3.0,
    47.65,
    -7.55
   ],
   "normal": [
    0,
    1,
    0
   ],
   "eje_esperado": [
    0,
    1,
    0
   ]
  },
  {
   "nombre": "Giro_rueda_G",
   "tipo": "rev",
   "movil": "R1_rueda_G",
   "fija": "R2_carcasa_G",
   "radio": 0.8,
   "centro": [
    -7.936216,
    40.1,
    3.254071
   ],
   "normal": [
    0.5,
    0,
    0.866025
   ],
   "eje_esperado": [
    0.5,
    0,
    0.866025
   ]
  },
  {
   "nombre": "Giro_aspa_G",
   "tipo": "rev",
   "movil": "R4_aspa_G",
   "fija": "R2_carcasa_G",
   "radio": 0.165,
   "centro": [
    -9.572644,
    45.926094,
    4.660743
   ],
   "normal": [
    0.5,
    0,
    0.866025
   ],
   "eje_esperado": [
    0.5,
    0,
    0.866025
   ]
  },
  {
   "nombre": "Corredera_compuerta_G",
   "tipo": "desl",
   "movil": "R6_compuerta_G",
   "fija": "R2_carcasa_G",
   "centro": [
    -7.430953,
    45.7905,
    3.909212
   ],
   "normal": [
    -0.5,
    0,
    -0.866025
   ],
   "dir_abrir": [
    0.5,
    0,
    0.866025
   ]
  },
  {
   "nombre": "Giro_servo_G",
   "tipo": "rev",
   "movil": "J_brazo_G",
   "fija": "servo_SG90_G",
   "radio": 0.12,
   "centro": [
    -5.038492,
    47.65,
    6.373076
   ],
   "normal": [
    0,
    1,
    0
   ],
   "eje_esperado": [
    0,
    1,
    0
   ]
  },
  {
   "nombre": "Giro_rueda_B",
   "tipo": "rev",
   "movil": "R1_rueda_B",
   "fija": "R2_carcasa_B",
   "radio": 0.8,
   "centro": [
    6.786216,
    40.1,
    5.245929
   ],
   "normal": [
    0.5,
    0,
    -0.866025
   ],
   "eje_esperado": [
    0.5,
    0,
    -0.866025
   ]
  },
  {
   "nombre": "Giro_aspa_B",
   "tipo": "rev",
   "movil": "R4_aspa_B",
   "fija": "R2_carcasa_B",
   "radio": 0.165,
   "centro": [
    8.822644,
    45.926094,
    5.959781
   ],
   "normal": [
    0.5,
    0,
    -0.866025
   ],
   "eje_esperado": [
    0.5,
    0,
    -0.866025
   ]
  },
  {
   "nombre": "Corredera_compuerta_B",
   "tipo": "desl",
   "movil": "R6_compuerta_B",
   "fija": "R2_carcasa_B",
   "centro": [
    7.100953,
    45.7905,
    4.480788
   ],
   "normal": [
    -0.5,
    0,
    0.866025
   ],
   "dir_abrir": [
    0.5,
    0,
    -0.866025
   ]
  },
  {
   "nombre": "Giro_servo_B",
   "tipo": "rev",
   "movil": "J_brazo_B",
   "fija": "servo_SG90_B",
   "radio": 0.12,
   "centro": [
    8.038492,
    47.65,
    1.176924
   ],
   "normal": [
    0,
    1,
    0
   ],
   "eje_esperado": [
    0,
    1,
    0
   ]
  },
  {
   "nombre": "Giro_mezclador",
   "tipo": "rev",
   "movil": "D_mezclador",
   "fija": "B_base_inferior",
   "radio": 0.4,
   "centro": [
    0.0,
    19.9,
    -0.0
   ],
   "normal": [
    0,
    1,
    0
   ],
   "eje_esperado": [
    0,
    1,
    0
   ]
  },
  {
   "nombre": "Corredera_compuerta_4",
   "tipo": "desl",
   "movil": "I_barra_compuerta",
   "fija": "H_cubierta_inferior",
   "centro": [
    -0.0,
    17.3,
    1.09
   ],
   "normal": [
    0.0,
    0.0,
    -1.0
   ],
   "dir_abrir": [
    0.0,
    0.0,
    -1.0
   ]
  },
  {
   "nombre": "Giro_servo_4",
   "tipo": "rev",
   "movil": "J_brazo_4",
   "fija": "servo_SG90_4",
   "radio": 0.12,
   "centro": [
    1.85,
    18.9,
    4.9
   ],
   "normal": [
    0,
    1,
    0
   ],
   "eje_esperado": [
    0,
    1,
    0
   ]
  }
 ],
 "paso_alveolo_grados": 7.2,
 "relacion_aspa": 4.166666666666667,
 "compuerta": {
  "carrera_mm": 9.0,
  "r_brazo": 10.0,
  "phi_cerrada": -26.74368395040301,
  "phi_abierta": 26.74368395040301
 },
 "compuerta4": {
  "carrera_mm": 8.0,
  "r_brazo": 10.0,
  "phi_ensamble": 0.0,
  "phi_cerrada": 23.578178478201835,
  "phi_abierta": -23.578178478201835,
  "desp_ensamble_mm": -4.0
 },
 "alveolos_hasta_salida": 25,
 "rigidos": [
  [
   "R1_rueda_R",
   "eje_NEMA17_R"
  ],
  [
   "J_brazo_R",
   "horn_SG90_R"
  ],
  [
   "R1_rueda_G",
   "eje_NEMA17_G"
  ],
  [
   "J_brazo_G",
   "horn_SG90_G"
  ],
  [
   "R1_rueda_B",
   "eje_NEMA17_B"
  ],
  [
   "J_brazo_B",
   "horn_SG90_B"
  ],
  [
   "D_mezclador",
   "eje_motor_DC"
  ],
  [
   "J_brazo_4",
   "horn_SG90_4"
  ]
 ]
}


# ---------------------------------------------------------------- utilidades
def v3(l):
    return adsk.core.Vector3D.create(l[0], l[1], l[2])


def p3(l):
    return adsk.core.Point3D.create(l[0], l[1], l[2])


def buscar_occ(root, nombre):
    for i in range(root.allOccurrences.count):
        o = root.allOccurrences.item(i)
        if o.component.name == nombre:
            return o
    raise RuntimeError("no encuentro la pieza " + nombre)


def buscar_circulo(occ, u):
    """Borde circular del radio y normal pedidos; se toma el mas cercano al centro medido.
    Basta con que este sobre el mismo eje (desfase axial < 0.5 cm): la union solo necesita el eje."""
    c0, n0 = p3(u["centro"]), v3(u["normal"])
    mejor, dmin = None, 1e9
    for b in occ.bRepBodies:
        for e in b.edges:
            g = e.geometry
            if g.objectType != adsk.core.Circle3D.classType():
                continue
            if abs(g.radius - u["radio"]) > 0.005:
                continue
            n = g.normal
            n.normalize()
            if abs(abs(n.dotProduct(n0)) - 1) > 1e-3:
                continue
            d = g.center.distanceTo(c0)
            if d < dmin:
                mejor, dmin = e, d
    if mejor is None or dmin > 0.5:
        raise RuntimeError("no encuentro el circulo de la union " + u["nombre"])
    return mejor


def buscar_cara(occ, u):
    c0, n0 = p3(u["centro"]), v3(u["normal"])
    mejor, dmin = None, 1e9
    for b in occ.bRepBodies:
        for f in b.faces:
            g = f.geometry
            if g.objectType != adsk.core.Plane.classType():
                continue
            n = g.normal
            n.normalize()
            if abs(abs(n.dotProduct(n0)) - 1) > 1e-3:
                continue
            d = abs(g.origin.vectorTo(c0).dotProduct(n))          # distancia del punto al plano
            if d < TOL:
                cen = f.centroid
                dd = cen.distanceTo(c0)
                if dd < dmin:
                    mejor, dmin = f, dd
    if mejor is None:
        raise RuntimeError("no encuentro la cara de la union " + u["nombre"])
    return mejor


def crear_uniones(design, root):
    hechas = {}
    for u in DATOS["uniones"]:
        mov, fij = buscar_occ(root, u["movil"]), buscar_occ(root, u["fija"])
        if u["tipo"] == "rev":
            geo = adsk.fusion.JointGeometry.createByCurve(buscar_circulo(mov, u), adsk.fusion.JointKeyPointTypes.CenterKeyPoint)
        else:
            geo = adsk.fusion.JointGeometry.createByPlanarFace(buscar_cara(mov, u), None, adsk.fusion.JointKeyPointTypes.CenterKeyPoint)
        ji = root.asBuiltJoints.createInput(mov, fij, geo)
        if u["tipo"] == "rev":
            ji.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
        else:
            ji.setAsSliderJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
        j = root.asBuiltJoints.add(ji)
        j.name = u["nombre"]
        hechas[u["nombre"]] = j
    return hechas


def crear_rigidos(root):
    """Eje del NEMA con la rueda, brazo de serie del SG90 con J, eje del motor TT con el mezclador."""
    for g in DATOS["rigidos"]:
        col = adsk.core.ObjectCollection.create()
        for n in g:
            col.add(buscar_occ(root, n))
        rg = root.rigidGroups.add(col, False)
        rg.name = "Rigido_" + g[0]


def uniones_existentes(root):
    """Uniones ya creadas. Fusion las guarda en el componente comun de las dos piezas (el subensamble
    'mezcladora_ruedas'), no en la raiz, asi que se buscan en todos los componentes del diseno."""
    d = {}
    for c in root.parentDesign.allComponents:
        for i in range(c.asBuiltJoints.count):
            j = c.asBuiltJoints.item(i)
            d[j.name] = j
    return d


# ---------------------------------------------------------------- signos (el eje de cada union puede quedar al reves)
def _pos(occ, p):
    q = p.copy()
    q.transformBy(occ.transform2)
    return q


def signo(joint, u, occ):
    """+1 si un valor positivo de la union mueve la pieza en el sentido esperado (giro positivo alrededor de
    'eje_esperado' o avance en 'dir_abrir'); -1 si es al reves."""
    m = joint.jointMotion
    inv = occ.transform2.copy()
    inv.invert()
    if u["tipo"] == "rev":
        c, eje = p3(u["centro"]), v3(u["eje_esperado"])
        perp = v3([1, 0, 0]) if abs(eje.x) < 0.9 else v3([0, 1, 0])
        r = eje.crossProduct(perp)
        r.normalize()
        p = c.copy()
        p.translateBy(r)
        local = p.copy()
        local.transformBy(inv)
        m.rotationValue = 0.2
        adsk.doEvents()
        q = _pos(occ, local)
        m.rotationValue = 0.0
        a, b = c.vectorTo(p), c.vectorTo(q)
        return 1 if a.crossProduct(b).dotProduct(eje) > 0 else -1
    else:
        d0 = occ.transform2.translation
        m.slideValue = 0.1
        adsk.doEvents()
        d1 = occ.transform2.translation
        m.slideValue = 0.0
        d1.subtract(d0)
        return 1 if d1.dotProduct(v3(u["dir_abrir"])) > 0 else -1


# ---------------------------------------------------------------- animacion
class Animador:
    def __init__(self, app, root, uniones):
        self.app, self.vp = app, app.activeViewport
        self.j = uniones
        self.s = {}
        porNombre = {u["nombre"]: u for u in DATOS["uniones"]}
        for n, j in uniones.items():
            u = porNombre[n]
            self.s[n] = signo(j, u, buscar_occ(root, u["movil"]))
        self.ang_rueda = {"R": 0.0, "G": 0.0, "B": 0.0}
        self.ang_mez = 0.0

    def refrescar(self):
        adsk.doEvents()
        self.vp.refresh()

    def rev(self, nombre, grados):
        self.j[nombre].jointMotion.rotationValue = self.s[nombre] * math.radians(grados)

    def desl(self, nombre, mm):
        self.j[nombre].jointMotion.slideValue = self.s[nombre] * mm / 10.0

    def compuerta(self, c, f):
        """f = 0 cerrada, 1 abierta. La compuerta avanza f * 9 mm y el brazo J gira lo que pide el yugo escoces."""
        k = DATOS["compuerta"]
        s = f * k["carrera_mm"]
        phi = math.degrees(math.asin((s - k["carrera_mm"] / 2) / k["r_brazo"]))
        self.desl("Corredera_compuerta_" + c, s)
        self.rev("Giro_servo_" + c, phi - k["phi_cerrada"])

    def compuerta4(self, f):
        k = DATOS["compuerta4"]
        desp = -f * k["carrera_mm"]                                   # 0 cerrada, -8 abierta (hacia el centro)
        phi = math.degrees(math.asin((desp + k["carrera_mm"] / 2) / k["r_brazo"]))
        self.desl("Corredera_compuerta_4", -(desp - k["desp_ensamble_mm"]))
        self.rev("Giro_servo_4", phi - k["phi_ensamble"])

    def rueda(self, c, grados):
        self.ang_rueda[c] += grados
        self.rev("Giro_rueda_" + c, self.ang_rueda[c])
        self.rev("Giro_aspa_" + c, -self.ang_rueda[c] * DATOS["relacion_aspa"])

    def mezclar(self, vueltas, cuadros):
        for i in range(cuadros):
            self.ang_mez += 360.0 * vueltas / cuadros
            self.rev("Giro_mezclador", self.ang_mez % 360.0)
            self.refrescar()

    def lote(self, n):
        paso = DATOS["paso_alveolo_grados"]
        self.compuerta4(0.0)
        for c in "RGB":
            self.compuerta(c, 0.0)
        self.refrescar()
        for c, N in zip("RGB", n):
            if N <= 0:
                continue                                   # un color en 0 ni abre su compuerta ni mueve su rueda
            for i in range(1, 7):
                self.compuerta(c, i / 6.0)
                self.refrescar()
            for k in range(N):                             # llenado: un alveolo por paso
                for sub in (0.5, 0.5):
                    self.rueda(c, paso * sub)
                    self.refrescar()
            for i in range(5, -1, -1):
                self.compuerta(c, i / 6.0)
                self.refrescar()
            for k in range(DATOS["alveolos_hasta_salida"]):   # la ultima pepita llega a la salida (theta -90)
                self.rueda(c, paso)
                self.refrescar()
        self.mezclar(4, 40)                                 # mezcla rapida
        for i in range(1, 9):
            self.compuerta4(i / 8.0)
            self.refrescar()
        self.mezclar(1, 24)                                 # vaciado lento
        for i in range(7, -1, -1):
            self.compuerta4(i / 8.0)
            self.refrescar()


# ---------------------------------------------------------------- colores -> receta de pepitas
COLORES = {
    "rojo": (255, 0, 0), "verde": (0, 255, 0), "azul": (0, 0, 255),
    "cian": (0, 255, 255), "turquesa": (0, 255, 255), "magenta": (255, 0, 255), "amarillo": (255, 255, 0),
    "naranja": (255, 128, 0), "gris": (128, 128, 128), "blanco": (255, 255, 255),
    "rosado": (255, 128, 192), "rosa": (255, 128, 192), "morado": (128, 0, 255), "violeta": (128, 0, 255),
    "lima": (128, 255, 0), "cafe": (128, 64, 0), "marron": (128, 64, 0),
}


def receta(texto, total_defecto=50):
    """Convierte 'cian 20', '#FF8000', '200,100,50 30' en (pepitas R,G,B, rgb).
    Las pepitas de cada canal son proporcionales a su intensidad (metodo del resto mayor, para que sumen exacto)
    y un color en 0 no lleva pepitas (su rueda ni se mueve). Maximo 50 por color (una rueda de 50 alveolos)."""
    partes = texto.strip().lower().replace(";", ",").split()
    total = total_defecto
    if len(partes) > 1 and partes[-1].isdigit():
        total = max(1, min(150, int(partes.pop())))
    clave = " ".join(partes)
    if clave in COLORES:
        rgb = COLORES[clave]
    elif clave.startswith("#") and len(clave) == 7:
        rgb = tuple(int(clave[i:i + 2], 16) for i in (1, 3, 5))
    elif "," in clave:
        rgb = tuple(max(0, min(255, int(x))) for x in clave.replace(" ", "").split(",")[:3])
    else:
        raise ValueError("no conozco el color '%s'" % texto)
    s = float(sum(rgb))
    if s == 0:
        raise ValueError("el negro no se puede mezclar con pepitas R, G, B")
    exacto = [total * c / s for c in rgb]
    n = [int(e) for e in exacto]
    for i in sorted(range(3), key=lambda k: exacto[k] - n[k], reverse=True)[:total - sum(n)]:
        n[i] += 1
    return [min(50, x) for x in n], rgb


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        uniones = uniones_existentes(design.rootComponent) if design else {}
        if "Giro_rueda_R" not in uniones:
            # ---------- construir
            doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
            design = adsk.fusion.Design.cast(app.activeProduct)
            design.designType = adsk.fusion.DesignTypes.ParametricDesignType
            root = design.rootComponent
            if not os.path.exists(RUTA_STEP):
                raise RuntimeError("no encuentro el STEP: " + RUTA_STEP)
            app.importManager.importToTarget(app.importManager.createSTEPImportOptions(RUTA_STEP), root)
            moviles = set(u["movil"] for u in DATOS["uniones"]) | set(p for g in DATOS["rigidos"] for p in g)
            for i in range(root.allOccurrences.count):              # la estructura queda fija; las piezas moviles no
                o = root.allOccurrences.item(i)
                o.isGrounded = o.component.name not in moviles
            uniones = crear_uniones(design, root)
            crear_rigidos(root)
            cam = app.activeViewport.camera
            cam.viewOrientation = adsk.core.ViewOrientations.IsoTopRightViewOrientation
            cam.isFitView = True
            app.activeViewport.camera = cam
            app.activeViewport.fit()
            ui.messageBox("Mezcladora de ruedas armada: %d cuerpos y %d uniones.\n\n"
                          "Guarde con Ctrl+S como %s.\nVuelva a ejecutar este script para animarla otra vez."
                          % (sum(1 for i in range(root.allOccurrences.count) if root.allOccurrences.item(i).childOccurrences.count == 0),
                             len(uniones), NOMBRE_DISENO))
        root = design.rootComponent
        txt, cancelado = ui.inputBox(
            "Escriba el color que quiere:\n"
            "  - un nombre: rojo, verde, azul, cian, magenta,\n"
            "    amarillo, naranja, gris, blanco, rosado, morado, lima\n"
            "  - un hex: #FF8000\n"
            "  - o R,G,B de 0 a 255: 200,100,50\n"
            "Al final puede poner cuantas pepitas (por defecto 50).\n"
            "Ejemplos:  cian 20    gris    #FF8000 30",
            "Pedir un color a la mezcladora", "cian 20")
        if cancelado:
            return
        n, rgb = receta(txt)
        if ui.messageBox("Color pedido: %s\nRGB aproximado: %s\nPepitas -> R: %d   G: %d   B: %d   (total %d)\n\nAnimar la mezcla?"
                         % (txt, rgb, n[0], n[1], n[2], sum(n)), "Receta", adsk.core.MessageBoxButtonTypes.OKCancelButtonType) != adsk.core.DialogResults.DialogOK:
            return
        Animador(app, root, uniones).lote(n)
    except Exception:
        if ui:
            ui.messageBox("Error:\n" + traceback.format_exc())
