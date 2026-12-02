# -*- coding: utf-8 -*-
"""
PROBETAS DE IMPRESION de la mezcladora v2 (CadQuery -> STL y STEP). Todo en mm. Cada probeta tiene un criterio de aprobacion
(ver LEEME_probetas.md). Ninguna de estas piezas es una pieza final de la maquina.

Marco comun de las piezas de rueda: eje de la rueda = Z; plano de la rueda = XY; la gravedad del ensayo va en -Y (se sostiene la probeta
vertical, con la placa trasera hacia la pared): tolva ARRIBA (+Y), conducto de salida ABAJO (-Y).
Holguras DIAMETRALES de la tabla unica params_v2.py.
"""
import math, os, sys
import cadquery as cq
from shapely.geometry import Polygon, box as sbox, MultiPolygon
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # v9: params de modelo9 primero
import params_v2 as P

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl")
os.makedirs(OUT, exist_ok=True)

HOL_PRESS, HOL_MOVIL, HOL_SERVO = P.v("hol_press"), P.v("hol_movil"), P.v("hol_servo")
D_M3_PASA, D_M3_ROSCA = P.v("d_M3_pasa"), P.v("d_M3_rosca")
D_PEP = P.v("pep_D_ext")
N_ALV = P.v("N_alv")
PITCH = 360.0 / N_ALV

# ---------------------------------------------------------------- utilidades
def prism(pts, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).polyline(list(pts)).close().extrude(z1 - z0)


def cyl(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)


def caja(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def shp_prisms(geom, z0, z1):
    """Poligono(s) de shapely (sin agujeros) -> solido de cadquery."""
    polys = [geom] if isinstance(geom, Polygon) else list(geom.geoms)
    sol = None
    for p in polys:
        if p.is_empty or p.area < 1e-6:
            continue
        s = prism(list(p.exterior.coords)[:-1], z0, z1)
        sol = s if sol is None else sol.union(s)
    return sol


def pie(R, a0, a1, z0, z1):
    am = 0.5 * (a0 + a1)
    p = lambda a: (R * math.cos(math.radians(a)), R * math.sin(math.radians(a)))
    return cq.Workplane("XY").workplane(offset=z0).moveTo(0, 0).lineTo(*p(a0)).threePointArc(p(am), p(a1)).close().extrude(z1 - z0)


def exportar(obj, nombre, a_cama=True):
    """Exporta STL y STEP. Con a_cama=True baja el solido hasta z = 0 (orientacion de impresion)."""
    s = obj.val() if hasattr(obj, "val") else obj
    if a_cama:
        zmin = s.BoundingBox().zmin
        s = s.translate(cq.Vector(0, 0, -zmin))
    cq.exporters.export(cq.Workplane(obj=s), os.path.join(OUT, nombre + ".stl"), tolerance=0.01, angularTolerance=0.05)
    cq.exporters.export(cq.Workplane(obj=s), os.path.join(OUT, nombre + ".step"))
    return s


# ---------------------------------------------------------------- P1: cupon de canales (rueda sectorial + carcasa + tapa)
E_W = 6.5            # espesor axial del disco de la rueda (alveolo axial = E_W - fondo)
FONDO = P.v("fondo_ciego")    # 1,2 mm
GAP_AX = 0.3         # juego axial a cada lado
GAP_RAD = 0.25       # juego radial rueda-aro (0,5 mm diametral)
PARED_ARO = 4.0
H_RING = E_W + 2 * GAP_AX      # 7,1
POST_D = 6.0
HUB_R = 15.0         # cubo de la rueda (disco completo); sobre el va el mango de agarre
BOSS_H = 10.0
TAPA_E = 3.0
BACK_E = 3.0


def geom_housing(R_C, w_ref, D=D_PEP):
    depth = D + 0.45
    R_W = R_C - w_ref / 2.0 + depth
    R_I = R_W + GAP_RAD
    R_O = R_I + PARED_ARO
    W_carga = w_ref + 2.0
    W_descarga = w_ref + 1.6
    return dict(R_C=R_C, w_ref=w_ref, R_W=R_W, R_I=R_I, R_O=R_O, W_carga=W_carga, W_descarga=W_descarga)


def perfiles_canales(g, hop_h=28.0, hop_half=12.0, chute_h=25.0, pared=2.0):
    """Poligonos shapely (2D) de la tolva plana y del conducto: interior (libre) y paredes."""
    R_O = g["R_O"]
    a = g["W_carga"] / 2.0
    b = g["W_descarga"] / 2.0
    # tolva: interior desde un poco dentro de la pared del aro hasta arriba
    pin_h = Polygon([(-a, R_O - 0.5), (a, R_O - 0.5), (hop_half, R_O + hop_h + 4), (-hop_half, R_O + hop_h + 4)])
    pout_h = pin_h.buffer(pared, join_style=2)
    corte_h = sbox(-80, R_O - 0.5, 80, R_O + hop_h)                  # recorta: sin pared superior, sin pared inferior
    walls_h = pout_h.difference(pin_h).intersection(corte_h)
    foot_h = pout_h.intersection(corte_h)                            # huella para las placas
    tb = max(b, P.v("barrera_tubo_ID") / 2.0)
    pin_c = Polygon([(-b, -(R_O - 0.5)), (b, -(R_O - 0.5)), (b, -(R_O + chute_h + 4)), (-b, -(R_O + chute_h + 4))])
    pout_c = pin_c.buffer(pared, join_style=2)
    corte_c = sbox(-80, -(R_O + chute_h), 80, -(R_O - 0.5))
    walls_c = pout_c.difference(pin_c).intersection(corte_c)
    foot_c = pout_c.intersection(corte_c)
    return dict(walls_h=walls_h, foot_h=foot_h, walls_c=walls_c, foot_c=foot_c)


LUG_ANG = (45.0, 135.0, 225.0, 315.0)


def lug_pos(g):
    r = g["R_O"] + 2.5
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in LUG_ANG]


