import sys, os, traceback
import pythoncom
from win32com.client import VARIANT
import win32com.client as w32
D = r'C:\Users\Santiago\Downloads\rueda_dosi\solidworks_mini'
LOG = os.path.join(D, 'diag_mu.txt')
open(LOG, 'w').close()
def P(*a):
    with open(LOG, 'a', encoding='utf-8') as f:
        print(*a, file=f)
try:
    sw = w32.Dispatch("SldWorks.Application")
    asm = sw.ActiveDoc
    P("doc", type(asm), asm.GetTitle if not callable(asm.GetTitle) else asm.GetTitle())
    for nombre in ("GetMathUtility",):
        v = getattr(sw, nombre)
        P(nombre, type(v).__name__)
        mu = v() if type(v).__name__ == "method" else v
        P("mu", type(mu).__name__, repr(mu))
    arr = [1,0,0, 0,1,0, 0,0,1, 0.1,0.2,0.3, 1.0, 0,0,0]
    for nombre, valor in (("lista", arr), ("tuple", tuple(arr)), ("VARIANT R8", VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, arr))):
        try:
            t = mu.CreateTransform(valor)
            P("CreateTransform", nombre, "->", type(t).__name__, t)
            break
        except Exception as e:
            P("CreateTransform", nombre, "FALLO", repr(e))
    # IMathUtility por typelib
    try:
        comps = asm.GetComponents(True)
        P("componentes", len(comps))
        c = comps[0]
        P("comp0", c.Name2)
        P("Transform2 actual", list(c.Transform2.ArrayData))
    except Exception as e:
        P("GetComponents/Transform2", repr(e))
    try:
        mu2 = w32.Dispatch(sw.GetMathUtility)
        P("Dispatch(mu)", repr(mu2))
    except Exception as e:
        P("Dispatch(mu) FALLO", repr(e))
except Exception:
    P(traceback.format_exc())
P("FIN")
