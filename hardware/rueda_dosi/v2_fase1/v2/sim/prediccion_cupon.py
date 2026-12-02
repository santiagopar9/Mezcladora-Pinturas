# -*- coding: utf-8 -*-
# Prediccion geometrica 2D de lo que debe ocurrir en cada sector del cupon (por diametro de pepita).
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "probetas"))
import geom2d as G
import estudio_geom as E
import probetas_v2 as PR

RES, PASO = 0.05, 0.5
filas = []
for tag, R_C, w_ref, ws in (("A", 38.8, 4.9, (4.5, 4.7, 4.9, 5.1)), ("B", 40.2, 5.1, (4.9, 5.1))):
    g = PR.geom_housing(R_C, w_ref)
    for w in ws:
        for D in (4.01, 4.25, 4.50):
            cfg = G.Cfg(R_C=R_C, w=w, D=D, W_carga=g["W_carga"], W_descarga=g["W_descarga"], R_W_fix=g["R_W"])
            b = G.barrido(cfg, D / 2.0, res=RES, paso_deg=PASO)
            ic = G.intervalos(b["phi"], b["H_pasa"], 90.0, 40.0)
            idc = G.intervalos(b["phi"], b["C_pasa"], 270.0, 40.0)
            rel_h = ((b["phi"] - 90.0 + 180) % 360) - 180
            rel_c = ((b["phi"] - 270.0 + 180) % 360) - 180
            lim = cfg.pitch / 2.0 + 0.5
            import numpy as np
            fh = int(np.sum(b["H_bloq"] & (np.abs(rel_h) > lim))); fc = int(np.sum(b["C_bloq"] & (np.abs(rel_c) > lim)))
            fila = dict(carcasa=tag, R_C=R_C, w=w, D=D, profundidad=cfg.depth, cabe=bool(b["asiento_ok"].all()), carga=ic, descarga=idc, fuga_HC=bool(b["HC_bloq_alguna"]), fuera_h=fh, fuera_c=fc)
            filas.append(fila)
            print("%s | R_C=%.1f w=%.1f prof=%.2f D=%.2f | cabe=%s | carga %s | descarga %s | fuga H-C=%s | fuera de ventana %d/%d" % (
                tag, R_C, w, cfg.depth, D, "si" if fila["cabe"] else "NO", E.fmt(ic), E.fmt(idc), "SI" if fila["fuga_HC"] else "no", fh, fc), flush=True)
json.dump(filas, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "salidas", "prediccion_cupon.json"), "w"), default=lambda o: float(o), indent=1)
