import sys, os, traceback
D = r'C:\Users\Santiago\Downloads\rueda_dosi\solidworks_mini'
if D not in sys.path: sys.path.insert(0, D)
import importlib, sw_base
importlib.reload(sw_base)
from sw_base import *
LOG = os.path.join(D, 'diag3.txt')
open(LOG, 'w').close()
def P(*a):
    with open(LOG, 'a', encoding='utf-8') as f:
        print(*a, file=f)
try:
    sw = conectar(); cerrar_todo(sw)
    p = Pieza(sw, 'diag')
    p.model.ClearSelection2(True)
    p.planos[1].Select2(False, 0)
    p.sm.InsertSketch(True)
    p.sm.CreateCircleByRadius(0.0, 0.0, 0.0, 0.008)
    p.sm.CreateCircleByRadius(0.0, 0.0, 0.0, 0.006)
    p.sm.InsertSketch(True)
    P('sketch activo tras cerrar:', p.model.GetActiveSketch2)
    ang = 1.74532925199433E-02
    base = [True, False, False, 0, 0, 0.024, 0.024, False, False, False, False, ang, ang, False, False, False, False, True, True, True, 0, 0.0, False]
    def sel(modo):
        p.model.ClearSelection2(True)
        if modo == 0:
            sk = p._ultimo('ProfileFeature'); return sk.Select2(False, 0)
        if modo == 1:
            return p.ext.SelectByID2('Croquis1', 'SKETCH', 0.0, 0.0, 0.0, False, 0, nulo(), 0)
    for modo in (0, 1):
        for nombre in ('FeatureExtrusion2', 'FeatureExtrusion3'):
            try:
                P('select', modo, sel(modo))
                fn = getattr(p.fm, nombre)
                r = fn(*base)
                P(nombre, 'modo', modo, '->', r)
                if r is not None: raise SystemExit
            except SystemExit:
                raise
            except Exception as e:
                P(nombre, 'modo', modo, 'excepcion', repr(e))
    # Variante con D2=0 y sin conicidad
    base2 = [True, False, False, 0, 0, 0.024, 0.0, False, False, False, False, 0.0, 0.0, False, False, False, False, True, True, True, 0, 0.0, False]
    P('select', sel(0))
    r = p.fm.FeatureExtrusion2(*base2); P('base2 ->', r)
    # Prueba con una operacion simple: extrusion de un cuadrado
    p.model.ClearSelection2(True)
    P('vol', p.volumen())
except SystemExit:
    P('extrusion OK; vol', p.volumen(), 'caja', p.caja())
except Exception:
    P(traceback.format_exc())
P('FIN')