def carcasa_cupon(g):
    """Placa trasera + poste del eje + aro con ventanas + tolva plana + conducto + orejas de tornillo (pieza unica)."""
    R_I, R_O = g["R_I"], g["R_O"]
    pf = perfiles_canales(g)
    # placa trasera (z de -3 a 0): disco + huellas de tolva/conducto + orejas
    back = cyl(R_O + 4.0, -BACK_E, 0.0)
    back = back.union(shp_prisms(pf["foot_h"], -BACK_E, 0.0)).union(shp_prisms(pf["foot_c"], -BACK_E, 0.0))
    for (x, y) in lug_pos(g):
        back = back.union(cyl(4.5, -BACK_E, 0.0, x, y))
    # aro (z de 0 a H_RING)
    aro = cyl(R_O, 0.0, H_RING).cut(cyl(R_I, -1.0, H_RING + 1.0))
    aro = aro.union(shp_prisms(pf["walls_h"], 0.0, H_RING)).union(shp_prisms(pf["walls_c"], 0.0, H_RING))
    for (x, y) in lug_pos(g):
        aro = aro.union(cyl(4.5, 0.0, H_RING, x, y))
    # ventanas (se cortan en el aro; el interior de la tolva/conducto ya esta libre)
    aro = aro.cut(caja(-g["W_carga"] / 2, g["W_carga"] / 2, R_I - 0.5, R_O + 0.6, -0.1, H_RING + 0.1))
    aro = aro.cut(caja(-g["W_descarga"] / 2, g["W_descarga"] / 2, -(R_O + 0.6), -(R_I - 0.5), -0.1, H_RING + 0.1))
    cuerpo = back.union(aro)
    # poste del eje (integral): altura hasta dentro del mango
    poste_h = GAP_AX + E_W + BOSS_H - 2.0
    cuerpo = cuerpo.union(cyl(POST_D / 2.0, 0.0, poste_h))
    # agujeros roscados directos M3 (2,85) en las orejas, desde la cara superior del aro hasta dentro de la placa
    # v11: tornillo PASANTE (Ø3,4) de punta a punta del ojal; tuerca M3 hexagonal en la cara trasera (z = -BACK_E), hundida 0,2.
    # La cabeza (con arandela) apoya en la cara plana de la tapa; la cubierta trasera tapa la tuerca.
    af = 5.5 + 0.3; Rh = af / math.sqrt(3.0)
    for (x, y) in lug_pos(g):
        cuerpo = cuerpo.cut(cyl(D_M3_PASA / 2.0, -BACK_E - 0.1, H_RING + 0.1, x, y))
        pts = [(x + Rh * math.cos(math.radians(60 * k)), y + Rh * math.sin(math.radians(60 * k))) for k in range(6)]
        cuerpo = cuerpo.cut(cq.Workplane("XY").workplane(offset=-BACK_E - 0.1).polyline(pts).close().extrude(2.4 + 0.2 + 0.1))
    return cuerpo


