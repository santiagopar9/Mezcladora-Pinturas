import os, traceback, math
import pythoncom
from win32com.client import VARIANT
import win32com.client as w32
D = r'C:\Users\Santiago\Downloads\rueda_dosi\solidworks_mini'
LOG = os.path.join(D, 'diag_aspa.txt'); open(LOG, 'w').close()
def P(*a):
    with open(LOG, 'a', encoding='utf-8') as f: print(*a, file=f)
def ob(o, n, *a):
    v = getattr(o, n)
    return v(*a) if type(v).__name__ == "method" else v
def nulo():
    return VARIANT(pythoncom.VT_DISPATCH, None)
try:
    sw = w32.Dispatch("SldWorks.Application")
    asm = sw.ActiveDoc
    comps = {str(c.Name2): c for c in asm.GetComponents(True)}
    ca, asp = comps["R-02_carcasa-1"], comps["R-04_aspa-1"]
    def eje(c, nombre):
        f = ob(c, "FirstFeature")
        while f is not None:
            if str(ob(f, "GetTypeName2")) == "RefAxis" and str(f.Name) == nombre:
                return f
            f = ob(f, "GetNextFeature")
    import json
    DD = json.load(open(os.path.join(D, "ensamble_datos.json"), encoding="utf-8"))
    arr0 = [c for c in DD["componentes"] if c["nombre"] == "aspa_0"][0]["array"]
    t = asp.Transform2; t.ArrayData = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, arr0); asp.Transform2 = t
    P("reposicionado", [round(x, 5) for x in asp.Transform2.ArrayData][:12])
    a, b = eje(ca, "EJE_ASPA"), eje(asp, "EJE")
    P("ejes", a is not None, b is not None)
    T0 = list(asp.Transform2.ArrayData)
    for tipo, nombre in ((0, "coincidente"),):
        for al in (0, 1):
            asm.ClearSelection2(True)
            P("select a", a.Select2(False, 0), "select b", b.Select2(True, 0))
            err = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            try:
                m = asm.AddMate5(tipo, al, False, 0.0, 0.0, 0.0, 1.0, 1.0, 0.0, 0.0, 0.0, False, False, 0, err)
            except Exception as e:
                P(nombre, al, "excepcion", repr(e)); continue
            T1 = list(asp.Transform2.ArrayData)
            mov = max(abs(x - y) for x, y in zip(T0[:12], T1[:12]))
            P(nombre, "align", al, "mate", m is not None, "err", err.value, "mov max", mov)
            P("   T0", [round(x, 5) for x in T0[:12]])
            P("   T1", [round(x, 5) for x in T1[:12]])
            if m is not None:
                # borrar
                f = ob(asm, "FirstFeature"); g = None
                while f is not None:
                    if str(ob(f, "GetTypeName2")) == "MateGroup": g = f
                    f = ob(f, "GetNextFeature")
                s = ob(g, "GetFirstSubFeature"); u = None
                while s is not None:
                    u = s; s = ob(s, "GetNextSubFeature")
                P("   ultima union", u.Name, ob(u, "GetTypeName2"))
                asm.ClearSelection2(True); u.Select2(False, 0); asm.Extension.DeleteSelection2(0)
except Exception:
    P(traceback.format_exc())
P("FIN")
