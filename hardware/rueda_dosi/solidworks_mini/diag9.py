import sys, os, traceback
D = r'C:\Users\Santiago\Downloads\rueda_dosi\solidworks_mini'
if D not in sys.path: sys.path.insert(0, D)
import importlib, sw_base
importlib.reload(sw_base)
from sw_base import *
LOG = os.path.join(D, 'diag9.txt')
open(LOG, 'w').close()
def P(*a):
    with open(LOG, 'a', encoding='utf-8') as f:
        print(*a, file=f)
MM = 0.001
CUT = lambda p, pr: p.fm.FeatureCut4(False, False, False, 0, 0, pr, pr, False, False, False, False, 0.0, 0.0, False, False, False, False, False, True, True, True, True, False, 0, 0.0, False, False)
try:
    g = {'__file__': os.path.join(D, 'pieza_r_02_carcasa.py'), '__name__': 'x'}
    exec(compile(open(g['__file__'], encoding='utf-8').read(), g['__file__'], 'exec'), g)
    OPS, ESP = g['OPS'], g['ESPERADO']
    sw = conectar(); cerrar_todo(sw)
    p = Pieza(sw, 'diag9')
    for i in range(3):
        p.extruir(OPS[i], ESP[i], i + 1)
    P('vol', p.volumen())
    plano = p.planos[1]
    n0 = p._contar(); v0 = p.volumen()
    def prueba(nombre, dib, addtodb=True):
        p.sm.AddToDB = addtodb
        p._abrir_boceto(plano); dib(); p._cerrar_boceto()
        p.sm.AddToDB = True
        sk = p._ultimo('ProfileFeature'); p.model.ClearSelection2(True); sk.Select2(False, 0)
        try:
            r = CUT(p, 0.06)
        except Exception as e:
            r = repr(e)
        P(nombre, '->', 'None' if r is None else ('objeto' if not isinstance(r, str) else r), 'dV', round(p.volumen() - v0, 2))
        while p._contar() > n0:
            p._borrar_ultima(2)
    prueba('ByRadius (0,0) r3.5 AddToDB', lambda: p.sm.CreateCircleByRadius(0, 0, 0, 3.5 * MM))
    prueba('ByRadius (0,0) r3.5 sin AddToDB', lambda: p.sm.CreateCircleByRadius(0, 0, 0, 3.5 * MM), False)
    prueba('CreateCircle por puntos', lambda: p.sm.CreateCircle(0, 0, 0, 3.5 * MM, 0, 0))
    prueba('ByRadius (30,0) r3', lambda: p.sm.CreateCircleByRadius(30 * MM, 0, 0, 3.0 * MM))
    prueba('ByRadius (0,0) r3.5 en plano Alzado', lambda: p.sm.CreateCircleByRadius(0, 0, 0, 3.5 * MM)) if False else None
    def poligono(n, r):
        import math
        def f():
            for k in range(n):
                a0 = 2 * math.pi * k / n; a1 = 2 * math.pi * (k + 1) / n
                p.sm.CreateLine(r * math.cos(a0) * MM, r * math.sin(a0) * MM, 0, r * math.cos(a1) * MM, r * math.sin(a1) * MM, 0)
        return f
    prueba('poligono 32', poligono(32, 3.5))
    # arcos: dos semicirculos
    def semis():
        import math
        r = 3.5 * MM
        p.sm.CreateArc(0, 0, 0, r, 0, 0, -r, 0, 0, 1)
        p.sm.CreateArc(0, 0, 0, -r, 0, 0, r, 0, 0, 1)
    prueba('dos arcos', semis)
except Exception:
    P(traceback.format_exc())
P('FIN')
