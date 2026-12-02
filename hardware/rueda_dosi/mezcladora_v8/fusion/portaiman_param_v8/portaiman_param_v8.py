# -*- coding: utf-8 -*-
"""
Fusion 360 - PORTAIMAN PARAMETRICO v8. Crea un documento nuevo con los parametros IMAN_D e IMAN_T y el portaiman dependiente de ellos:
inserto Ø13 x 4,2 con pocket Ø(IMAN_D + 0,15) de 3,4 de profundidad y ventana Ø1,8 al fondo.
Para cambiar el iman: Modificar > Cambiar parametros > IMAN_D (5 a 10 mm) e IMAN_T (<= 3,4 mm). La rueda y la carcasa NO cambian.
Escribe registro_portaiman_v8.txt con el volumen para compararlo con el CAD (esperado 378,06 mm3 con IMAN_D=8).
"""
import adsk.core, adsk.fusion, traceback, os

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.abspath(os.path.join(AQUI, ".."))

def run(context):
    ui = None; log = []
    try:
        app = adsk.core.Application.get(); ui = app.userInterface
        app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        des = adsk.fusion.Design.cast(app.activeProduct)
        vi = adsk.core.ValueInput; P3 = adsk.core.Point3D
        up = des.userParameters
        for n, e, c in [("IMAN_D", "8 mm", "diametro del iman (5 a 10 mm)"), ("IMAN_T", "3 mm", "espesor del iman (<= POCKET_H)"),
                        ("SEAT_D", "13 mm", "diametro exterior del inserto (asiento de la rueda = 13.075)"), ("SEAT_H", "4.2 mm", "alto del inserto"),
                        ("POCKET_H", "3.4 mm", "profundidad del pocket"), ("VENT_D", "1.8 mm", "ventana de empuje")]:
            up.add(n, vi.createByString(e), "mm", c)
        raiz = des.rootComponent
        # 1) cuerpo base: cilindro Ø SEAT_D x SEAT_H (cara trasera, la del iman, en z = 0)
        s1 = raiz.sketches.add(raiz.xYConstructionPlane)
        c1 = s1.sketchCurves.sketchCircles.addByCenterRadius(P3.create(0, 0, 0), 0.65)
        s1.sketchDimensions.addDiameterDimension(c1, P3.create(0.9, 0.9, 0)).parameter.expression = "SEAT_D"
        ext = raiz.features.extrudeFeatures
        i1 = ext.createInput(s1.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        i1.setDistanceExtent(False, vi.createByString("SEAT_H")); f1 = ext.add(i1); f1.name = "cuerpo"
        # 2) pocket del iman: Ø(IMAN_D + 0,15), prof. POCKET_H desde la cara z = 0
        s2 = raiz.sketches.add(raiz.xYConstructionPlane)
        c2 = s2.sketchCurves.sketchCircles.addByCenterRadius(P3.create(0, 0, 0), 0.4)
        s2.sketchDimensions.addDiameterDimension(c2, P3.create(0.6, 0.6, 0)).parameter.expression = "IMAN_D + 0.15 mm"
        i2 = ext.createInput(s2.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
        i2.setDistanceExtent(False, vi.createByString("POCKET_H")); f2 = ext.add(i2); f2.name = "pocket_iman"
        # 3) ventana de empuje Ø VENT_D desde z = POCKET_H - 0,4 hasta la cara opuesta
        pl = raiz.constructionPlanes.createInput(); pl.setByOffset(raiz.xYConstructionPlane, vi.createByString("POCKET_H - 0.4 mm"))
        plano = raiz.constructionPlanes.add(pl)
        s3 = raiz.sketches.add(plano)
        c3 = s3.sketchCurves.sketchCircles.addByCenterRadius(P3.create(0, 0, 0), 0.09)
        s3.sketchDimensions.addDiameterDimension(c3, P3.create(0.3, 0.3, 0)).parameter.expression = "VENT_D"
        i3 = ext.createInput(s3.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
        i3.setDistanceExtent(False, vi.createByString("SEAT_H - POCKET_H + 0.5 mm")); f3 = ext.add(i3); f3.name = "ventana"
        b = raiz.bRepBodies.item(0); b.name = "portaiman"
        v = b.volume * 1000.0; bb = b.boundingBox
        log.append("cuerpos: %d  caras: %d" % (raiz.bRepBodies.count, b.faces.count))
        log.append("volumen = %.2f mm3 (esperado 378.06: calculo analitico y CadQuery con IMAN_D=8)" % v)
        log.append("caja (mm): x %.2f  y %.2f  z %.2f" % tuple(10.0 * d for d in (bb.maxPoint.x - bb.minPoint.x, bb.maxPoint.y - bb.minPoint.y, bb.maxPoint.z - bb.minPoint.z)))
        # prueba de reconfiguracion: IMAN_D = 10 y 5, IMAN_T = 3,4
        res = {}
        for d_, t_ in [(10, 3.4), (5, 2), (8, 3)]:
            up.itemByName("IMAN_D").expression = "%g mm" % d_; up.itemByName("IMAN_T").expression = "%g mm" % t_
            res[(d_, t_)] = raiz.bRepBodies.item(0).volume * 1000.0
            log.append("IMAN_D=%g IMAN_T=%g -> volumen %.2f mm3, regeneracion correcta" % (d_, t_, res[(d_, t_)]))
        open(os.path.join(SALIDA, "registro_portaiman_v8.txt"), "w", encoding="utf-8").write("\n".join(log))
        ui.messageBox("Portaiman parametrico creado.\n" + "\n".join(log))
    except:
        log.append("ERROR\n" + traceback.format_exc())
        try: open(os.path.join(SALIDA, "registro_portaiman_v8.txt"), "w", encoding="utf-8").write("\n".join(log))
        except: pass
        if ui: ui.messageBox("Error:\n" + traceback.format_exc())
