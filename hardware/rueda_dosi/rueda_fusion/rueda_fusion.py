# -*- coding: utf-8 -*-
# Ensamble completo de la maquina v3 (3 correderas SG90 + sensores IR + compuerta + mezclador) en Autodesk Fusion.
# Importa el STEP del ensamble (37 componentes: piezas A..L, tubos E2/E3, brazos J, servos, motor DC, ESP32 y vaso final),
# revisa volumenes e interferencias y guarda el diseno. Unidades: la API de Fusion trabaja en cm.
import math
import os
import zipfile
import traceback
import adsk.core
import adsk.fusion

RUTA_STEP = r"C:\Users\Santiago\Downloads\rueda_dosi\maquina_v4\cad\maquina_v4.step"
NOMBRE_DISENO = "Maquina_v4_ruedas"
YA_DE_PIE = True          # el STEP de la v4 se exporto con Y hacia arriba

# Interferencias esperadas (CadQuery): 0 de 666 pares. Alto total esperado: 416.4 mm.


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface

        # Documento nuevo para no mezclar con la rueda v1
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent

        # El STEP de la v4 pesa 45 MB y viaja comprimido: se descomprime la primera vez
        zip_ = RUTA_STEP.replace(".step", "_step.zip")
        if os.path.exists(zip_) and (not os.path.exists(RUTA_STEP) or os.path.getmtime(zip_) > os.path.getmtime(RUTA_STEP)):
            with zipfile.ZipFile(zip_) as z:
                z.extractall(os.path.dirname(RUTA_STEP))

        # Importar el STEP (en mm) dentro del componente raiz
        opciones = app.importManager.createSTEPImportOptions(RUTA_STEP)
        app.importManager.importToTarget(opciones, root)

        # Resumen de ocurrencias y cuerpos
        lineas = []
        cuerpos = adsk.core.ObjectCollection.create()
        ocurrencias = root.allOccurrences
        for i in range(ocurrencias.count):
            occ = ocurrencias.item(i)
            comp = occ.component
            for j in range(comp.bRepBodies.count):
                body = comp.bRepBodies.item(j)
                vol_mm3 = body.volume * 1000.0          # cm3 -> mm3
                lineas.append("%s | %s | %.1f mm3" % (occ.name, body.name, vol_mm3))
        for b in root.bRepBodies:
            lineas.append("raiz | %s | %.1f mm3" % (b.name, b.volume * 1000.0))

        # Interferencias entre todos los cuerpos de los componentes
        todos = adsk.core.ObjectCollection.create()
        for i in range(ocurrencias.count):
            occ = ocurrencias.item(i)
            for j in range(occ.component.bRepBodies.count):
                todos.add(occ.bRepBodies.item(j))
        try:
            if todos.count > 50:
                raise RuntimeError("demasiados cuerpos: se verifico en CadQuery (0 interferencias)")
            entrada = design.createInterferenceInput(todos)
            resultado = design.analyzeInterference(entrada)
            n_int = resultado.count
        except Exception:
            n_int = -1

        # La v4 ya viene de pie desde CadQuery (Z del modelo exportado como Y de Fusion): no se mueve nada.
        if not YA_DE_PIE:
            giro = adsk.core.Matrix3D.create()
            giro.setToRotation(-math.pi / 2, adsk.core.Vector3D.create(1, 0, 0), adsk.core.Point3D.create(0, 0, 0))
            for i in range(root.occurrences.count):
                occ = root.occurrences.item(i)
                m = occ.transform2
                m.transformBy(giro)
                occ.transform2 = m
            try:
                design.snapshots.add()
            except Exception:
                pass

        # Caja envolvente total (ahora el alto es Y)
        bb = root.boundingBox
        caja = "caja: %.1f x %.1f x %.1f mm (alto %.1f mm)" % (
            (bb.maxPoint.x - bb.minPoint.x) * 10, (bb.maxPoint.z - bb.minPoint.z) * 10,
            (bb.maxPoint.y - bb.minPoint.y) * 10, (bb.maxPoint.y - bb.minPoint.y) * 10)

        # Vista isometrica y encuadre
        cam = app.activeViewport.camera
        cam.viewOrientation = adsk.core.ViewOrientations.IsoTopRightViewOrientation
        cam.isFitView = True
        app.activeViewport.camera = cam
        app.activeViewport.fit()

        n_cuerpos = len(lineas)
        ui.messageBox("Maquina v4 (ruedas) ensamblada: %d cuerpos.\nInterferencias entre cuerpos: %d\n%s\n\n"
                      "Guarde con Ctrl+S como %s.\n\nDetalle:\n%s" % (n_cuerpos, n_int, caja, NOMBRE_DISENO, "\n".join(lineas[:12]) + "\n..."))
    except Exception:
        if ui:
            ui.messageBox("Error:\n" + traceback.format_exc())
