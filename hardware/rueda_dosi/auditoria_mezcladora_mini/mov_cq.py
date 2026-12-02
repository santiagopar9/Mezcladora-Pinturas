import math, cadquery as cq, mini_def as D, build_cq as B
p = D.params(); S = {k: B.construir(v) for k, v in B.piezas(p).items()}
fijos = {k: S[k] for k in ("carcasa", "tapa", "tolva", "nema")}
V = cq.Vector
def rueda(th): return S["rueda"].rotate(V(0,0,0), V(0,1,0), th)
def aspa(th): return S["aspa"].translate(V(0,0,0)).rotate(V(0,0,0), V(0,1,0), -th*p.Z_G/p.Z_P)  # gira sobre su propio eje
def aspa_en(th):
    a = S["aspa"].rotate(V(0,0,0), V(0,1,0), -th*p.Z_G/p.Z_P)
    return a.translate(V(p.PX, 0, p.PZ))
def vol(a, b):
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if ba.xmax<bb.xmin or bb.xmax<ba.xmin or ba.ymax<bb.ymin or bb.ymax<ba.ymin or ba.zmax<bb.zmin or bb.zmax<ba.zmin: return 0.0
    return a.intersect(b).Volume()
peor = {}
for th in [0, 1, 2, 3, 4.5, 9, 13.5, 22.5, 45, 90, 180, 270]:
    r, a = rueda(th), aspa_en(th)
    out = {"rueda-aspa": vol(r, a), "rueda-carcasa": vol(r, fijos["carcasa"]), "rueda-tapa": vol(r, fijos["tapa"]), "rueda-tolva": vol(r, fijos["tolva"]), "rueda-nema": vol(r, fijos["nema"]),
           "aspa-carcasa": vol(a, fijos["carcasa"]), "aspa-tapa": vol(a, fijos["tapa"]), "aspa-tolva": vol(a, fijos["tolva"])}
    for k, v in out.items(): peor[k] = max(peor.get(k, 0), v)
    print(th, {k: round(v, 2) for k, v in out.items() if v > 0.05})
print("peor", {k: round(v, 2) for k, v in peor.items()})
# compuerta recorrido
for y in (0, 4.5, 9):
    c = S["compuerta"].translate(V(0, y, 0)); print("compuerta +%.1f" % y, {k: round(vol(c, S[k]), 2) for k in ("rueda","carcasa","tapa","tolva","brazoJ")})
