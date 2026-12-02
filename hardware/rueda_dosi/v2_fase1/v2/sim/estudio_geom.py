# -*- coding: utf-8 -*-
"""
Estudio geometrico 2D de la ventana de carga, el tramo cerrado y la ventana de descarga para varias combinaciones
(radio R_C, canal w, diametro de pepita D). Clasificacion: VERIFICADO GEOMETRICAMENTE (en 2D, pepita = disco).
Salida: tabla en texto y un diagrama PNG de la configuracion elegida.
"""
import math, sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom2d as G

RES = 0.1
PASO = 0.25


def evaluar(R_C, w, D, W_carga=None, W_descarga=None, r_extra=0.0):
    cfg = G.Cfg(R_C=R_C, w=w, D=D, W_carga=W_carga, W_descarga=W_descarga)
    r = D / 2.0
    b = G.barrido(cfg, r, res=RES, paso_deg=PASO)
    ic = G.intervalos(b["phi"], b["H_pasa"], 90.0, 40.0)
    idc = G.intervalos(b["phi"], b["C_pasa"], 270.0, 40.0)
    # alveolos conectados a tolva/conducto fuera de +-(mitad del paso + 0.5 grados) alrededor de las ventanas con criterio 'bloq'
    rel_h = ((b["phi"] - 90.0 + 180) % 360) - 180
    rel_c = ((b["phi"] - 270.0 + 180) % 360) - 180
    lim = cfg.pitch / 2.0 + 0.5
    fuga_h = int(np.sum(b["H_bloq"] & (np.abs(rel_h) > lim)))
    fuga_c = int(np.sum(b["C_bloq"] & (np.abs(rel_c) > lim)))
    # intervalo de conexion con criterio 'bloq' (el mas permisivo): da el ancho maximo posible donde algo puede escapar
    ic_b = G.intervalos(b["phi"], b["H_bloq"], 90.0, 40.0)
    idc_b = G.intervalos(b["phi"], b["C_bloq"], 270.0, 40.0)
    return dict(cfg=cfg, b=b, carga=ic, descarga=idc, carga_max=ic_b, descarga_max=idc_b, fuga_h=fuga_h, fuga_c=fuga_c,
                asiento=bool(b["asiento_ok"].all()), HC=b["HC_bloq_alguna"])


def fmt(iv):
    if not iv:
        return "ninguno"
    return " y ".join("[%+.2f, %+.2f]" % (a, bb) for a, bb in iv)


def ancho(iv):
    return sum(bb - a for a, bb in iv)


if __name__ == "__main__":
    casos = [(36.0, 4.5), (38.8, 4.5), (38.8, 4.7), (38.8, 4.9), (40.2, 4.9), (40.2, 5.1)]
    Ds = [4.01, 4.25, 4.50]
    filas = []
    print("| R_C | w | D pepita | cabe en alveolo | ventana de carga: alveolo conectado (grados) | ventana de descarga (grados) | fuga tolva-conducto | alveolos conectados fuera de ventana |")
    print("|---|---|---|---|---|---|---|---|")
    for R_C, w in casos:
        for D in Ds:
            e = evaluar(R_C, w, D)
            filas.append(dict(R_C=R_C, w=w, D=D, carga=e["carga"], descarga=e["descarga"], asiento=e["asiento"], HC=e["HC"], fuga_h=e["fuga_h"], fuga_c=e["fuga_c"]))
            print("| %.1f | %.1f | %.2f | %s | %s (%.1f) | %s (%.1f) | %s | %d / %d |" % (
                R_C, w, D, "si" if e["asiento"] else "NO", fmt(e["carga"]), ancho(e["carga"]), fmt(e["descarga"]), ancho(e["descarga"]),
                "SI" if e["HC"] else "no", e["fuga_h"], e["fuga_c"]))
            sys.stdout.flush()
    json.dump(filas, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "salidas", "estudio_geom.json"), "w"), default=lambda o: float(o), indent=1)
