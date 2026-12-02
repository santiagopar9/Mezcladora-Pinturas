# -*- coding: utf-8 -*-
# Figuras: (1) zonas del dosificador (carga / transporte cerrado / descarga) en posicion de aparcamiento; (2) margen N+1 contra velocidad.
import sys, os, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Wedge, Rectangle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "probetas"))
import geom2d as G
import probetas_v2 as PR
import sim_dosis as S

SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "salidas")
g = PR.geom_housing(38.8, 4.9)
cfg = G.Cfg(R_C=38.8, w=4.9, D=4.25, W_carga=g["W_carga"], W_descarga=g["W_descarga"], R_W_fix=g["R_W"])
m = G.Mundo(cfg, res=0.1)
theta = 4.5                                          # posicion de aparcamiento: pared centrada bajo las dos ventanas
F = m.libre(theta)
fig, ax = plt.subplots(figsize=(9, 10))
ext = [m.o, m.o + m.n * m.res, -m.half, m.half]
ax.imshow(~F, extent=ext, cmap="Greys", alpha=0.55, origin="upper")
R = cfg.R_W
# zonas: arco de transporte cerrado (izquierda, de 90 a 270 grados) y retorno (derecha)
ax.add_patch(Wedge((0, 0), cfg.R_O + 0.4, 90, 270, width=cfg.R_O + 0.4 - cfg.R_I + 3.0, fc="#f5c26b", ec="none", alpha=0.65, zorder=0))
ax.add_patch(Wedge((0, 0), cfg.R_O + 0.4, -90, 90, width=cfg.R_O + 0.4 - cfg.R_I + 3.0, fc="#c9d6e8", ec="none", alpha=0.65, zorder=0))
ax.add_patch(Rectangle((-cfg.W_carga / 2, cfg.R_I - 0.3), cfg.W_carga, cfg.R_O - cfg.R_I + 0.6, fc="#4caf50", alpha=0.8, zorder=3))
ax.add_patch(Rectangle((-cfg.W_descarga / 2, -cfg.R_O - 0.3), cfg.W_descarga, cfg.R_O - cfg.R_I + 0.6, fc="#e53935", alpha=0.8, zorder=3))
# pepitas en los alveolos del tramo de transporte (el alveolo cargado y los siguientes hasta la descarga)
for k in range(cfg.N):
    phi = (90.0 + theta + k * cfg.pitch) % 360.0
    Rs = cfg.seat_radius(cfg.D / 2.0)
    x, y = Rs * math.cos(math.radians(phi)), Rs * math.sin(math.radians(phi))
    if 94 < phi < 266:
        ax.add_patch(Circle((x, y), cfg.D / 2.0, fc="#d32f2f", ec="k", lw=0.5, zorder=4))
ax.text(0, cfg.R_O + 17, "TOLVA", ha="center", fontsize=11, weight="bold")
ax.text(0, -cfg.R_O - 15, "CONDUCTO -> sensor G_in -> camara", ha="center", fontsize=10)
ax.text(cfg.R_O + 2, 0, "retorno\n(alveolos vacios,\ntramo cerrado)", ha="left", va="center", fontsize=9)
ax.text(-cfg.R_O - 2, 0, "transporte cerrado\n(alveolos cargados)", ha="right", va="center", fontsize=9)
ax.text(cfg.W_carga / 2 + 1.2, cfg.R_O + 3.5, "ventana de carga (%.1f mm)" % cfg.W_carga, color="#2e7d32", fontsize=9)
ax.text(cfg.W_descarga / 2 + 1.2, -cfg.R_O - 4.5, "ventana de descarga (%.1f mm)" % cfg.W_descarga, color="#b71c1c", fontsize=9)
ax.set_xlim(-70, 70); ax.set_ylim(-cfg.R_O - 22, cfg.R_O + 30)
ax.set_aspect("equal")
ax.set_title("Dosificador en posicion de aparcamiento (R_C 38,8; canal 4,9; pepita 4,25)\nlos alveolos quedan con una pared centrada bajo ambas ventanas", fontsize=11)
plt.tight_layout()
plt.savefig(os.path.join(SAL, "zonas_dosificador.png"), dpi=130)
plt.close()

# figura 2: margen N+1
fs = np.arange(50, 1101, 25)
fig, ax = plt.subplots(figsize=(8, 4.5))
tau_peor = S.TAU_MED + 3 * S.TAU_SIG + 0.030
for cola, col in ((2, "#1565c0"), (10, "#2e7d32"), (50, "#ef6c00")):
    ax.plot(fs, [S.margen_N1(f, cola, tau=tau_peor)[0] for f in fs], color=col, label="cola %d pasos (tau peor caso)" % cola)
    ax.plot(fs, [S.margen_N1(f, cola)[0] for f in fs], color=col, ls="--", lw=1)
ax.axhline(S.MARGEN_SEG, color="k", ls=":", label="margen minimo %.1f grados" % S.MARGEN_SEG)
ax.axhline(0, color="r", lw=1)
ax.set_xlabel("velocidad (medios pasos/s)"); ax.set_ylabel("margen hasta liberar N+1 (grados)")
ax.set_title("Margen para que no se libere la pepita N+1 al parar\n(linea continua: tau + 3 sigma + 30 ms; discontinua: nominal)", fontsize=10)
ax.legend(fontsize=8); ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(SAL, "margen_N1.png"), dpi=130)
print("figuras ok")
