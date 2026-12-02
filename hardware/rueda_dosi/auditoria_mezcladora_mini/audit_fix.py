# Comprobacion geometrica de dos correcciones propuestas (no modifica ningun archivo del proyecto).
import math, numpy as np
from collections import deque
import mini_def as D
p = D.params()
def bfs(ok, start):
    vis = np.zeros(ok.shape, bool); q = deque([start]); vis[start] = True; pts = [start]
    while q:
        i, j, k = q.popleft()
        for di, dj, dk in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            a, b, c = i+di, j+dj, k+dk
            if 0 <= a < ok.shape[0] and 0 <= b < ok.shape[1] and 0 <= c < ok.shape[2] and ok[a,b,c] and not vis[a,b,c]:
                vis[a,b,c] = True; q.append((a,b,c))
    return vis
rb = 2.025
# (1) salida del sensor: acortar el sensor 's' mm (sube su cara de abajo) y ver si la pepita sale hacia el centro
T = p.T; c22 = math.cos(math.radians(p.slope_deg))
z_top = p.Z_EJE - (p.R_W + 9.0)
cone = lambda r: p.Z_EMB0 + (r - p.R_PICO_I) * T
for s in (0.0, 1.0, 1.5, 2.0, 3.0):
    zb = z_top - (p.SEN_H - s)
    h = 0.08
    xs = np.arange(p.R_MOD - 14, p.R_MOD + 4, h); ys = np.arange(-7, 7 + 1e-9, h); zs = np.arange(zb - 10, z_top + 1, h)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij"); R = np.sqrt(X*X + Y*Y); rs = np.sqrt((X - p.R_MOD)**2 + Y*Y)
    dr = np.maximum(np.maximum(2.5 - rs, 0), rs - 5.5); dz = np.maximum(np.maximum(zb - Z, 0), Z - z_top)
    d = np.minimum(np.sqrt(dr*dr + dz*dz), (Z - cone(R)) * c22)
    ok = d >= rb
    st = (int(np.argmin(abs(xs - p.R_MOD))), int(np.argmin(abs(ys))), int(np.argmin(abs(zs - (zb + 3)))))
    vis = bfs(ok, st) if ok[st] else np.zeros(ok.shape, bool)
    xmin = xs[np.where(vis.any(axis=(1, 2)))[0].min()] if vis.any() else float("nan")
    print("sensor acortado %.1f mm (hueco bajo su eje %.2f mm): radio minimo alcanzado %.2f -> %s" % (s, zb - cone(p.R_MOD), xmin, "SALE" if xmin < p.R_MOD - 8 else "atrapada"))
# (2) pico -> vaso: bajar el tope del mezclador (aspas mas bajas) y ver si la pepita llega al fondo
Zvb = p.Z_VB; z_pico = p.Z_EMB0 - 5.0 - Zvb; za0 = p.V_FONDO + 1.5
def box_d(x, y, z, x0, x1, y0, y1, z0, z1):
    dx = np.maximum(np.maximum(x0 - x, 0), x - x1); dy = np.maximum(np.maximum(y0 - y, 0), y - y1); dz = np.maximum(np.maximum(z0 - z, 0), z - z1)
    return np.sqrt(dx*dx + dy*dy + dz*dz)
for top in (20.5, 16.0, 14.0, 12.0, 10.0):
    h = 0.1
    xs = np.arange(-18.5, 18.5 + 1e-9, h); zs = np.arange(3.0, 27.0 + 1e-9, h)
    X, Y, Z = np.meshgrid(xs, xs, zs, indexing="ij"); R = np.sqrt(X*X + Y*Y)
    dr = np.maximum(np.maximum(p.R_PICO_I - R, 0), R - (p.R_PICO_I + 2)); dz = np.maximum(z_pico - Z, 0)
    d = np.sqrt(dr*dr + dz*dz)
    d = np.minimum(d, np.sqrt(np.maximum(R - 4, 0)**2 + np.maximum(Z - top, 0)**2))
    d = np.minimum(d, box_d(X, Y, Z, -1.5, 1.5, -p.R_ASPA_M, p.R_ASPA_M, za0, top))
    d = np.minimum(d, box_d(X, Y, Z, -p.R_ASPA_M, p.R_ASPA_M, -1.5, 1.5, za0, top))
    d = np.minimum(d, p.V_ID/2 - R); d = np.minimum(d, Z - p.V_FONDO)
    ok = d >= rb
    st = (int(round(18.5/h)), int(round(18.5/h)), int(round((26 - 3)/h)))
    vis = bfs(ok, st)
    zmin = zs[np.where(vis.any(axis=(0, 1)))[0].min()]
    print("tope del mezclador a %.1f mm sobre el fondo exterior (hueco con el pico %.1f mm): z minimo del centro %.2f -> %s" % (top, z_pico - top, zmin, "LLEGA al fondo" if zmin < 6 else "bloqueada"))
