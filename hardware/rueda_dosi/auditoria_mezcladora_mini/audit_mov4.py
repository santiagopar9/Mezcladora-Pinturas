import math, cadquery as cq, mini_def as D, build_cq as B
p = D.params(); V = cq.Vector
# marco local del modulo: compuerta (local) y J colocado como en ens_cq pero en local: J en (X_SRV, Y_SRV, Z_J0) girado -PHI_C
comp0 = B.construir(D.pieza_compuerta(p))
J0 = B.construir(D.pieza_brazoJ(p)).rotate(V(0,0,0), V(0,0,1), -p.PHI_C).translate(V(p.X_SRV, p.Y_SRV, p.Z_J0))
y_ran = p.Y_SRV - p.CARRERA_C/2
print("ranura de la orejeta: centro y=%.2f (marco de la compuerta), z %.2f..%.2f; J: z %.2f..%.2f, pasador hasta z %.2f" % (
    y_ran, p.Z_OR0, p.Z_OR1, p.Z_J0, p.Z_J0+4, p.Z_J0-5.5))
for sgn in (1, -1):
    for phi in (-p.PHI_C, -p.PHI_C/2, 0.0, p.PHI_C/2, p.PHI_C):
        d = p.R_HORN_C*(math.sin(math.radians(phi)) + math.sin(math.radians(p.PHI_C)))
        comp = comp0.translate(V(0, d, 0))
        J = J0.rotate(V(p.X_SRV, p.Y_SRV, 0), V(p.X_SRV, p.Y_SRV, 1), sgn*(phi + p.PHI_C))
        it = J.intersect(comp); v = it.Volume()
        pin_ang = math.radians(-p.PHI_C + sgn*(phi + p.PHI_C))
        pin = (p.X_SRV + p.R_HORN_C*math.cos(pin_ang), p.Y_SRV + p.R_HORN_C*math.sin(pin_ang))
        txt = ""
        if v > 0.01:
            bb = it.BoundingBox(); txt = "interseccion x[%.1f,%.1f] y[%.1f,%.1f] z[%.1f,%.1f]" % (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)
        print("giro %+d phi %+6.2f d %5.2f pasador (%.2f, %.2f) centro ranura y=%.2f  V=%.2f %s" % (sgn, phi, d, pin[0], pin[1], y_ran + d, v, txt))
