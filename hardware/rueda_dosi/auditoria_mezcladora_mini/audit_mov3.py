# Barrido de los mecanismos servo-compuerta y servo-barra: interferencias en varias posiciones del recorrido.
import math, cadquery as cq, mini_def as D, build_cq as B, ens_cq as E
p = D.params(); S = {k: B.construir(v) for k, v in B.piezas(p).items()}
L = dict(E.mundo(p, S)); V = cq.Vector
def vol(a, b):
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if ba.xmax<bb.xmin or bb.xmax<ba.xmin or ba.ymax<bb.ymin or bb.ymax<ba.ymin or ba.zmax<bb.zmin or bb.zmax<ba.zmin: return 0.0
    return a.intersect(b).Volume()
i, a = 0, p.ANG_MOD[0]
ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
pos = (p.R_MOD*ca, p.R_MOD*sa, p.Z_EJE)
ey = V(-sa, ca, 0)
sx, sy = pos[0] + p.X_SRV*ca - p.Y_SRV*sa, pos[1] + p.X_SRV*sa + p.Y_SRV*ca
for phi in (-p.PHI_C, -p.PHI_C/2, 0.0, p.PHI_C/2, p.PHI_C):
    d = p.R_HORN_C*(math.sin(math.radians(phi)) + math.sin(math.radians(p.PHI_C)))
    comp = L["compuerta_0"].translate(ey*d)
    J = L["brazoJ_0"].rotate(V(sx, sy, 0), V(sx, sy, 1), phi + p.PHI_C)
    res = {k: round(vol(comp, L[k]), 2) for k in ("carcasa_0","tapa_0","tolva_0","sg90_0","rueda_0","aspa_0")}
    res.update({"J-"+k: round(vol(J, L[k]), 2) for k in ("tolva_0","sg90_0","tapa_0","carcasa_0")})
    res["J-compuerta_movida"] = round(vol(J, comp), 2)
    print("phi %+6.2f d=%5.2f" % (phi, d), {k: v for k, v in res.items() if v > 0.01} or "sin interferencias")
# barra de salida
ag = math.radians(p.ANG_GATE)
ex = V(math.cos(ag), math.sin(ag), 0)
wx = p.X_S4*math.cos(ag) - p.Y_S4*math.sin(ag); wy = p.X_S4*math.sin(ag) + p.Y_S4*math.cos(ag)
for tb in (p.PHI_G, 0.0, -p.PHI_G):
    db = p.R_HORN4*(math.sin(math.radians(tb)) - math.sin(math.radians(p.PHI_G)))
    bar = L["barra"].translate(ex*db)
    J = L["brazoJ_barra"].rotate(V(wx, wy, 0), V(wx, wy, 1), p.PHI_G - tb)
    res = {k: round(vol(bar, L[k]), 2) for k in ("vaso","deck4","ducto","sg90_barra","mezclador","base")}
    res.update({"J-"+k: round(vol(J, L[k]), 2) for k in ("deck4","sg90_barra","vaso","base")})
    res["J-barra_movida"] = round(vol(J, bar), 2)
    print("barra tb %+6.2f db=%5.2f" % (tb, db), {k: v for k, v in res.items() if v > 0.01} or "sin interferencias")