def tapa_cupon(g):
    R_O = g["R_O"]
    pf = perfiles_canales(g)
    t = cyl(R_O + 4.0, H_RING, H_RING + TAPA_E)
    t = t.union(shp_prisms(pf["foot_h"], H_RING, H_RING + TAPA_E)).union(shp_prisms(pf["foot_c"], H_RING, H_RING + TAPA_E))
    for (x, y) in lug_pos(g):
        t = t.union(cyl(4.5, H_RING, H_RING + TAPA_E, x, y))
    # abertura central por donde pasa el mango (D = 2*(HUB_R+2)); la tapa cubre desde R = HUB_R + 2 hacia afuera (cubre los alveolos)
    t = t.cut(cyl(HUB_R + 2.0, H_RING - 0.1, H_RING + TAPA_E + 0.1))
    for (x, y) in lug_pos(g):
        t = t.cut(cyl(D_M3_PASA / 2.0, H_RING - 0.1, H_RING + TAPA_E + 0.1, x, y))
    return t


def sector_rueda(g, w, n_alv=12, phi_c=180.0):
    """Sector de rueda con n_alv alveolos del ancho w (mismo canto R_W que la carcasa), cubo completo y mango de agarre."""
    R_W, R_C = g["R_W"], g["R_C"]
    z0 = GAP_AX
    zt = z0 + E_W
    half = n_alv * PITCH / 2.0 + PITCH / 2.0
    cuerpo = pie(R_W, phi_c - half, phi_c + half, z0, zt).union(cyl(HUB_R, z0, zt))
    for k in range(n_alv):
        phi = phi_c + (k - (n_alv - 1) / 2.0) * PITCH
        L = (R_W + 3.0 - R_C) + w
        rc = 0.5 * (R_C + R_W + 3.0)
        x, y = rc * math.cos(math.radians(phi)), rc * math.sin(math.radians(phi))
        slot = cq.Workplane("XY").workplane(offset=z0 + FONDO).center(x, y).slot2D(L, w, phi).extrude(E_W - FONDO + 1.0)
        cuerpo = cuerpo.cut(slot)
    cuerpo = cuerpo.union(cyl(HUB_R, zt, zt + BOSS_H))                    # mango de agarre
    cuerpo = cuerpo.cut(cyl(POST_D / 2.0 + HOL_MOVIL / 2.0, z0 - 0.1, zt + BOSS_H - 2.0))   # agujero del eje sobre el poste (+0,25 diametral)
    return cuerpo


def construir_cupones():
    res = {}
    # carcasa A: R_C = 38,8 (canal de referencia 4,9); sectores 4,5 / 4,7 / 4,9 / 5,1
    gA = geom_housing(38.8, 4.9)
    res["cupon_A_carcasa"] = (carcasa_cupon(gA), gA)
    res["cupon_A_tapa"] = (tapa_cupon(gA), gA)
    for w in (4.5, 4.7, 4.9, 5.1):
        res["cupon_A_sector_w%.1f" % w] = (sector_rueda(gA, w), gA)
    # carcasa B: R_C = 40,2 (canal de referencia 5,1); sectores 4,9 / 5,1 (para el caso de que el canal necesario sea 5,1)
    gB = geom_housing(40.2, 5.1)
    res["cupon_B_carcasa"] = (carcasa_cupon(gB), gB)
    res["cupon_B_tapa"] = (tapa_cupon(gB), gB)
    for w in (4.9, 5.1):
        res["cupon_B_sector_w%.1f" % w] = (sector_rueda(gB, w), gB)
    return res



