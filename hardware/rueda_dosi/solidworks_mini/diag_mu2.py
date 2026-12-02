import sys, os, traceback
import pythoncom
from win32com.client import VARIANT
import win32com.client as w32
D = r'C:\Users\Santiago\Downloads\rueda_dosi\solidworks_mini'
LOG = os.path.join(D, 'diag_mu2.txt')
open(LOG, 'w').close()
def P(*a):
    with open(LOG, 'a', encoding='utf-8') as f:
        print(*a, file=f)
arr = [1,0,0, 0,1,0, 0,0,1, 0.1,0.2,0.3, 1.0, 0,0,0]
try:
    sw = w32.Dispatch("SldWorks.Application")
    asm = sw.ActiveDoc
    comps = asm.GetComponents(True)
    c = comps[0]
    P("comp0", c.Name2)
    t = c.Transform2
    P("t", type(t).__name__, list(t.ArrayData))
    try:
        t.ArrayData = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, arr)
        P("put ArrayData OK ->", list(t.ArrayData))
    except Exception as e:
        P("put ArrayData FALLO", repr(e))
    try:
        c.Transform2 = t
        P("put Transform2 OK ->", list(c.Transform2.ArrayData))
    except Exception as e:
        P("put Transform2 FALLO", repr(e))
    # early binding
    try:
        swE = w32.gencache.EnsureDispatch("SldWorks.Application")
        P("early", type(swE).__name__)
        muE = swE.GetMathUtility()
        P("muE", type(muE).__name__)
        mt = muE.CreateTransform(arr)
        P("CreateTransform early OK", type(mt).__name__, list(mt.ArrayData))
        c.Transform2 = mt
        P("put con mt early OK ->", list(c.Transform2.ArrayData))
    except Exception as e:
        P("early FALLO", repr(e))
    # invocacion directa por DISPID
    try:
        mu = sw.GetMathUtility
        P("dir(mu)", [x for x in dir(mu)][:20])
        ids = mu._oleobj_.GetIDsOfNames("CreateTransform")
        P("DISPID CreateTransform", ids)
        mt = mu._oleobj_.Invoke(ids[0], 0, pythoncom.DISPATCH_METHOD, True, VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, arr))
        P("Invoke OK", type(mt).__name__)
    except Exception as e:
        P("Invoke FALLO", repr(e))
    # alternativa: SetTransform via Select + mover componente
except Exception:
    P(traceback.format_exc())
P("FIN")
