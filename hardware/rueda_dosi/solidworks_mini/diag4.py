import sys, os, traceback
D = r'C:\Users\Santiago\Downloads\rueda_dosi\solidworks_mini'
if D not in sys.path: sys.path.insert(0, D)
import importlib, sw_base
importlib.reload(sw_base)
from sw_base import *
LOG = os.path.join(D, 'diag4.txt')
open(LOG, 'w').close()
def P(*a):
    with open(LOG, 'a', encoding='utf-8') as f:
        print(*a, file=f)
def arbol(p):
    f = obtener(p.model, 'FirstFeature'); l = []
    while f is not None:
        l.append((obtener(f, 'Name'), obtener(f, 'GetTypeName2'))); f = obtener(f, 'GetNextFeature')
    return l[13:]
try:
    sw = conectar(); cerrar_todo(sw)
    p = Pieza(sw, 'diag')
    p.model.ClearSelection2(True)
    p.planos[1].Select2(False, 0)
    p.sm.InsertSketch(True)
    p.sm.CreateCircleByRadius(0.0, 0.0, 0.0, 0.008)
    p.sm.InsertSketch(True)
    P('tras boceto', arbol(p))
    sk = p._ultimo('ProfileFeature'); p.model.ClearSelection2(True); P('sel', sk.Select2(False, 0))
    P('seleccionados', p.model.SelectionManager.GetSelectedObjectCount2(-1))
    r = p.fm.FeatureExtrusion2(True, False, False, 0, 0, 0.024, 0.0, False, False, False, False, 0.0, 0.0, False, False, False, False, True, True, True, 0, 0.0, False)
    P('FeatureExtrusion2', r)
    P('tras extruir', arbol(p))
    P('GetFeatureCount', p.model.GetFeatureCount)
    try:
        P('mass2', p.ext.CreateMassProperty2)
    except Exception as e: P('mass2 exc', repr(e))
    try:
        mp = p.ext.CreateMassProperty; P('mass', type(mp).__name__, mp)
        P('mass.Volume', mp.Volume)
    except Exception as e: P('mass exc', repr(e))
    try:
        P('GetMassProperties', p.model.GetMassProperties)
    except Exception as e: P('GMP exc', repr(e))
    try:
        P('GetPartBox', p.model.GetPartBox(True))
    except Exception as e: P('box exc', repr(e))
    # si no hay extrusion, probar el comando de menu
    P('FIN')
except Exception:
    P(traceback.format_exc())
