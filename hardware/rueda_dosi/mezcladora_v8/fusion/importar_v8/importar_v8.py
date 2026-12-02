# -*- coding: utf-8 -*-
"""
Fusion 360 - importa el ensamble v8 de la mezcladora: un componente por pieza (STEP en posicion de ensamble),
crea los parametros de usuario de referencia, guarda un registro (registro_importar_v8.txt) y exporta un .f3d local.
Uso: Utilidades > Scripts y complementos > Scripts > '+' (Script o complemento desde el dispositivo) > carpeta 'importar_v8' > Ejecutar.
Estructura esperada: <carpeta>/fusion/importar_v8/importar_v8.py  y  <carpeta>/cad/partes_step_v8/*.step
Los STEP estan en mm, origen = eje del mezclador sobre la cara superior de la base, Z arriba.
Las piezas NO son parametricas dentro de Fusion (cuerpos importados); lo parametrico esta en portaiman_param_v8 y en los scripts CadQuery.
"""
import adsk.core, adsk.fusion, traceback, os, time

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
PARTES = os.path.join(RAIZ, "cad", "partes_step_v8")
SALIDA = os.path.join(RAIZ, "fusion")
PARAMS = [("RM", "54 mm", "eje del modulo a eje del mezclador"), ("R_C", "39.02 mm", "centro del extremo redondo del alveolo"),
          ("W_CAN", "4.66 mm", "ancho de alveolo"), ("D_pep", "4.01 mm", "diametro de diseno de la pepita"),
          ("ALFA_canaleta", "45 deg", "inclinacion provisional"), ("N_alv", "40", "alveolos"),
          ("IMAN_D", "8 mm", "diametro del iman (5 a 10 mm; solo cambia el portaiman)"), ("IMAN_T", "3 mm", "espesor del iman (<= 3.4 mm)"),
          ("H_total", "304.1 mm", "altura total desde el suelo")]

def run(context):
    ui = None; log = []
    try:
        app = adsk.core.Application.get(); ui = app.userInterface
        # orientacion Z-arriba para que el ensamble (STEP en Z-arriba) se vea de pie; se restaura la preferencia del usuario al final
        gp = app.preferences.generalPreferences
        orient_previa = gp.defaultModelingOrientation
        gp.defaultModelingOrientation = adsk.core.DefaultModelingOrientations.ZUpModelingOrientation
        try:
            doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        finally:
            gp.defaultModelingOrientation = orient_previa
        des = adsk.fusion.Design.cast(app.activeProduct)
        up = des.userParameters
        for n, e, c in PARAMS:
            if not up.itemByName(n):
                u = "mm" if "mm" in e else ("deg" if "deg" in e else "")
                up.add(n, adsk.core.ValueInput.createByString(e), u, c)
        imp = app.importManager; raiz = des.rootComponent
        archivos = sorted(f for f in os.listdir(PARTES) if f.lower().endswith(".step"))
        log.append("STEP encontrados: %d en %s" % (len(archivos), PARTES))
        t0 = time.time(); fallos = []
        for f in archivos:
            try:
                occ = raiz.occurrences.addNewComponent(adsk.core.Matrix3D.create())
                occ.component.name = os.path.splitext(f)[0]
                opt = imp.createSTEPImportOptions(os.path.join(PARTES, f))
                imp.importToTarget(opt, occ.component)
            except:
                fallos.append(f + ": " + traceback.format_exc().splitlines()[-1])
        log.append("componentes: %d, fallos: %d, tiempo %.1f s" % (raiz.occurrences.count, len(fallos), time.time() - t0))
        log += fallos
        # cuerpos y volumen total (cm3 -> mm3)
        n_cuerpos = 0; vol = 0.0
        for comp in des.allComponents:                     # los cuerpos importados pueden estar en subcomponentes
            for b in comp.bRepBodies:
                n_cuerpos += 1; vol += b.volume
        bb = raiz.boundingBox
        log.append("cuerpos: %d  volumen total: %.1f mm3 (CAD: 1622028.7 mm3 en 61 piezas)" % (n_cuerpos, vol * 1000.0))
        log.append("caja envolvente (mm): x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f" % tuple(v * 10.0 for v in (bb.minPoint.x, bb.maxPoint.x, bb.minPoint.y, bb.maxPoint.y, bb.minPoint.z, bb.maxPoint.z)))
        log.append("altura total (z max - z min) = %.2f mm (CAD: 304.1 mm)" % ((bb.maxPoint.z - bb.minPoint.z) * 10.0))
        # exportar .f3d local
        em = des.exportManager
        ruta = os.path.join(SALIDA, "mezcladora_v8.f3d")
        em.execute(em.createFusionArchiveExportOptions(ruta))
        log.append("exportado: " + ruta)
        open(os.path.join(SALIDA, "registro_importar_v8.txt"), "w", encoding="utf-8").write("\n".join(log))
        ui.messageBox("Importacion v8 terminada.\n" + "\n".join(log[:6]))
    except:
        log.append("ERROR\n" + traceback.format_exc())
        try: open(os.path.join(SALIDA, "registro_importar_v8.txt"), "w", encoding="utf-8").write("\n".join(log))
        except: pass
        if ui: ui.messageBox("Error:\n" + traceback.format_exc())
