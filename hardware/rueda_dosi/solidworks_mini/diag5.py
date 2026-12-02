import sys, os, traceback
D = r'C:\Users\Santiago\Downloads\rueda_dosi\solidworks_mini'
if D not in sys.path: sys.path.insert(0, D)
import importlib, sw_base
importlib.reload(sw_base)
from sw_base import *
LOG = os.path.join(D, 'diag5.txt')
open(LOG, 'w').close()
def P(*a):
    with open(LOG, 'a', encoding='utf-8') as f:
        print(*a, file=f)
def prueba(titulo, dibujo):
    sw = conectar(); cerrar_todo(sw)
    p = Pieza(sw, 'diag')
    p.model.ClearSelection2(True)
    p.planos[1].Select2(False, 0)
    p.sm.InsertSketch(True)
    dibujo(p.sm)
    p.sm.InsertSketch(True)
    sk = p._ultimo('ProfileFeature'); p.model.ClearSelection2(True); sk.Select2(False, 0)
    r = p.fm.FeatureExtrusion2(True, False, False, 0, 0, 0.024, 0.0, False, False, False, False, 0.0, 0.0, False, False, False, False, True, True, True, 0, 0.0, False)
    P(titulo, '->', r, 'vol mm3', p.volumen())
try:
    prueba('una circunferencia', lambda sm: sm.CreateCircleByRadius(0, 0, 0, 0.008))
    prueba('dos circunferencias separadas', lambda sm: (sm.CreateCircleByRadius(-0.02, 0, 0, 0.005), sm.CreateCircleByRadius(0.02, 0, 0, 0.005)))
    prueba('dos concentricas (tubo)', lambda sm: (sm.CreateCircleByRadius(0, 0, 0, 0.008), sm.CreateCircleByRadius(0, 0, 0, 0.006)))
    prueba('circulo con circulo hueco desplazado', lambda sm: (sm.CreateCircleByRadius(0, 0, 0, 0.01), sm.CreateCircleByRadius(0.003, 0, 0, 0.002)))
    def poli(sm):
        pts = [(0, 0), (0.02, 0), (0.02, 0.01), (0, 0.01)]
        for k in range(4):
            a, b = pts[k], pts[(k + 1) % 4]; sm.CreateLine(a[0], a[1], 0, b[0], b[1], 0)
    prueba('rectangulo con lineas', poli)
except Exception:
    P(traceback.format_exc())
P('FIN')
