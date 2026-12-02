# -*- coding: utf-8 -*-
"""
Importa el ensamble v11 de la mezcladora a SolidWorks 2025 y lo guarda como .SLDASM (arbol limpio: una pieza por nombre).
ESTADO: NO PROBADO en SolidWorks desde el entorno donde se genero (solo verificada la sintaxis). Si falla, usa la ruta manual:
  Archivo > Abrir > maquina_v11_ensamble_arbol.step > Opciones > marcar 'Importar como ensamblaje' > Abrir > Guardar como .SLDASM.
Uso (CMD, SolidWorks abierto en la pantalla de inicio):  python importar_solidworks_v11.py
Requiere pywin32. Carpeta esperada: este script junto a 'maquina_v11_ensamble_arbol.step'. Medidas del STEP en mm.
"""
import os, sys
import win32com.client, pythoncom
from win32com.client import VARIANT

AQUI = os.path.dirname(os.path.abspath(__file__))
STEP = os.path.join(AQUI, "maquina_v11_ensamble_arbol.step")
SALIDA = os.path.join(AQUI, "mezcladora_v11.SLDASM")

sw = win32com.client.Dispatch("SldWorks.Application")
sw.Visible = True
# datos de importacion STEP: como ensamblaje (varios cuerpos con nombre -> componentes)
datos = sw.GetImportFileData(STEP)
try:
    datos.ImportMode = 1          # el valor exacto de la enumeracion puede variar segun version: si no abre como ensamblaje usar la ruta manual
except Exception as e:
    print("Aviso: no se pudo fijar ImportMode:", e)
err = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
doc = sw.LoadFile4(STEP, "r", datos, err)
if doc is None:
    print("No se pudo abrir el STEP (error %s). Usa la ruta manual descrita arriba." % err.value); sys.exit(1)
# guardar como ensamblaje
e1 = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0); e2 = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
ok = doc.Extension.SaveAs(SALIDA, 0, 1, None, e1, e2)
print("Guardado:", ok, SALIDA, "errores", e1.value, "avisos", e2.value)