# ---------------------------------------------------------------- P2: acople del 28BYJ-48 (agujeros en D con distintas holguras + prisionero M3)
HOL_ACOPLE = (0.05, 0.075, 0.125, 0.175)       # holguras diametrales a probar (suman al diametro 5 y a los planos 3)


def hueco_D(h, z0, z1, x=0.0, y=0.0):
    """Hueco del eje D del 28BYJ: circulo de (5 + h) cortado por dos planos separados (3 + h)."""
    c = cyl((P.v("byj_eje_D") + h) / 2.0, z0, z1, x, y)
    slab = caja(x - (P.v("byj_eje_planos") + h) / 2.0, x + (P.v("byj_eje_planos") + h) / 2.0, y - 10, y + 10, z0 - 0.1, z1 + 0.1)
    return c.intersect(slab)


def probeta_acople():
    celda, nz, prof = 16.0, 12.0, 8.0
    n = len(HOL_ACOPLE)
    Y0 = -celda * n / 2.0
    bloque = caja(-celda / 2.0, celda / 2.0, Y0, Y0 + celda * n, 0.0, nz)
    for i, h in enumerate(HOL_ACOPLE):
        yc = Y0 + celda * (i + 0.5)
        bloque = bloque.cut(hueco_D(h, nz - prof, nz + 0.1, 0.0, yc))
        # prisionero M3 (rosca directa 2,85) hacia el plano +X, a 5 mm de la boca
        zc = nz - 5.0
        sc = cq.Workplane("YZ").workplane(offset=0.0).center(yc, zc).circle(D_M3_ROSCA / 2.0).extrude(celda / 2.0 + 0.1)
        bloque = bloque.cut(sc)
        # marca de identificacion: (i+1) ranuras verticales en la cara -X
        for k in range(i + 1):
            bloque = bloque.cut(caja(-celda / 2.0 - 0.1, -celda / 2.0 + 0.8, yc - 2.4 * i / 2.0 + 2.4 * k - 0.6, yc - 2.4 * i / 2.0 + 2.4 * k + 0.6, 0.0, nz + 0.1))
    return bloque


# ---------------------------------------------------------------- P3: alojamiento del SG90 UNICO (compuerta de salida del mezclador) (4 holguras)
HOL_SG = (0.10, 0.175, 0.25, 0.35)
SG_PROF = 14.0


def probeta_sg90():
    cw, cl = P.v("sg_cuerpo_w"), P.v("sg_cuerpo_l")
    paso = cw + max(HOL_SG) + 5.0
    ancho = paso * len(HOL_SG)
    largo = P.v("sg_orejas_l") + 4.0
    alto = SG_PROF + 2.0
    bloque = caja(-ancho / 2.0, ancho / 2.0, -largo / 2.0, largo / 2.0, 0.0, alto)
    for i, h in enumerate(HOL_SG):
        xc = -ancho / 2.0 + paso * (i + 0.5)
        bloque = bloque.cut(caja(xc - (cw + h) / 2.0, xc + (cw + h) / 2.0, -(cl + h) / 2.0, (cl + h) / 2.0, alto - SG_PROF, alto + 0.1))
        for k in range(i + 1):                                              # ranuras de identificacion en la cara frontal
            bloque = bloque.cut(caja(xc - 2.4 * i / 2.0 + 2.4 * k - 0.6, xc - 2.4 * i / 2.0 + 2.4 * k + 0.6, -largo / 2.0 - 0.1, -largo / 2.0 + 0.8, 0.0, alto + 0.1))
    return bloque


# ---------------------------------------------------------------- P4: banco de ensayo del Hall KY-003 con imanes de varios diametros
IMAN_D = (4.0, 5.0, 6.0, 8.0, 10.0)
IMAN_PROF = 3.4
DISCO_R = 28.0
DISCO_E = 6.0
R_MAG = 20.0
POST_X = -20.0                # el poste del disco esta en x = -20; el disco se exporta centrado en su agujero (origen)


