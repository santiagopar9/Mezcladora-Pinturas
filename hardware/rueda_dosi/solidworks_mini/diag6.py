import sys, os, traceback, itertools
D = r'C:\Users\Santiago\Downloads\rueda_dosi\solidworks_mini'
if D not in sys.path: sys.path.insert(0, D)
import importlib, sw_base
importlib.reload(sw_base)
from sw_base import *
LOG = os.path.join(D, 'diag6.txt')
open(LOG, 'w').close()
def P(*a):
    with open(LOG, 'a', encoding='utf-8') as f:
        print(*a, file=f)
try:
    sw = conectar(); cerrar_todo(sw)
    p = Pieza(sw, 'diag')
    # bloque 40x40x20 en Alzado (plano 0), con desfase -10 -> extrusion y de -10 a 10 (variante conocida: dir=True, fo=False)
    def boceto(plano, fn):
        p.model.ClearSelection2(True); plano.Select2(False, 0); p.sm.InsertSketch(True); fn(p.sm); p.sm.InsertSketch(True)
        sk = p._ultimo('ProfileFeature'); p.model.ClearSelection2(True); sk.Select2(False, 0)
    def rect(sm, x0, y0, x1, y1):
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for k in range(4):
            a, b = pts[k], pts[(k + 1) % 4]; sm.CreateLine(a[0], a[1], 0, b[0], b[1], 0)
    boceto(p.planos[0], lambda sm: rect(sm, -0.02, -0.02, 0.02, 0.02))
    r = p.fm.FeatureExtrusion2(True, False, True, 0, 0, 0.02, 0.0, False, False, False, False, 0.0, 0.0, False, False, False, False, True, True, True, 3, 0.01, False)
    P('bloque ->', r, 'vol', p.volumen(), 'caja', p.caja())
    n0 = p._contar(); v0 = p.volumen()
    def agujero(sm): sm.CreateCircleByRadius(0.005, 0.0, 0.0, 0.003)
    probar = [
      ('corte T0=3 dir=True fo=F', dict(d=True, t0=3, off=0.01, fo=False, prof=0.02)),
      ('corte T0=3 dir=True fo=T', dict(d=True, t0=3, off=0.01, fo=True, prof=0.02)),
      ('corte T0=3 dir=False fo=F', dict(d=False, t0=3, off=0.01, fo=False, prof=0.02)),
      ('corte T0=3 dir=False fo=T', dict(d=False, t0=3, off=0.01, fo=True, prof=0.02)),
      ('corte T0=0 dir=False prof 0.03', dict(d=False, t0=0, off=0.0, fo=False, prof=0.03)),
      ('corte T0=0 dir=True prof 0.03', dict(d=True, t0=0, off=0.0, fo=False, prof=0.03)),
    ]
    for nombre, c in probar:
        boceto(p.planos[0], agujero)
        try:
            args = [True, False, c['d'], 0, 0, c['prof'], 0.0, False, False, False, False, 0.0, 0.0, False, False, False, False, False, True, True, True, True, False, c['t0'], c['off'], c['fo'], False]
            r, n = llamar(p.fm.FeatureCut4, args, 24)
        except Exception as e:
            r, n = None, repr(e)
        v = p.volumen()
        P(nombre, '->', r, 'args', n, 'dV', round(v - v0, 3))
        if r is not None:
            p.model.EditUndo2(1); p.model.EditUndo2(1)
        else:
            p.model.EditUndo2(1)
        P('   volumen tras deshacer', p.volumen(), 'features', p._contar())
        v0 = p.volumen()
except Exception:
    P(traceback.format_exc())
P('FIN')
