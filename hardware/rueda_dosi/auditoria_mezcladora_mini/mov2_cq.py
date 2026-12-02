import math, cadquery as cq, mini_def as D, build_cq as B, ens_cq as E
p = D.params(); S = {k: B.construir(v) for k, v in B.piezas(p).items()}
L = dict(E.mundo(p, S)); V = cq.Vector
def vol(a, b):
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if ba.xmax<bb.xmin or bb.xmax<ba.xmin or ba.ymax<bb.ymin or bb.ymax<ba.ymin or ba.zmax<bb.zmin or bb.zmax<ba.zmin: return 0.0
    return a.intersect(b).Volume()
for ang in (0, 45, 90):
    m = L["mezclador"].rotate(V(0,0,0), V(0,0,1), ang)
    print("mezclador", ang, {k: round(vol(m, L[k]), 2) for k in ("vaso","embudo","tt","deck4","barra","decksup")})
for d in (0, -3.5, -7):
    b = L["barra"].translate(V(0, 0, 0))
    # desplazamiento en x local (marco girado 270): mundo (0, +d*?) -> x local = -y mundo, mover d en x local => y mundo -d
    b = b.translate(V(0, -d, 0))
    print("barra", d, {k: round(vol(b, L[k]), 2) for k in ("vaso","deck4","ducto","base")})
