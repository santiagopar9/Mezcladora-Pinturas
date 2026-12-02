# Ejecuta un script de pieza y guarda toda la salida (incluidos errores) en run_<nombre>.txt para poder revisarla.
import sys, io, os, traceback, importlib
D = r'C:\Users\Santiago\Downloads\rueda_dosi\solidworks_mini'
if D not in sys.path:
    sys.path.insert(0, D)


def correr(nombre):
    if 'sw_base' in sys.modules:
        importlib.reload(sys.modules['sw_base'])
    buf = io.StringIO()

    class Tee:
        def write(self, s):
            buf.write(s)
            sys.__stdout__.write(s) if sys.__stdout__ else None

        def flush(self):
            pass
    viejo = sys.stdout
    sys.stdout = Tee()
    try:
        g = {'__file__': os.path.join(D, nombre + '.py'), '__name__': '__main__'}
        exec(compile(open(g['__file__'], encoding='utf-8').read(), g['__file__'], 'exec'), g)
    except Exception:
        traceback.print_exc(file=buf)
    finally:
        sys.stdout = viejo
    open(os.path.join(D, 'run_' + nombre + '.txt'), 'w', encoding='utf-8').write(buf.getvalue() + '\nFIN\n')
