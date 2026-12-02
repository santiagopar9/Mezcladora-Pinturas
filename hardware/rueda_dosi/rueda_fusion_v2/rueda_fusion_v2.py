# -*- coding: utf-8 -*-
# Pieza A v2 - Rueda dosificadora de pepitas (4.5 mm) para motor 28BYJ-48 - Autodesk Fusion (API Python).
# Una pieza por script. Todas las dimensiones en mm; se convierten a cm porque la API
# interna de Fusion trabaja en centimetros (funcion mm()).
#
# Convencion de holguras (skill de tolerancias): la holgura se suma al DIAMETRO.
#   diametro_agujero = diametro_nominal + holgura
#
# Sistema de coordenadas del componente: origen en el centro de la rueda, Z hacia arriba.
#   z = 0 .. E          disco (cara inferior en z = 0, la que mira a la placa fija)
#   z = E .. E+H_HUB    cubo (aqui entra el eje del motor)
#   celda 0 y muesca de origen en +X; el prisionero M3 apunta a +Y.
#   Los dos planos del eje del motor quedan perpendiculares a Y (en y = +-PLANOS_BORE/2).
#
# Valores de referencia (VOLUMEN_ESPERADO_MM3, CAJA_ESPERADA_MM) calculados en CadQuery (B-rep exacto).

import math
import traceback

import adsk.core
import adsk.fusion

# ---------------------------------------------------------------------
# 1. PARAMETROS DE LA PIEZA (editar aqui)
# ---------------------------------------------------------------------
NOMBRE_PIEZA = "Pieza_A_Rueda_Dosificadora_v2"

# --- Pepita y celdas ---
D_PEPITA = 4.5          # diametro de la pepita (dato del usuario)
HOL_PEPITA = 0.7        # holgura diametral de la celda: PROPUESTO, no esta en la tabla de la skill
E = 5.0                 # espesor de la rueda = alto de la celda (D_PEPITA + 0.5)
N = 12                  # numero de celdas (30 grados por celda)
RC = 14.5               # radio del circulo de centros de las celdas
R_RUEDA = 21.0          # radio exterior de la rueda (diametro 42)
CHAFLAN = 0.4           # chaflan de entrada en el borde superior de cada celda

# --- Motor 28BYJ-48: valores TIPICOS de hoja de datos, VERIFICAR con calibrador ---
D_EJE = 5.0             # diametro del eje
PLANOS_EJE = 3.0        # distancia entre los dos planos del eje (eje de doble D)
HOL_PRESS = 0.075       # holgura press-fit (valor por defecto de la skill)

# --- Cubo y prisionero ---
D_HUB = 14.0            # diametro del cubo
H_HUB = 8.0             # altura del cubo sobre el disco
D_M3_ROSCA = 2.85       # rosca directa M3 en plastico (valor del usuario)

# --- Muesca de origen (fotointerruptor, opcional) ---
MUESCA_ANCHO = 3.0
MUESCA_PROF = 1.5

# Derivados
D_CELDA = D_PEPITA + HOL_PEPITA          # 5.2 mm
D_BORE = D_EJE + HOL_PRESS               # 5.075 mm (parte circular del agujero)
PLANOS_BORE = PLANOS_EJE + HOL_PRESS     # 3.075 mm (distancia entre planos del agujero)
Z_PRIS = E + H_HUB / 2.0                 # altura del eje del prisionero (9.0 mm)

# Area del agujero con doble D (circulo recortado a |y| <= PLANOS_BORE/2), para elegir el perfil correcto
_r = D_BORE / 2.0
_h = PLANOS_BORE / 2.0
AREA_BORE_MM2 = 2.0 * (_h * math.sqrt(_r ** 2 - _h ** 2) + _r ** 2 * math.asin(_h / _r))