def banco_base():
    b = caja(-50, 50, -32, 32, 0.0, 5.0)
    b = b.union(cyl(POST_D / 2.0, 5.0, 5.0 + 6.0 + 8.0, POST_X, 0.0))             # poste del disco (el disco apoya en z = 5)
    for yy in (-9.0, 9.0):                                                        # ranuras radiales de 3,2 x 18 para el pie de la columna
        b = b.cut(cq.Workplane("XY").workplane(offset=-0.1).center(23.0, yy).slot2D(18.0 + 3.2, 3.2, 0).extrude(5.2))
    return b


def banco_disco():
    d = cyl(DISCO_R, 5.0, 5.0 + DISCO_E)
    d = d.cut(cyl(POST_D / 2.0 + HOL_MOVIL / 2.0, 4.9, 5.0 + DISCO_E + 0.1))
    for i, dm in enumerate(IMAN_D):
        a = math.radians(72.0 * i)
        x, y = R_MAG * math.cos(a), R_MAG * math.sin(a)
        d = d.cut(cyl((dm + HOL_PRESS) / 2.0, 5.0 + DISCO_E - IMAN_PROF, 5.0 + DISCO_E + 0.1, x, y))
        # prisionero M3 radial desde el borde hasta el alveolo del iman
        L = DISCO_R - (R_MAG + dm / 2.0) + 0.5
        # cilindro horizontal a lo largo del radio (eje X local), luego se gira al angulo del iman
        cil = cq.Workplane("YZ").workplane(offset=R_MAG + dm / 2.0 - 0.3).center(0.0, 5.0 + DISCO_E - IMAN_PROF / 2.0).circle(D_M3_ROSCA / 2.0).extrude(L + 0.3)
        cil = cil.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 72.0 * i)
        d = d.cut(cil)
    return d


Z_DISCO_TOP = 5.0 + DISCO_E          # cara superior del disco (11 mm sobre la mesa); los imanes quedan al ras
G_NOM = 6.0                          # distancia nominal chip-iman (mm); ajustable +-5 mm con las ranuras verticales
Z_BRAZO0 = Z_DISCO_TOP + G_NOM + P.v("ky003_chip_h")   # cara inferior del brazo = cara inferior de la placa (22 mm)
Z_TORN = Z_BRAZO0 + 15.0             # altura de los tornillos de la columna (centro de las ranuras)


def banco_columna():
    foot = caja(14.0, 36.0, -14.0, 14.0, 5.0, 9.0)
    for yy in (-9.0, 9.0):
        foot = foot.cut(cyl(D_M3_ROSCA / 2.0, 4.9, 9.1, 23.0, yy))               # roscados directos; el tornillo entra desde abajo por la ranura
    col = caja(26.0, 36.0, -8.0, 8.0, 9.0, 70.0)
    for yy in (-6.0, 6.0):                                                        # agujeros roscados donde se atornilla la placa vertical del carro
        col = col.cut(cq.Workplane("YZ").workplane(offset=25.9).center(yy, Z_TORN).circle(D_M3_ROSCA / 2.0).extrude(10.5))
    return foot.union(col)


def banco_carro():
    """Placa vertical (x de 22 a 26) con dos ranuras verticales (ajuste +-5 mm) + brazo horizontal hacia -X con el alojamiento del
    KY-003 en la cara inferior. La placa del KY-003 se monta con el chip hacia abajo."""
    vert = caja(22.0, 26.0, -12.0, 12.0, Z_BRAZO0, Z_BRAZO0 + 30.0)
    for yy in (-6.0, 6.0):
        vert = vert.cut(cq.Workplane("YZ").workplane(offset=21.9).center(yy, Z_TORN).slot2D(10.0 + 3.2, 3.2, 90).extrude(4.2))
    arm = caja(-13.0, 26.0, -14.0, 14.0, Z_BRAZO0, Z_BRAZO0 + 4.0)
    kw, kl, kt = P.v("ky003_w"), P.v("ky003_l"), P.v("ky003_t")
    xc = POST_X + R_MAG
    arm = arm.cut(caja(xc - (kw + HOL_SERVO) / 2.0, xc + (kw + HOL_SERVO) / 2.0, -(kl + HOL_SERVO) / 2.0, (kl + HOL_SERVO) / 2.0, Z_BRAZO0 - 0.1, Z_BRAZO0 + kt + 0.4))
    arm = arm.cut(caja(xc - 6.0, xc + 6.0, -4.5, 4.5, Z_BRAZO0, Z_BRAZO0 + 4.1))       # ventana para pines y conector
    return vert.union(arm)


