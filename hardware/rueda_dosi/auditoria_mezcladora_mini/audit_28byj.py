# Envolvente del 28BYJ-48 (cotas del PDF de Kiatronics) colocada en lugar del NEMA 17: interferencias en el ensamble.
# Supuestos marcados: espesor de las orejas 1.0 mm (el PDF no lo acota); fondo del cuerpo 19 mm detras de la cara de montaje.
import math, itertools, cadquery as cq, mini_def as D, build_cq as B, ens_cq as E
p = D.params(); S = {k: B.construir(v) for k, v in B.piezas(p).items()}
L = E.mundo(p, S); V = cq.Vector
Y_CARA = p.Y_PLACA0                     # cara de montaje contra la cara trasera de la placa (y = -16)
def byj(direc):
    """direc: direccion (x,z) unitaria del centro del cuerpo respecto al eje del eje de salida (el PDF: 8 mm)."""
    ux, uz = direc; vx, vz = -uz, ux        # eje de las orejas, perpendicular
    cx, cz = 8.0 * ux, 8.0 * uz
    pl = lambda y0: cq.Plane(origin=(0, y0, 0), xDir=(1, 0, 0), normal=(0, -1, 0))   # normal -Y: extruye hacia -Y
    cuerpo = cq.Workplane(pl(Y_CARA)).center(cx, -cz).circle(14.0).extrude(19.0).val()
    # (en el plano con normal -Y, la coordenada v del boceto es -z del mundo; por eso -cz)
    orejas = cq.Workplane(pl(Y_CARA)).center(cx, -cz).rect(42.0 if abs(vx) > 0.5 else 7.0, 7.0 if abs(vx) > 0.5 else 42.0).extrude(1.0).val()
    caja_c = (cx + ux * (14.0 + 3.0) / 2 * 1.0, cz + uz * (14.0 + 3.0) / 2)            # cubierta de cables: de 0 a 17 mm desde el centro
    w_u, w_v = (17.0, 14.6) if abs(ux) > 0.5 else (14.6, 17.0)
    cables = cq.Workplane(pl(Y_CARA)).center(cx + ux * 8.5, -(cz + uz * 8.5)).rect(w_u, w_v).extrude(19.0).val()
    resalte = cq.Workplane("XZ", origin=(0, Y_CARA + 1.5, 0)).circle(4.5).extrude(1.5).val()   # Workplane XZ extruye hacia -Y
    eje = cq.Workplane("XZ", origin=(0, Y_CARA + 10.0, 0)).circle(2.5).extrude(8.5).val()
    return cuerpo.fuse(orejas).fuse(cables).fuse(resalte).fuse(eje)
for nombre, d in (("cuerpo abajo (-z)", (0, -1)), ("cuerpo arriba (+z)", (0, 1)), ("cuerpo hacia afuera (+x)", (1, 0)), ("cuerpo hacia el centro (-x)", (-1, 0))):
    m = byj(d)
    bb = m.BoundingBox()
    malos = []
    for i, a in enumerate(p.ANG_MOD):
        pos = (p.R_MOD * math.cos(math.radians(a)), p.R_MOD * math.sin(math.radians(a)), p.Z_EJE)
        mw = E.colocar(m, a, pos)
        for n, s in L:
            if n.startswith("nema"):
                continue
            v = mw.intersect(s).Volume() if mw.BoundingBox().xmin < s.BoundingBox().xmax else mw.intersect(s).Volume()
            if v > 0.05:
                malos.append(("mod%d" % i, n, round(v, 1)))
    print("%-28s envolvente local x[%.1f,%.1f] y[%.1f,%.1f] z[%.1f,%.1f] -> interferencias: %s" % (
        nombre, bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, malos if malos else "ninguna"))
# acople: el eje sale 10 mm desde la cara de montaje; donde termina respecto a la rueda
print("punta del eje en y=%.1f; cubo de la rueda y %.1f..%.1f; agujero de la rueda y -12..4; prisionero en y=-9.5; engrane -7.5..-3; disco -3..3" % (Y_CARA + 10.0, -11.5, p.Y_G0))
print("enganche eje-cubo: %.1f mm (de y=-11.5 a la punta); tramo con planos: los ultimos 6 mm (y %.1f..%.1f)" % (Y_CARA + 10.0 + 11.5, Y_CARA + 4.0, Y_CARA + 10.0))
