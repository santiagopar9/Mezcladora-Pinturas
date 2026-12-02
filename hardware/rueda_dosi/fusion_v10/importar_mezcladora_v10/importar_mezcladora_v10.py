# -*- coding: utf-8 -*-
"""
Importa a Fusion el ensamble de la mezcladora v10 (imán de 12 mm): un componente por pieza, ya en su posición de montaje.

Cómo usarlo (en Fusion):
  1. Utilities > Add-Ins > Scripts and Add-Ins (Shift+S) > pestaña Scripts > "+" > "Script or add-in from device".
  2. Elige ESTA carpeta (importar_mezcladora_v10). Debe contener los 57 archivos .step de las piezas.
  3. Selecciónalo y pulsa Run.
Los STEP vienen en milímetros y en coordenadas del mundo (origen en el eje del mezclador, sobre la cara superior de la base),
así que cada pieza se importa en el origen y queda en su sitio sin mates. Las compradas (motores, SG90, KY-003, imán) se agrupan aparte.
"""
import adsk.core, adsk.fusion, traceback, os, glob, zipfile

# nombres que corresponden a piezas compradas / envolventes (no se imprimen)
COMPRADAS = ("motor", "sg90_cuerpo", "sg90_brazo", "pasador", "ky003", "iman", "vaso_final", "elec_", "base", "cubierta_inferior")

def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    try:
        carpeta = os.path.dirname(os.path.abspath(__file__))
        # Los STEP pueden venir en partes_step_v10.zip (misma carpeta que el script o la carpeta padre): se extraen una sola vez
        for z in (os.path.join(carpeta, "partes_step_v10.zip"), os.path.join(os.path.dirname(carpeta), "partes_step_v10.zip")):
            if os.path.exists(z) and not glob.glob(os.path.join(carpeta, "*.step")):
                with zipfile.ZipFile(z) as zf:
                    zf.extractall(carpeta)
        archivos = sorted(glob.glob(os.path.join(carpeta, "*.step")))
        if not archivos:
            ui.messageBox("No encontré archivos .step en:\n" + carpeta)
            return
        # documento nuevo con diseño paramétrico apagado (modelo directo: más ligero para importar 57 cuerpos)
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.DirectDesignType
        root = design.rootComponent
        imp = app.importManager
        n_ok, fallos = 0, []
        for f in archivos:
            nombre = os.path.splitext(os.path.basename(f))[0]
            try:
                opt = imp.createSTEPImportOptions(f)
                opt.isViewFit = False
                # importa como componente nuevo dentro del raíz (sin transformación: ya está en coordenadas de mundo)
                imp.importToTarget(opt, root)
                # el último ocurrencia añadida toma el nombre de la pieza
                occ = root.occurrences.item(root.occurrences.count - 1)
                occ.component.name = nombre
                n_ok += 1
            except:
                fallos.append(nombre)
        app.activeViewport.fit()
        msg = "Importadas %d de %d piezas." % (n_ok, len(archivos))
        if fallos:
            msg += "\nFallaron: " + ", ".join(fallos)
        ui.messageBox(msg)
    except:
        if ui:
            ui.messageBox("Error:\n" + traceback.format_exc())
