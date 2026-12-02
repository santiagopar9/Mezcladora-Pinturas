# -*- coding: utf-8 -*-
# Repite los casos marginales con rejilla de 0,05 mm para no depender del error de cuantizacion de 0,1 mm.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estudio_geom as E
E.RES = 0.05
E.PASO = 0.5
casos = [(38.8, 4.5, 4.25), (38.8, 4.7, 4.25), (38.8, 4.9, 4.25), (40.2, 5.1, 4.25), (38.8, 4.5, 4.01), (38.8, 4.7, 4.50), (38.8, 4.9, 4.50)]
for R_C, w, D in casos:
    e = E.evaluar(R_C, w, D)
    print("R_C=%.1f w=%.1f D=%.2f | cabe=%s | carga %s | descarga %s | fuga H-C=%s | fuera de ventana %d/%d" % (
        R_C, w, D, "si" if e["asiento"] else "NO", E.fmt(e["carga"]), E.fmt(e["descarga"]), "SI" if e["HC"] else "no", e["fuga_h"], e["fuga_c"]), flush=True)
