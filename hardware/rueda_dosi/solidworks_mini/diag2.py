import sys, io, traceback, os
D = r'C:\Users\Santiago\Downloads\rueda_dosi\solidworks_mini'
if D not in sys.path: sys.path.insert(0, D)
import importlib, sw_base
importlib.reload(sw_base)
from sw_base import *
LOG = os.path.join(D, 'diag2.txt')
open(LOG, 'w').close()
def P(*a):
    with open(LOG, 'a', encoding='utf-8') as f:
        print(*a, file=f)
try:
    sw = conectar(); cerrar_todo(sw)
    p = Pieza(sw, 'diag')
    P('planos', [obtener(f, 'Name') for f in p.planos], [obtener(f, 'GetTypeName2') for f in p.planos])
    p.model.ClearSelection2(True)
    r = p.planos[1].Select2(False, 0); P('Select2 planta', r)
    r = p.sm.InsertSketch(True); P('InsertSketch', r)
    c = p.sm.CreateCircleByRadius(0.0, 0.0, 0.0, 0.008); P('circulo', c)
    c2 = p.sm.CreateCircleByRadius(0.0, 0.0, 0.0, 0.006); P('circulo2', c2)
    r = p.sm.InsertSketch(True); P('cerrar', r)
    f = obtener(p.model, 'FirstFeature'); lst = []
    while f is not None:
        lst.append((obtener(f, 'Name'), obtener(f, 'GetTypeName2'))); f = obtener(f, 'GetNextFeature')
    P('arbol', lst)
    sk = p._ultimo('ProfileFeature'); P('sketch', sk, obtener(sk, 'Name') if sk else None)
    p.model.ClearSelection2(True)
    P('select sketch', sk.Select2(False, 0))
    args = [True, False, False, 0, 0, 0.024, 0.0, False, False, False, False, 0.0, 0.0, False, False, False, False, True, True, True, 0, 0.0, False]
    try:
        r, n = llamar(p.fm.FeatureExtrusion2, args, 20); P('FeatureExtrusion2', r, 'args', n)
    except Exception as e:
        P('FeatureExtrusion2 excepcion', repr(e))
    P('vol', p.volumen())
    P('caja', p.caja())
except Exception:
    P(traceback.format_exc())
P('FIN')
