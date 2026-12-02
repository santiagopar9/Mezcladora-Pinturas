import sys, os, traceback
D = r'C:\Users\Santiago\Downloads\rueda_dosi\solidworks_mini'
if D not in sys.path: sys.path.insert(0, D)
import importlib, sw_base
importlib.reload(sw_base)
from sw_base import *
LOG = os.path.join(D, 'diag8.txt')
open(LOG, 'w').close()
def P(*a):
    with open(LOG, 'a', encoding='utf-8') as f:
        print(*a, file=f)
CUT = lambda p, pr: p.fm.FeatureCut4(False, False, False, 0, 0, pr, pr, False, False, False, False, 0.0, 0.0, False, False, False, False, False, True, True, True, True, False, 0, 0.0, False, False)
CUT2 = lambda p, pr: p.fm.FeatureCut4(False, False, False, 0, 0, pr, pr, False, False, False, False, 0.0, 0.0, False, False, False, False, False, False, False, False, True, False, 0, 0.0, False, False)
try:
    g = {'__file__': os.path.join(D, 'pieza_r_02_carcasa.py'), '__name__': 'x'}
    exec(compile(open(g['__file__'], encoding='utf-8').read(), g['__file__'], 'exec'), g)
    OPS, ESP = g['OPS'], g['ESPERADO']
    sw = conectar()
    for n in (3, 6, 11, 12):
        cerrar_todo(sw)
        p = Pieza(sw, 'diag8')
        for i in range(n):
            p.extruir(OPS[i], ESP[i], i + 1) if OPS[i]['k'] == 'e' else p.revolver(OPS[i], ESP[i], i + 1)
        P('--- tras op', n, 'vol', round(p.volumen(), 2), 'cuerpos?')
        plano = p.planos[1]
        n0 = p._contar(); v0 = p.volumen()
        for nombre, loops, fn in (
            ('circulo r3.5 (0,0) scope', [[('c', 0, 0, 3.5)]], CUT),
            ('circulo r3.5 (0,0) sin scope', [[('c', 0, 0, 3.5)]], CUT2),
            ('circulo r3.0 (0.5,0.5)', [[('c', 0.5, 0.5, 3.0)]], CUT),
            ('rect +-3', [[('r', -3, 3, -3, 3)]], CUT)):
            p._abrir_boceto(plano); p._dibujar(loops, 1, 1); p._cerrar_boceto()
            sk = p._ultimo('ProfileFeature'); p.model.ClearSelection2(True); sk.Select2(False, 0)
            try:
                r = fn(p, 0.06)
            except Exception as e:
                r = repr(e)
            P(nombre, '->', 'None' if r is None else ('objeto' if not isinstance(r, str) else r), 'dV', round(p.volumen() - v0, 2))
            while p._contar() > n0:
                p._borrar_ultima(2)
except Exception:
    P(traceback.format_exc())
P('FIN')