# Valores de referencia calculados en CadQuery (B-rep exacto) para comparar con Fusion
VOLUMEN_ESPERADO_MM3 = 6621.5
CAJA_ESPERADA_MM = (41.95, 42.00, 13.00)   # x, y, z (la muesca en +X recorta 0.05 mm)


def mm(valor_mm):
    """Convierte mm a cm (unidad interna de la API de Fusion)."""
    return valor_mm / 10.0


def crear_parametro_usuario(design, nombre, valor_mm, comentario):
    """Crea o actualiza un parametro de usuario en mm (para consultar/reajustar tras imprimir)."""
    params = design.userParameters
    existente = params.itemByName(nombre)
    expresion = "%s mm" % valor_mm
    if existente:
        existente.expression = expresion
    else:
        params.add(nombre, adsk.core.ValueInput.createByString(expresion), "mm", comentario)


def valor_cm(valor_mm):
    """ValueInput en cm a partir de mm."""
    return adsk.core.ValueInput.createByReal(mm(valor_mm))


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent

        # --- 2. Parametros de usuario (documentan las cotas y holguras aplicadas) ---
        crear_parametro_usuario(design, "d_pepita", D_PEPITA, "Diametro de la pepita")
        crear_parametro_usuario(design, "hol_pepita", HOL_PEPITA, "Holgura diametral celda-pepita (propuesto)")
        crear_parametro_usuario(design, "d_celda", D_CELDA, "Diametro de la celda = d_pepita + hol_pepita")
        crear_parametro_usuario(design, "hol_press", HOL_PRESS, "Holgura press-fit eje")
        crear_parametro_usuario(design, "d_bore", D_BORE, "Agujero del eje = 5 + hol_press")
        crear_parametro_usuario(design, "planos_bore", PLANOS_BORE, "Distancia entre planos del agujero = 3 + hol_press")
        crear_parametro_usuario(design, "d_M3_rosca", D_M3_ROSCA, "Rosca directa M3 en plastico")

        # --- 3. Componente propio ---
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        comp = occ.component
        comp.name = NOMBRE_PIEZA
        extrudes = comp.features.extrudeFeatures
        origen = adsk.core.Point3D.create(0, 0, 0)

        # --- 4. Disco de la rueda (cuerpo nuevo) ---
        sk = comp.sketches.add(comp.xYConstructionPlane)
        sk.name = "Disco"
        sk.sketchCurves.sketchCircles.addByCenterRadius(origen, mm(R_RUEDA))
        entrada = extrudes.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        entrada.setDistanceExtent(False, valor_cm(E))
        cuerpo = extrudes.add(entrada).bodies.item(0)
        cuerpo.name = NOMBRE_PIEZA

        # --- 5. Cubo: sketch en un plano desplazado E mm sobre XY, unido al disco ---
        entrada_plano = comp.constructionPlanes.createInput()
        entrada_plano.setByOffset(comp.xYConstructionPlane, valor_cm(E))
        plano_cubo = comp.constructionPlanes.add(entrada_plano)
        sk = comp.sketches.add(plano_cubo)
        sk.name = "Cubo"
        sk.sketchCurves.sketchCircles.addByCenterRadius(origen, mm(D_HUB / 2.0))
        entrada = extrudes.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.JoinFeatureOperation)
        entrada.setDistanceExtent(False, valor_cm(H_HUB))
        extrudes.add(entrada)

        # --- 6. Agujero del eje con doble D (pasante por disco y cubo): interfaz press-fit ---
        # Se dibuja el circulo de D_BORE y dos lineas en y = +-PLANOS_BORE/2 que lo cruzan;
        # el perfil central (entre las dos lineas) es el agujero con doble D.
        sk = comp.sketches.add(comp.xYConstructionPlane)
        sk.name = "Agujero_eje_doble_D"
        sk.sketchCurves.sketchCircles.addByCenterRadius(origen, mm(D_BORE / 2.0))
        ext = D_BORE / 2.0 + 1.0   # las lineas sobresalen 1 mm del circulo
        for signo_y in (1.0, -1.0):
            sk.sketchCurves.sketchLines.addByTwoPoints(
                adsk.core.Point3D.create(-mm(ext), mm(signo_y * PLANOS_BORE / 2.0), 0),
                adsk.core.Point3D.create(mm(ext), mm(signo_y * PLANOS_BORE / 2.0), 0))
        # perfil cuyo area (cm2) es la mas cercana al area esperada de la doble D
        area_objetivo_cm2 = AREA_BORE_MM2 / 100.0
        mejor = None
        mejor_dif = None
        for i in range(sk.profiles.count):
            area = sk.profiles.item(i).areaProperties().area
            dif = abs(area - area_objetivo_cm2)
            if mejor is None or dif < mejor_dif:
                mejor, mejor_dif = sk.profiles.item(i), dif
        entrada = extrudes.createInput(mejor, adsk.fusion.FeatureOperations.CutFeatureOperation)
        entrada.setDistanceExtent(False, valor_cm(E + H_HUB))
        extrudes.add(entrada)

        # --- 7. Celdas pasantes: N circulos sobre el circulo de radio RC ---
        sk = comp.sketches.add(comp.xYConstructionPlane)
        sk.name = "Celdas"
        for i in range(N):
            ang = math.radians(i * 360.0 / N)
            centro = adsk.core.Point3D.create(mm(RC * math.cos(ang)), mm(RC * math.sin(ang)), 0)
            sk.sketchCurves.sketchCircles.addByCenterRadius(centro, mm(D_CELDA / 2.0))
        perfiles = adsk.core.ObjectCollection.create()
        for i in range(sk.profiles.count):
            perfiles.add(sk.profiles.item(i))
        entrada = extrudes.createInput(perfiles, adsk.fusion.FeatureOperations.CutFeatureOperation)
        entrada.setDistanceExtent(False, valor_cm(E))
        extrudes.add(entrada)

        # --- 8. Chaflan de entrada en el borde superior de cada celda (opcional) ---
        try:
            aristas = adsk.core.ObjectCollection.create()
            for arista in cuerpo.edges:
                circulo = adsk.core.Circle3D.cast(arista.geometry)
                if circulo is None:
                    continue
                es_celda = abs(circulo.radius - mm(D_CELDA / 2.0)) < 1e-4
                esta_arriba = abs(circulo.center.z - mm(E)) < 1e-4
                if es_celda and esta_arriba:
                    aristas.add(arista)
            chaflanes = comp.features.chamferFeatures
            entrada_ch = chaflanes.createInput2()
            entrada_ch.chamferEdgeSets.addEqualDistanceChamferEdgeSet(aristas, valor_cm(CHAFLAN), True)
            chaflanes.add(entrada_ch)
            aviso_chaflan = "chaflanes: %d aristas" % aristas.count
        except Exception:
            aviso_chaflan = "chaflanes: NO aplicados (opcional); %s" % traceback.format_exc().splitlines()[-1]

        # --- 9. Muesca de origen en +X, alineada con la celda 0 ---
        sk = comp.sketches.add(comp.xYConstructionPlane)
        sk.name = "Muesca_origen"
        sk.sketchCurves.sketchLines.addTwoPointRectangle(
            adsk.core.Point3D.create(mm(R_RUEDA - MUESCA_PROF), -mm(MUESCA_ANCHO / 2.0), 0),
            adsk.core.Point3D.create(mm(R_RUEDA + 1.0), mm(MUESCA_ANCHO / 2.0), 0))
        entrada = extrudes.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
        entrada.setDistanceExtent(False, valor_cm(E))
        extrudes.add(entrada)

        # --- 10. Agujero radial del prisionero M3 hacia +Y (solo una pared del cubo) ---
        plano_xz = comp.xZConstructionPlane
        sk = comp.sketches.add(plano_xz)
        sk.name = "Prisionero_M3"
        # punto (0, 0, Z_PRIS) del modelo expresado en coordenadas del sketch (evita errores de signo)
        centro_sk = sk.modelToSketchSpace(adsk.core.Point3D.create(0, 0, mm(Z_PRIS)))
        sk.sketchCurves.sketchCircles.addByCenterRadius(centro_sk, mm(D_M3_ROSCA / 2.0))
        # el sentido positivo de la extrusion es la normal del plano XZ: se ajusta el signo para ir a +Y
        signo = 1.0 if plano_xz.geometry.normal.y > 0 else -1.0
        entrada = extrudes.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
        entrada.setDistanceExtent(False, adsk.core.ValueInput.createByReal(signo * mm(D_HUB / 2.0 + 1.0)))
        extrudes.add(entrada)

        # --- 11. Verificacion ---
        cuerpo = comp.bRepBodies.item(0)
        bb = cuerpo.boundingBox
        dx = (bb.maxPoint.x - bb.minPoint.x) * 10.0      # cm -> mm
        dy = (bb.maxPoint.y - bb.minPoint.y) * 10.0
        dz = (bb.maxPoint.z - bb.minPoint.z) * 10.0
        volumen = cuerpo.volume * 1000.0                 # cm3 -> mm3
        dif_vol = 100.0 * (volumen - VOLUMEN_ESPERADO_MM3) / VOLUMEN_ESPERADO_MM3

        def vacio(x, y, z):
            """True si el punto (mm) esta fuera del material (agujero)."""
            pc = cuerpo.pointContainment(adsk.core.Point3D.create(mm(x), mm(y), mm(z)))
            return pc == adsk.fusion.PointContainment.PointOutsidePointContainment

        celdas_ok = all(vacio(RC * math.cos(math.radians(i * 360.0 / N)),
                              RC * math.sin(math.radians(i * 360.0 / N)), E / 2.0) for i in range(N))
        eje_ok = vacio(0, 0, E / 2.0) and vacio(0, 1.2, E / 2.0)       # centro y zona entre los planos
        # entre el plano (y = 1.54) y el circulo (r = 2.54) debe haber material: es el plano de la doble D
        plano_ok = not vacio(0, 1.8, E / 2.0) and not vacio(0, -1.8, E / 2.0)
        # a lo largo de X el agujero llega hasta r = 2.54
        ancho_ok = vacio(2.4, 0, E / 2.0) and not vacio(2.7, 0, E / 2.0)
        pris_ok = vacio(0, 5.0, Z_PRIS)          # dentro de la pared del cubo, lado +Y
        pris_lado_opuesto_macizo = not vacio(0, -5.0, Z_PRIS)

        ui.messageBox(
            "%s creada.\n\n"
            "Caja: %.2f x %.2f x %.2f mm (esperada %.2f x %.2f x %.2f)\n"
            "Volumen: %.1f mm3 (esperado %.1f, diferencia %.2f %%)\n\n"
            "Celdas vacias en las %d posiciones: %s\n"
            "Agujero del eje vacio (centro y entre planos): %s\n"
            "Planos de la doble D con material en y = +-1.8: %s\n"
            "Ancho del agujero en X correcto (2.4 vacio, 2.7 macizo): %s\n"
            "Prisionero hacia +Y: %s | pared -Y intacta: %s\n"
            "%s" % (NOMBRE_PIEZA, dx, dy, dz, CAJA_ESPERADA_MM[0], CAJA_ESPERADA_MM[1], CAJA_ESPERADA_MM[2],
                    volumen, VOLUMEN_ESPERADO_MM3, dif_vol, N, celdas_ok, eje_ok, plano_ok, ancho_ok,
                    pris_ok, pris_lado_opuesto_macizo, aviso_chaflan))

    except Exception:
        if ui:
            ui.messageBox("Error:\n" + traceback.format_exc())
