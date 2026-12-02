# -*- coding: utf-8 -*-
# Ensamble CadQuery del mini: coloca las piezas en el mundo, mide altura total e interferencias.
import math, itertools
import cadquery as cq
import mini_def as D
import build_cq as B


def colocar(s, ang_z=0.0, pos=(0, 0, 0), rot_local=None):
    """Aplica rotacion local (eje, grados) y luego giro en Z y traslacion."""
    if rot_local:
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(*rot_local[0]), rot_local[1])
    return s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), ang_z).translate(cq.Vector(*pos))


def mundo(p, S):
    """Devuelve lista (nombre, solido) en coordenadas de mundo."""
    L = []
    # bloque inferior
    L.append(("base", S["base"].translate(cq.Vector(0, 0, p.Z_BB))))
    L.append(("tt", colocar(S["tt"], 0, (0, 0, p.Z_BT))))
    L.append(("vaso", S["vaso"].translate(cq.Vector(0, 0, p.Z_VB))))
    L.append(("mezclador", S["mezclador"].translate(cq.Vector(0, 0, p.Z_MT + 0.5))))
    ag = p.ANG_GATE - 90.0                          # marco local de la cubierta: +X apunta al angulo 270 (hacia -Y del mundo)
    L.append(("deck4", colocar(S["deck4"], p.ANG_GATE, (0, 0, p.Z_GD - p.E_DECK4))))
    L.append(("barra", colocar(S["barra"], p.ANG_GATE, (0, 0, p.Z_GD - p.E_DECK4 + p.E_DECK4 + 0.0))))
    L.append(("ducto", colocar(S["ducto"], 0, (p.R_GATE * math.cos(math.radians(p.ANG_GATE)), p.R_GATE * math.sin(math.radians(p.ANG_GATE)), p.H_CUP - 18.0))))
    gx, gy = p.R_GATE * math.cos(math.radians(p.ANG_GATE)), p.R_GATE * math.sin(math.radians(p.ANG_GATE))
    L.append(("copa", S["copa"].translate(cq.Vector(gx, gy, 0))))
    L.append(("embudo", S["embudo"].translate(cq.Vector(0, 0, p.Z_EMB0))))
    L.append(("decksup", S["decksup"].translate(cq.Vector(0, 0, p.DECK_TOP - p.DECK_E))))
    for k, (sx, sy) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
        L.append(("pata_%d" % k, S["pata"].translate(cq.Vector(sx * p.POSTE, sy * p.POSTE, 0))))
        L.append(("poste_%d" % k, S["poste"].translate(cq.Vector(sx * p.POSTE, sy * p.POSTE, p.Z_BT))))
    # servo de la barra: girado 180 grados sobre Y (eje hacia arriba), orejas bajo la cubierta; J con pasador hacia arriba
    a = math.radians(p.ANG_GATE)
    wx = p.X_S4 * math.cos(a) - p.Y_S4 * math.sin(a)
    wy = p.X_S4 * math.sin(a) + p.Y_S4 * math.cos(a)
    L.append(("sg90_barra", colocar(S["sg90"], p.ANG_GATE, (wx, wy, p.Z_GD - p.E_DECK4 - 2.5), rot_local=((0, 1, 0), 180))))
    # brazo J de la barra: se voltea (X 180) y se gira en Z hasta 90 - PHI_G (barra cerrada)
    sj = S["brazoJ"].rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)
    sj = sj.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 90.0 - p.PHI_G)
    L.append(("brazoJ_barra", colocar(sj, p.ANG_GATE, (wx, wy, p.Z_GD + 11.0))))
    # modulos
    for i, a in enumerate(p.ANG_MOD):
        pos = (p.R_MOD * math.cos(math.radians(a)), p.R_MOD * math.sin(math.radians(a)), p.Z_EJE)
        for nm in ("rueda", "carcasa", "tapa", "tolva", "compuerta", "nema"):
            L.append(("%s_%d" % (nm, i), colocar(S[nm], a, pos)))
        px, pz = p.PX, p.PZ
        L.append(("aspa_%d" % i, colocar(S["aspa"], a, (pos[0] + px * math.cos(math.radians(a)), pos[1] + px * math.sin(math.radians(a)), pos[2] + pz))))
        L.append(("tubo_%d" % i, colocar(S["tubo"], a, (pos[0], pos[1], pos[2] + p.Z_SEAT))))
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        def loc(x, y):                                   # punto local del modulo -> mundo (x, y)
            return (pos[0] + x * ca - y * sa, pos[1] + x * sa + y * ca)
        sx, sy = loc(p.X_SRV, p.Y_SRV)
        L.append(("sg90_%d" % i, colocar(S["sg90"], a + 180.0, (sx, sy, pos[2] + p.Z_E))))
        L.append(("brazoJ_%d" % i, colocar(S["brazoJ"], a, (sx, sy, pos[2] + p.Z_J0), rot_local=((0, 0, 1), -p.PHI_C))))
        L.append(("sensor_%d" % i, colocar(S["sensor"], a, (pos[0], pos[1], pos[2] - (p.R_W + 9.0)))))
    return L


if __name__ == "__main__":
    p = D.params()
    S = {k: B.construir(v) for k, v in B.piezas(p).items()}
    L = mundo(p, S)
    zmax = max(s.BoundingBox().zmax for n, s in L); zmin = min(s.BoundingBox().zmin for n, s in L)
    print("altura total sobre la mesa: %.1f mm (zmin %.1f)  DECK_TOP %.1f Z_EJE %.1f Z_BB %.1f" % (zmax, zmin, p.DECK_TOP, p.Z_EJE, p.Z_BB))
    print("tope de piezas:", sorted(((round(s.BoundingBox().zmax, 1), n) for n, s in L), reverse=True)[:5])
    ign = lambda a, b: False
    malos = []
    for (na, a), (nb, b) in itertools.combinations(L, 2):
        ba, bb = a.BoundingBox(), b.BoundingBox()
        if ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin or ba.zmax < bb.zmin or bb.zmax < ba.zmin:
            continue
        v = a.intersect(b).Volume()
        if v > 0.05:
            malos.append((na, nb, round(v, 2)))
    for m in malos:
        print("INTERF", m)
    print("total interferencias", len(malos))
