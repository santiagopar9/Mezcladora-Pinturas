import os, traceback
import win32com.client as w32
D = r'C:\Users\Santiago\Downloads\rueda_dosi\solidworks_mini'
LOG = os.path.join(D, 'diag_eje.txt'); open(LOG, 'w').close()
def P(*a):
    with open(LOG, 'a', encoding='utf-8') as f: print(*a, file=f)
def ob(o, n, *a):
    v = getattr(o, n)
    return v(*a) if type(v).__name__ == "method" else v
try:
    sw = w32.Dispatch("SldWorks.Application")
    asm = sw.ActiveDoc
    P("activo", ob(asm, "GetTitle"))
    for comp in asm.GetComponents(True):
        nm = str(comp.Name2)
        if nm.startswith(("R-02_carcasa-1", "R-04_aspa-1", "R-01_rueda-1")):
            P("---", nm, list(comp.Transform2.ArrayData))
            f = ob(comp, "FirstFeature")
            while f is not None:
                t = str(ob(f, "GetTypeName2"))
                if t == "RefAxis":
                    P("eje", f.Name)
                    try:
                        e = ob(f, "GetSpecificFeature2")
                        P("  params", list(ob(e, "GetRefAxisParams")))
                    except Exception as ex:
                        P("  params FALLO", repr(ex))
                f = ob(f, "GetNextFeature")
except Exception:
    P(traceback.format_exc())
P("FIN")
