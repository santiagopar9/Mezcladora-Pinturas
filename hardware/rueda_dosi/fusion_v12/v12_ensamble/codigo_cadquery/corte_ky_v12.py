# -*- coding: utf-8 -*-
"""Corte a z = -5,8 (mitad de la placa del KY-003) del modulo en su marco local, visto desde atras: carcasa, cubierta, motor y sensor.
Muestra que la placa 21 x 30 cabe en su bolsillo, fuera del collar y de las orejas del motor, con el abultamiento de la cubierta."""
import os, sys, io
import numpy as np, trimesh, cadquery as cq
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maquina_v8 as W
M = W.M
def malla(w, tol=0.05):
    sh = w.val() if hasattr(w, "val") else w
    v, f = sh.tessellate(tol, 0.2)
    return trimesh.Trimesh(np.array([[p.x, p.y, p.z] for p in v]), np.array(f), process=True)
piezas = [("cubierta", W.cubierta_trasera(), "#b8c4d6"), ("carcasa", W.carcasa7(), "#d9a066"), ("motor", M.motor_28byj(), "#777777"), ("KY-003", M.ky003(), "#1c1c1c")]
ZC = float(os.environ.get("ZC", "-5.8"))
fig, ax = plt.subplots(figsize=(11, 8))
for n, s, col in piezas:
    m = malla(s)
    sec = m.section(plane_origin=[0, 0, ZC], plane_normal=[0, 0, 1])
    if sec is None: continue
    p2, _ = sec.to_2D() if False else (None, None)
    for ent in sec.discrete:
        ax.fill(ent[:, 0], ent[:, 1], color=col, alpha=0.55, lw=0.6, ec="k")
ax.plot([M.KY_CHIP[0]], [M.KY_CHIP[1]], "r+", ms=14); ax.plot([0], [0], "k+", ms=10)
ax.set_aspect("equal"); ax.set_xlabel("x local (mm, radial hacia afuera)"); ax.set_ylabel("y local (mm, arriba)")
ax.set_title("Corte z = %.1f mm visto desde atras: carcasa (ocre), cubierta (azul), motor (gris), KY-003 (negro); + rojo = chip" % ZC, fontsize=9)
ax.grid(alpha=0.3); plt.tight_layout(); plt.savefig("corte_ky_v12.png", dpi=130)
print("ok")
