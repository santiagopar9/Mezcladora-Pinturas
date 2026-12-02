import sys, os, traceback
D = r'C:\Users\Santiago\Downloads\rueda_dosi\solidworks_mini'
if D not in sys.path: sys.path.insert(0, D)
import importlib, sw_base
importlib.reload(sw_base)
from sw_base import *
LOG = os.path.join(D, 'diag7.txt')
open(LOG, 'w').close()
def P(*a):
    with open(LOG, 'a', encoding='utf-8') as f:
        print(*a, file=f)
try:
    g = {'__file__': os.path.join(D, 'pieza_r_02_carcasa.py'), '__name__': 'x'}
    exec(compile(open(g['__file__'], encoding='utf-8').read(), g['__file__'], 'exec'), g)
    OPS, ESP = g['OPS'], g['ESPERADO']
    sw = conectar(); cerrar_todo(sw)
    p = Pieza(sw, 'diag7')
    for i in range(12):
        ok = p.extruir(OPS[i], ESP[i], i + 1) if OPS[i]['k'] == 'e' else p.revolver(OPS[i], ESP[i], i + 1)
        P('op', i + 1, ok)
    P('op13', OPS[12]['ax'], OPS[12]['a0'], OPS[12]['a1'], OPS[12]['r'])
    plano = p.planos[1]
    def boceto():
        p._abrir_boceto(plano); p._dibujar(OPS[12]['r'], 1, 1); p._cerrar_boceto()
        sk = p._ultimo('ProfileFeature'); p.model.ClearSelection2(True); sk.Select2(False, 0); return sk
    n0 = p._contar(); v0 = p.volumen()
    def intento(nombre, f):
        sk = boceto()
        try:
            r = f()
        except Exception as e:
            r = repr(e)
        P(nombre, '->', r if r is None or isinstance(r, str) else 'objeto', 'dV', round(p.volumen() - v0, 2))
        while p._contar() > n0:
            p._borrar_ultima(2)
    # a) pasante en ambos sentidos desde el plano (T1=1 = hasta el siguiente? 0=ciega)
    intento('ciega 0.06 sentido normal', lambda: p.fm.FeatureCut4(True, False, False, 0, 0, 0.06, 0.0, False, False, False, False, 0.0, 0.0, False, False, False, False, False, True, True, True, True, False, 0, 0.0, False, False))
    intento('ciega 0.06 sentido inverso', lambda: p.fm.FeatureCut4(True, False, True, 0, 0, 0.06, 0.0, False, False, False, False, 0.0, 0.0, False, False, False, False, False, True, True, True, True, False, 0, 0.0, False, False))
    intento('dos sentidos 0.06', lambda: p.fm.FeatureCut4(False, False, False, 0, 0, 0.06, 0.06, False, False, False, False, 0.0, 0.0, False, False, False, False, False, True, True, True, True, False, 0, 0.0, False, False))
    intento('a traves de todo (T1=1)', lambda: p.fm.FeatureCut4(True, False, False, 1, 0, 0.0, 0.0, False, False, False, False, 0.0, 0.0, False, False, False, False, False, True, True, True, True, False, 0, 0.0, False, False))
    intento('offset 47.25 d=F f=T prof 15', lambda: p.fm.FeatureCut4(True, False, False, 0, 0, 0.015, 0.0, False, False, False, False, 0.0, 0.0, False, False, False, False, False, True, True, True, True, False, 3, 0.04725, True, False))
    intento('offset 47.25 d=F f=T prof 15 NormalCut', lambda: p.fm.FeatureCut4(True, False, False, 0, 0, 0.015, 0.0, False, False, False, False, 0.0, 0.0, False, False, False, False, True, True, True, True, True, False, 3, 0.04725, True, False))
    intento('offset 41 d=F f=T prof 10', lambda: p.fm.FeatureCut4(True, False, False, 0, 0, 0.010, 0.0, False, False, False, False, 0.0, 0.0, False, False, False, False, False, True, True, True, True, False, 3, 0.041, True, False))
except Exception:
    P(traceback.format_exc())
P('FIN')
