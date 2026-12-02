# -*- coding: utf-8 -*-
r"""
ejecutar_todo.py - genera TODAS las piezas (.SLDPRT) de la mezcladora mini, una tras otra, y deja un resumen.
Uso (SolidWorks abierto en la pantalla de inicio):   python ejecutar_todo.py            -> todas
                                                       python ejecutar_todo.py r_01 r_02 -> solo las que contengan esos textos
Resultado: piezas\*.SLDPRT, log_<pieza>.txt por pieza y resumen.txt.
"""
import os
import sys
import io
import time
import traceback
import importlib

AQUI = (os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals()
        else r"C:\Users\Santiago\Downloads\rueda_dosi\solidworks_mini")
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)


def correr_una(archivo):
    """Ejecuta un script de pieza y devuelve (ok, texto de salida)."""
    import sw_base
    importlib.reload(sw_base)
    buf = io.StringIO()
    viejo = sys.stdout

    class Tee:
        def write(self, s):
            buf.write(s)
            if viejo:
                viejo.write(s)

        def flush(self):
            pass
    sys.stdout = Tee()
    ok = True
    try:
        ruta = os.path.join(AQUI, archivo)
        g = {"__file__": ruta, "__name__": "__main__"}
        exec(compile(open(ruta, encoding="utf-8").read(), ruta, "exec"), g)
    except Exception:
        ok = False
        traceback.print_exc(file=buf)
    finally:
        sys.stdout = viejo
    txt = buf.getvalue()
    if "FALLO" in txt or "NO se guard" in txt:
        ok = False
    return ok, txt


def main(filtros=None):
    orden = [l.strip() for l in open(os.path.join(AQUI, "orden_piezas.txt"), encoding="utf-8") if l.strip()]
    if filtros:
        orden = [a for a in orden if any(f in a for f in filtros)]
    res = []
    for a in orden:
        t0 = time.time()
        ok, txt = correr_una(a)
        open(os.path.join(AQUI, "run_" + a[:-3] + ".txt"), "w", encoding="utf-8").write(txt + "\nFIN\n")
        lin = [l for l in txt.splitlines() if l.startswith("VOLUMEN") or l.startswith("diferencia")]
        res.append("%-8s %-42s %5.0f s  %s" % ("OK" if ok else "FALLO", a, time.time() - t0, " | ".join(lin)))
        print(res[-1])
        open(os.path.join(AQUI, "resumen.txt"), "w", encoding="utf-8").write("\n".join(res) + "\n")
    print("\n".join(res))


if __name__ == "__main__":
    main(sys.argv[1:])
