# Auditoria: puede la pepita salir del sensor (tubo D5) y rodar por el cono del embudo hacia el centro?
import math, numpy as np
from collections import deque
import mini_def as D
p = D.params()
T = p.T; c22 = math.cos(math.radians(p.slope_deg))
z_sens_top = p.Z_EJE - (p.R_W + 9.0)        # boca de arriba del sensor (mundo)
z_sens_bot = z_sens_top - p.SEN_H
def cone_top(r):
    return p.Z_EMB0 + (r - p.R_PICO_I) * T
print("sensor: z %.2f..%.2f (bore D%.1f, OD %.1f); cono bajo el eje del sensor (r=%.1f) z=%.2f -> hueco vertical %.2f mm" % (
    z_sens_bot, z_sens_top, 2*2.5, 11.0, p.R_MOD, cone_top(p.R_MOD), z_sens_bot - cone_top(p.R_MOD)))
for r in (p.R_MOD - 5.5, p.R_MOD - 2.5, p.R_MOD, p.R_MOD + 2.5, p.R_MOD + 5.5):
    print("   r=%.1f: cono z=%.2f, hueco hasta la cara de abajo del sensor %.2f" % (r, cone_top(r), z_sens_bot - cone_top(r)))
print("R_END (fin del cono) = %.2f" % p.R_END)
for rb in (2.005, 2.025):
    h = 0.08
    xs = np.arange(p.R_MOD - 14, p.R_MOD + 4, h); ys = np.arange(-7, 7 + 1e-9, h); zs = np.arange(z_sens_bot - 10, z_sens_bot + 8, h)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    R = np.sqrt(X * X + Y * Y)
    rs = np.sqrt((X - p.R_MOD) ** 2 + Y * Y)                    # distancia al eje del sensor
    dr = np.maximum(np.maximum(2.5 - rs, 0), rs - 5.5); dz = np.maximum(np.maximum(z_sens_bot - Z, 0), Z - z_sens_top)
    d = np.sqrt(dr * dr + dz * dz)                             # tubo del sensor
    d = np.minimum(d, (Z - cone_top(R)) * c22)                 # cono (plano local)
    ok = d >= rb
    i0 = np.argmin(abs(xs - p.R_MOD)); j0 = np.argmin(abs(ys)); k0 = np.argmin(abs(zs - (z_sens_bot + 6)))
    vis = np.zeros(ok.shape, bool); q = deque([(i0, j0, k0)]); vis[i0, j0, k0] = ok[i0, j0, k0]
    if not ok[i0, j0, k0]:
        print("arranque bloqueado"); continue
    xmin = 1e9
    while q:
        i, j, k = q.popleft(); xmin = min(xmin, xs[i])
        for di, dj, dk in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            a, b, c = i+di, j+dj, k+dk
            if 0 <= a < ok.shape[0] and 0 <= b < ok.shape[1] and 0 <= c < ok.shape[2] and ok[a,b,c] and not vis[a,b,c]:
                vis[a,b,c] = True; q.append((a,b,c))
    print("pepita D%.2f: radio minimo alcanzable del centro = %.2f (el sensor termina en r=%.1f) -> %s" % (
        2*rb, xmin, p.R_MOD - 5.5, "SALE hacia el embudo" if xmin < p.R_MOD - 8 else "ATRAPADA bajo el sensor"))
