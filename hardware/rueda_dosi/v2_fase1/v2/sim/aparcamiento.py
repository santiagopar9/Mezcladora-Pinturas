# -*- coding: utf-8 -*-
# Intervalos de conexion MAXIMOS (criterio permisivo para escapar) y margen de aparcamiento con la banda de alveolo centrada en una pared.
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "probetas"))
import geom2d as G
import estudio_geom as E
import probetas_v2 as PR

E.RES, E.PASO = 0.05, 0.5
g = PR.geom_housing(38.8, 4.9)
out = []
for D in (4.01, 4.25):
    cfg = G.Cfg(R_C=38.8, w=4.9, D=D, W_carga=g["W_carga"], W_descarga=g["W_descarga"], R_W_fix=g["R_W"])
    b = G.barrido(cfg, D / 2.0, res=0.05, paso_deg=0.5)
    ic_p = G.intervalos(b["phi"], b["H_pasa"], 90.0, 40.0)
    ic_b = G.intervalos(b["phi"], b["H_bloq"], 90.0, 40.0)
    id_p = G.intervalos(b["phi"], b["C_pasa"], 270.0, 40.0)
    id_b = G.intervalos(b["phi"], b["C_bloq"], 270.0, 40.0)
    fila = dict(D=D, carga_pasa=ic_p, carga_max=ic_b, descarga_pasa=id_p, descarga_max=id_b)
    out.append(fila)
    print("D=%.2f | carga: seguro %s, maximo posible %s | descarga: seguro %s, maximo posible %s" % (D, E.fmt(ic_p), E.fmt(ic_b), E.fmt(id_p), E.fmt(id_b)), flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "salidas", "aparcamiento.json"), "w"), default=lambda o: float(o), indent=1)
