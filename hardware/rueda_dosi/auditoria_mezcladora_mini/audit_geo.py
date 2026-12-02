# Auditoria geometrica (solo lectura): sondas esfericas del tamano de la pepita en el marco local del modulo.
import math, cadquery as cq
import mini_def as D, build_cq as B
p = D.params()
print("R_C=%.3f R_W=%.3f A_ALV=%.2f R_ARO_I=%.3f R_ARO_E=%.3f Z_P=%d DIST_P=%.3f R_ASPA=%.3f PX=%.3f PZ=%.3f" % (
    p.R_C, p.R_W, p.A_ALV, p.R_ARO_I, p.R_ARO_E, p.Z_P, p.DIST_P, p.R_ASPA, p.PX, p.PZ))
print("engrane rueda: r=%.2f ra=%.2f rf=%.2f" % (p.M_G*p.Z_G/2, p.M_G*p.Z_G/2+p.M_G, p.M_G*p.Z_G/2-1.25*p.M_G))
print("compuerta z %.3f..%.3f ; fondo alveolo r=%.3f ; tope pepita asentada r=%.3f" % (p.Z_COMP0, p.Z_COMP1, p.R_C-p.A_ALV/2, p.R_C+p.D_PEP/2))
# pared minima entre alveolos (canal de ancho A_ALV, paso angular 9 grados) en funcion del radio
for r in (p.R_C, p.R_C+1, p.R_W):
    print("  pared entre alveolos a r=%.2f: %.3f mm" % (r, 2*r*math.sin(math.radians(p.PASO_ALV/2))*1.0 - p.A_ALV))
S = {k: B.construir(v) for k, v in {"rueda": D.pieza_rueda(p), "carcasa": D.pieza_carcasa(p), "tapa": D.pieza_tapa(p),
     "tolva": D.pieza_tolva(p), "compuerta": D.pieza_compuerta(p), "aspa": D.pieza_aspa(p), "nema": D.comprado_nema(p)}.items()}
S["aspa"] = S["aspa"].translate(cq.Vector(p.PX, 0, p.PZ))
obst = None
for k in ("rueda", "carcasa", "tapa", "tolva", "aspa", "nema"):
    obst = S[k] if obst is None else obst.fuse(S[k])
def libre(x, y, z, r):
    s = cq.Solid.makeSphere(r, cq.Vector(x, y, z))
    return obst.intersect(s).Volume() < 1e-4
for rb in (2.005, 2.025):
    print("== pepita D%.2f" % (2*rb))
    # 1) pepita en el alveolo horizontal (theta=0, x=+R_C) desplazandose hacia atras (-y)
    for y in (0, -1.5, -3, -4.5, -6, -8, -10):
        print("   alveolo a 0 grados, centro r=%.2f, y=%5.1f: %s" % (p.R_C, y, "LIBRE" if libre(p.R_C, y, 0, rb) else "choca"))
    # 2) vacio anular detras de la rueda: varias posiciones angulares
    for ang in (0, 45, 180, 225, 270, 315):
        a = math.radians(ang); r = 35.8
        print("   vacio detras de la rueda ang %3d, r=%.1f, y=-8: %s" % (ang, r, "LIBRE" if libre(r*math.cos(a), -8, r*math.sin(a), rb) else "choca"))
