# Auditoria: puede una pepita pasar del pico del embudo al vaso de mezcla con el mezclador quieto?
# Busqueda en anchura sobre una rejilla de posiciones del centro de la pepita (configuracion libre si la esfera no toca nada).
import math, numpy as np
from collections import deque
import mini_def as D
p = D.params()
Zvb = p.Z_VB
# cotas en el marco del vaso (z = 0 en el fondo exterior del vaso), tomadas de mini_def / ens_cq
z_suelo = p.V_FONDO
r_vaso = p.V_ID / 2
z_mez_top = (p.Z_MT + 0.5) + (p.Z_VB + p.V_FONDO + 17.5 - (p.Z_MT + 0.5)) - Zvb      # tope del cubo del mezclador
za0 = p.Z_VB + p.V_FONDO + 1.5 - Zvb                                                 # base de las aspas
z_pico_bot = p.Z_EMB0 - 5.0 - Zvb
r_pico = p.R_PICO_I
print("fondo interior z=%.2f, tope mezclador z=%.2f, aspas z=%.2f..%.2f, pico: fondo z=%.2f r_int=%.2f, borde vaso z=%.2f" % (
    z_suelo, z_mez_top, za0, za0 + 16.0, z_pico_bot, r_pico, p.V_FONDO + p.V_H))
print("hueco vertical pico -> tope del mezclador = %.2f mm" % (z_pico_bot - z_mez_top))
def box_d(x, y, z, x0, x1, y0, y1, z0, z1):
    dx = np.maximum(np.maximum(x0 - x, 0), x - x1); dy = np.maximum(np.maximum(y0 - y, 0), y - y1); dz = np.maximum(np.maximum(z0 - z, 0), z - z1)
    return np.sqrt(dx * dx + dy * dy + dz * dz)
for rb in (2.005, 2.025):
    h = 0.1
    xs = np.arange(-18.5, 18.5 + 1e-9, h); zs = np.arange(3.0, 27.0 + 1e-9, h)
    X, Y, Z = np.meshgrid(xs, xs, zs, indexing="ij")
    R = np.sqrt(X * X + Y * Y)
    d = np.full(X.shape, 1e9)
    # pared del pico (anillo r 6..8 desde z_pico_bot hacia arriba)
    dr = np.maximum(np.maximum(r_pico - R, 0), R - (r_pico + 2.0)); dz = np.maximum(z_pico_bot - Z, 0)
    d = np.minimum(d, np.sqrt(dr * dr + dz * dz))
    d = np.minimum(d, np.sqrt(np.maximum(R - p.D_HUB / 2, 0) ** 2 + np.maximum(Z - z_mez_top, 0) ** 2))      # cubo
    d = np.minimum(d, box_d(X, Y, Z, -1.5, 1.5, -p.R_ASPA_M, p.R_ASPA_M, za0, za0 + 16.0))                   # aspa 1
    d = np.minimum(d, box_d(X, Y, Z, -p.R_ASPA_M, p.R_ASPA_M, -1.5, 1.5, za0, za0 + 16.0))                   # aspa 2
    d = np.minimum(d, r_vaso - R)                                                                           # pared del vaso
    d = np.minimum(d, Z - z_suelo)                                                                          # fondo
    ok = d >= rb
    # arranque: dentro del pico, arriba
    iz0 = int(round((26.0 - 3.0) / h)); ix0 = int(round(18.5 / h))
    if not ok[ix0, ix0, iz0]:
        print("arranque bloqueado"); continue
    vis = np.zeros(ok.shape, bool); q = deque([(ix0, ix0, iz0)]); vis[ix0, ix0, iz0] = True
    zmin = 99.0
    while q:
        i, j, k = q.popleft(); zmin = min(zmin, zs[k])
        for di, dj, dk in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            a, b, c = i + di, j + dj, k + dk
            if 0 <= a < ok.shape[0] and 0 <= b < ok.shape[1] and 0 <= c < ok.shape[2] and ok[a, b, c] and not vis[a, b, c]:
                vis[a, b, c] = True; q.append((a, b, c))
    print("pepita D%.2f: altura minima alcanzable del centro desde el pico = %.2f (centro sobre el fondo seria %.2f) -> %s" % (
        2 * rb, zmin, z_suelo + rb, "PASA al vaso" if zmin < 10 else "BLOQUEADA en el pico"))