# ---------------------------------------------------------------- P5: sensor de paso de barrera (dos haces cruzados) con tubo de caida
def probeta_barrera(tubo_id):
    led_d = P.v("ir_led_D") + 0.2
    h = 28.0
    cuerpo = cyl(9.0, 0.0, h).cut(cyl(tubo_id / 2.0, -0.1, h + 0.1))
    for zz, ang in ((9.0, 0.0), (19.0, 90.0)):
        for sgn in (-1, 1):
            c = cq.Workplane("YZ").workplane(offset=0.0).center(0.0, zz).circle(led_d / 2.0).extrude(sgn * 10.0)
            c = c.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), ang)
            cuerpo = cuerpo.cut(c)
    return cuerpo


# ---------------------------------------------------------------- P6: flujo de la tolva (cilindro -> cono -> cuello rectangular de una pepita)
def probeta_flujo(alfa_deg):
    pared = 2.5
    Rin, Rout = 15.0, 15.0 + pared
    ax, ay = 6.1, 6.6                                   # cuello libre = ventana de carga x espesor axial
    hc = (Rin - ax / 2.0) / math.tan(math.radians(alfa_deg))
    h_cil, h_cuello = 40.0, 12.0
    ext = cyl(Rout, 0.0, h_cil)
    cono_e = cq.Workplane("XY").workplane(offset=h_cil).circle(Rout).workplane(offset=hc).rect(ax + 2 * pared, ay + 2 * pared).loft(combine=True)
    cuello_e = caja(-(ax + 2 * pared) / 2.0, (ax + 2 * pared) / 2.0, -(ay + 2 * pared) / 2.0, (ay + 2 * pared) / 2.0, h_cil + hc - 0.01, h_cil + hc + h_cuello)
    ext = ext.union(cono_e).union(cuello_e)
    cono_i = cq.Workplane("XY").workplane(offset=h_cil).circle(Rin).workplane(offset=hc).rect(ax, ay).loft(combine=True)
    cuello_i = caja(-ax / 2.0, ax / 2.0, -ay / 2.0, ay / 2.0, h_cil + hc - 0.02, h_cil + hc + h_cuello + 0.1)
    vac = cyl(Rin, -0.1, h_cil + 0.01).union(cono_i).union(cuello_i)
    return ext.cut(vac), hc



# ---------------------------------------------------------------- P7: canaleta rueda -> mezclador (cuna en U + tapa), se imprime plana y se inclina a mano
# Se ensaya el angulo minimo sin atascos y el barrido de un sensor de paso en la canaleta. La seccion interior es un parametro.
CAN_L = 120.0                 # largo de la cuna
CAN_PARED = 1.6               # espesor de pared y de piso
CAN_X_SENSOR = 100.0          # posicion del haz medida desde la entrada
CAN_VENT_X0, CAN_VENT_X1 = 4.0, 14.0     # ventana de entrada en la tapa (se deja caer la pepita por ahi)


def canaleta_cuna():
    s_in = P.v("canaleta_seccion")
    W = s_in + 2 * CAN_PARED
    H = s_in + CAN_PARED
    cuerpo = caja(0.0, CAN_L, -W / 2.0, W / 2.0, 0.0, H)
    cuerpo = cuerpo.cut(caja(-0.1, CAN_L + 0.1, -s_in / 2.0, s_in / 2.0, CAN_PARED, H + 0.1))
    led_d = P.v("ir_led_D") + 0.2
    zc = CAN_PARED + D_PEP / 2.0                    # el haz cruza a la altura del centro de una pepita apoyada en el piso
    agujero = cq.Workplane("XZ").workplane(offset=-W / 2.0 - 0.1).center(CAN_X_SENSOR, zc).circle(led_d / 2.0).extrude(W + 0.2)
    return cuerpo.cut(agujero)


def canaleta_tapa():
    s_in = P.v("canaleta_seccion")
    W = s_in + 2 * CAN_PARED
    t = CAN_PARED
    tapa = caja(0.0, CAN_L, -W / 2.0, W / 2.0, 0.0, t)
    tapa = tapa.cut(caja(CAN_VENT_X0, CAN_VENT_X1, -s_in / 2.0 + 0.25, s_in / 2.0 - 0.25, -0.1, t + 0.1))   # ventana de entrada
    # sin agujeros: las paredes laterales (1,85 mm) no admiten un M3; la tapa se sujeta con banda elastica o cinta
    return tapa


# ---------------------------------------------------------------- P8: union con el mezclador: tres puertos independientes (uno por canaleta) y un solo haz comun
# Placa cuadrada que se asienta sobre un vaso que imita el recipiente del mezclador. Tres tubos verticales NO se tocan entre si.
# Dos haces comunes cruzan los tres tubos a lo largo de X (el emisor queda de un lado y el receptor del otro).
UN_PLACA, UN_E = 76.0, 3.0
UN_SEP, UN_TUBO_OD, UN_TUBO_ID, UN_TUBO_H = 22.0, 10.0, 6.5, 22.0
UN_HACES_Z = (8.0, 16.0)       # alturas de los haces sobre la cara de la placa (en la orientacion de impresion; en uso la placa va arriba)


def union_placa():
    placa = caja(-UN_PLACA / 2.0, UN_PLACA / 2.0, -UN_PLACA / 2.0, UN_PLACA / 2.0, 0.0, UN_E)
    for i in (-1, 0, 1):
        placa = placa.union(cyl(UN_TUBO_OD / 2.0, UN_E - 0.01, UN_E + UN_TUBO_H, i * UN_SEP, 0.0))
    for i in (-1, 0, 1):
        placa = placa.cut(cyl(UN_TUBO_ID / 2.0, -0.1, UN_E + UN_TUBO_H + 0.1, i * UN_SEP, 0.0))
    led_d = P.v("ir_led_D") + 0.2
    L = 2 * UN_SEP + UN_TUBO_OD + 12.0
    for zz in UN_HACES_Z:
        haz = cq.Workplane("YZ").workplane(offset=-L / 2.0).center(0.0, UN_E + zz).circle(led_d / 2.0).extrude(L)
        placa = placa.cut(haz)
    return placa


def union_vaso():
    ext, pared, fondo, h = 70.0, 2.0, 2.0, 30.0
    v = cyl(ext / 2.0, 0.0, h).cut(cyl(ext / 2.0 - pared, fondo, h + 0.1))
    return v


def construir_todo():
    res = {}
    res.update({k: v[0] for k, v in construir_cupones().items()})
    res["acople_28byj"] = probeta_acople()
    res["alojamiento_sg90_salida"] = probeta_sg90()
    res["canaleta_cuna"] = canaleta_cuna()
    res["canaleta_tapa"] = canaleta_tapa()
    res["union_mezclador_placa"] = union_placa()
    res["union_mezclador_vaso"] = union_vaso()
    res["banco_hall_base"] = banco_base()
    res["banco_hall_disco"] = banco_disco()
    res["banco_hall_columna"] = banco_columna()
    res["banco_hall_carro"] = banco_carro()
    for tid in (6.0, 7.0):
        res["barrera_tubo%.0f" % tid] = probeta_barrera(tid)
    for al in (20, 35, 50):
        s, hc = probeta_flujo(al)
        res["flujo_tolva_%dgrados" % al] = s
    return res


if __name__ == "__main__":
    import time
    t0 = time.time()
    r = construir_todo()
    for nom, s in r.items():
        sol = exportar(s, nom)
        bb = sol.BoundingBox()
        print("%-26s V=%9.1f mm3  %6.1f g  x[%.1f,%.1f] y[%.1f,%.1f] z[%.1f,%.1f] solidos=%d valido=%s" % (
            nom, sol.Volume(), sol.Volume() * 1.24e-3, bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, len(sol.Solids()), sol.isValid()))
    print("t = %.1f s" % (time.time() - t0))
