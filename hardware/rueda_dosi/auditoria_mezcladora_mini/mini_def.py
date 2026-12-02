# -*- coding: utf-8 -*-
# Mezcladora de pepitas MINI (version de ruedas, ~300 mm de alto) - DEFINICION DE PIEZAS.
# Esta es la unica fuente de verdad: cada pieza es una lista de operaciones (extrusiones y revoluciones de bocetos
# planos). De aqui salen (1) el gemelo en CadQuery con el que se verifican interferencias y volumenes, y
# (2) los scripts de SolidWorks pieza por pieza (gen_sw.py). Unidades mm.
#
# Operacion de extrusion:  dict(m='add'|'cut', k='e', ax='x'|'y'|'z', r=[regiones], a0=, a1=)
#   eje 'y': el boceto esta en el plano XZ con (u,v)=(x,z);  eje 'z': plano XY (u,v)=(x,y);  eje 'x': plano YZ (u,v)=(y,z)
#   region = lista de lazos (el primero es el exterior, los demas son huecos); lazo = ('c',u,v,r) | ('p',[(u,v),..]) | ('r',u0,u1,v0,v1)
#   las regiones de una misma operacion NO se traslapan (en SolidWorks son contornos de un mismo boceto).
# Operacion de revolucion: dict(m=, k='rev', pts=[(r,z),..])  (gira 360 grados alrededor del eje Z, perfil en el plano XZ)
import math
from types import SimpleNamespace

# ------------------------------------------------------------------ ayudantes de dibujo
def C(u, v, r):
    return ("c", u, v, r)


def RE(u0, u1, v0, v1):
    return ("r", u0, u1, v0, v1)


def PO(pts):
    return ("p", [(round(a, 5), round(b, 5)) for a, b in pts])


def add(ax, regs, a0, a1):
    return dict(m="add", k="e", ax=ax, r=regs, a0=a0, a1=a1)


def cut(ax, regs, a0, a1):
    return dict(m="cut", k="e", ax=ax, r=regs, a0=a0, a1=a1)


def rev(m, pts):
    return dict(m=m, k="rev", pts=[(round(a, 5), round(b, 5)) for a, b in pts])


def un(*loops):
    """Una region con un solo lazo exterior (y huecos opcionales)."""
    return list(loops)


def circ_pts(cx, cz, r, n=32, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * k / n), cz + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def engrane_pts(m, z, cx, cz, fase):
    """Perfil trapezoidal aproximado al evolvente (el mismo del modelo de Fusion): z dientes de modulo m."""
    r, ra, rf = m * z / 2, m * z / 2 + m, m * z / 2 - 1.25 * m
    paso = 2 * math.pi / z
    pts = []
    for k in range(z):
        a = fase + k * paso
        for ang, rr in ((a - paso * 0.30, rf), (a - paso * 0.16, ra), (a + paso * 0.16, ra), (a + paso * 0.30, rf)):
            pts.append((cx + rr * math.cos(ang), cz + rr * math.sin(ang)))
    return pts


def rot_rect(cx, cz, ang, largo, ancho, desde=0.0):
    """Rectangulo que sale del punto (cx,cz) en la direccion ang (rad): de 'desde' a 'largo', de ancho 'ancho'."""
    c, s = math.cos(ang), math.sin(ang)
    hw = ancho / 2
    return [(cx + desde * c - hw * s, cz + desde * s + hw * c), (cx + largo * c - hw * s, cz + largo * s + hw * c),
            (cx + largo * c + hw * s, cz + largo * s - hw * c), (cx + desde * c + hw * s, cz + desde * s - hw * c)]


# ------------------------------------------------------------------ parametros
def params(N_ALV=40, H_CUP=60.0, slope_deg=22.0, R_MOD=62.0, V_H=20.0, TUBO_L=24.0):
    p = SimpleNamespace()
    p.N_ALV, p.H_CUP, p.slope_deg, p.R_MOD, p.V_H = N_ALV, H_CUP, slope_deg, R_MOD, V_H
    # pepita y rueda
    p.D_PEP, p.A_ALV = 4.05, 4.5
    p.PASO_ALV = 360.0 / N_ALV
    p.R_C = math.ceil(N_ALV * (p.A_ALV + 1.15) / (2 * math.pi) * 4) / 4          # pared minima 1.15 mm entre alveolos
    p.R_W = p.R_C + p.D_PEP / 2 + 0.225                                           # la pepita queda 0.225 bajo el canto
    p.E_W = 6.0
    # engranes (modulo 0.8): rueda Z_G, pinon Z_P; distancia = R_W + R_ASPA + 0.3
    p.M_G, p.Z_G = 0.8, 80
    p.R_ASPA_OBJ = 4.2
    p.Z_P = int(round(2 * (p.R_W + p.R_ASPA_OBJ + 0.3) / p.M_G - p.Z_G))
    p.DIST_P = p.M_G * (p.Z_G + p.Z_P) / 2
    p.R_ASPA = p.DIST_P - p.R_W - 0.3
    p.TH_P = 70.0
    p.PX, p.PZ = p.DIST_P * math.cos(math.radians(p.TH_P)), p.DIST_P * math.sin(math.radians(p.TH_P))
    p.Y_G0, p.Y_G1 = -7.5, -3.0
    # motor NEMA 17 y carcasa
    p.NEMA, p.NEMA_L, p.NEMA_BOSS, p.NEMA_TOR = 42.3, 40.0, 22.0, 31.0
    p.Y_PLACA0, p.Y_PLACA1 = -16.0, -12.0
    p.R_ARO_I, p.R_ARO_E = p.R_W + 0.5, p.R_W + 4.5
    p.Y_TAPA0, p.Y_TAPA1 = 3.5, 7.5
    p.R_LOBULO = max(p.M_G * p.Z_P / 2 + p.M_G + 1.6, 13.0)
    p.VENT_X, p.VENT_Y, p.D_SAL = 4.5, 3.5, 6.8
    # compuerta (plano) del color
    p.Z_COMP0, p.Z_COMP1 = p.R_W + 0.75, p.R_W + 2.25
    p.COMP_X0, p.COMP_X1 = -7.0, 4.8
    p.CARRERA_C = 9.0
    p.Y_COMP_ATA = -3.3
    p.R_HORN_C = 10.0
    p.PHI_C = math.degrees(math.asin(p.CARRERA_C / 2 / p.R_HORN_C))
    # tolva y tubo
    p.TUBO_OD, p.TUBO_ID, p.TUBO_L = 16.0, 12.0, TUBO_L
    p.TORN_TOLVA_X, p.TORN_TOLVA_Y = -11.5, (-9.0, 0.0)
    p.Z_BLQ0 = p.R_W - 6.0
    p.Z_BLQ1 = p.R_W + 24.0
    p.Z_SEAT = p.Z_BLQ1 - 8.0                      # base del tubo
    # servo de la compuerta (colgado de la mensula) y brazo J
    p.X_SRV, p.Y_SRV = -9.5, 30.0
    p.Z_E = p.Z_BLQ1 + 4.0                         # cara de las orejas = cara de abajo de la mensula
    p.Z_MEN = 3.0
    p.Z_OR0, p.Z_OR1 = p.Z_E - 23.0, p.Z_E - 19.5   # orejeta de la compuerta
    p.Z_J0 = p.Z_E - 18.5                          # cara de abajo de J_brazo
    # pie del modulo y sensor
    p.FOOT_X0, p.FOOT_X1 = 24.0, 44.0
    p.Z_PIE = -(p.R_ARO_E + 15.5)
    p.SEN_H = 14.0
    # bloque inferior
    p.V_ID, p.V_OD, p.V_FONDO = 38.0, 42.0, 3.0
    p.D_HUB, p.R_ASPA_M = 8.0, 17.5
    p.D_GATE, p.CARRERA_G, p.R_GATE, p.ANG_GATE = 6.0, 7.0, 15.5, 270.0
    p.R_HORN4 = 10.0
    p.X_S4, p.Y_S4 = 49.0, 13.0                     # eje del servo de la barra en el marco de la barra/cubierta inferior
    p.PHI_G = math.degrees(math.asin(p.CARRERA_G / 2 / p.R_HORN4))
    p.E_BG, p.E_DECK4 = 5.0, 5.0
    p.M_L, p.M_W, p.M_H, p.M_EJE_X = 65.0, 18.5, 22.5, 11.0
    p.M_D_EJE, p.M_PLANOS, p.M_L_EJE = 5.4, 3.7, 8.5
    p.BASE, p.E_BASE = 150.0, 5.0
    p.ESP_L, p.ESP_W, p.ESP_H, p.ESP_C = 50.2, 25.5, 9.74, (-45.0, -35.0)
    p.CUP_OD, p.CUP_ID = 70.0, 66.0
    p.DUCTO_OD = 9.8
    # cotas verticales del mundo (z = 0 es la mesa)
    p.Z_BB = H_CUP + 8.0                           # cara de abajo de la base
    p.Z_BT = p.Z_BB + p.E_BASE                     # cara de arriba de la base
    p.Z_MT = p.Z_BT + p.M_H                        # tapa del motor del mezclador
    p.Z_VB = p.Z_MT + 8.5                          # fondo del vaso
    p.Z_VT = p.Z_VB + p.V_FONDO + V_H              # borde del vaso
    p.Z_GD = p.Z_VB - 0.5 - p.E_BG                 # cara de arriba de la cubierta inferior
    # embudo (cono de 'slope_deg' sobre la horizontal) y cubierta superior
    p.R_PICO_I, p.E_EMB = 6.0, 2.0
    p.Z_EMB0 = p.Z_VT + 4.0
    p.T = math.tan(math.radians(slope_deg))
    z_sup = p.Z_EMB0 + (R_MOD - p.R_PICO_I) * p.T                                  # superficie del cono bajo la boca del sensor
    p.DECK_TOP = z_sup + 5.5 * p.T + 3.8                                           # el sensor (OD 11) libra el cono >= 0.8 mm
    p.DECK_E = 6.0
    p.R_END = p.R_PICO_I + (p.DECK_TOP + p.E_EMB - p.Z_EMB0) / p.T                # el cono llega 2 mm sobre la cubierta; la brida se apoya en ella
    p.R_HUECO = p.R_END - 1.5
    p.R_DECK = R_MOD + p.FOOT_X1 + 8.0
    p.POSTE = 66.0
    p.Z_EJE = p.DECK_TOP - p.Z_PIE                 # altura del eje de las ruedas sobre la mesa
    p.ANG_MOD = [90.0, 210.0, 330.0]
    return p


# ------------------------------------------------------------------ piezas del modulo (marco local: origen = centro de la rueda,
# X radial hacia afuera, Y = eje de la rueda (+Y hacia la tapa), Z arriba; theta se mide en XZ desde +X hacia +Z)
def pocket_pts(p, th):
    """Alveolo: fondo redondo (semicirculo) en R_C y canal radial abierto hacia el canto."""
    a = p.A_ALV / 2
    ur, vr = math.cos(th), math.sin(th)              # direccion radial
    un_, vn = -math.sin(th), math.cos(th)            # direccion tangencial
    pts = []
    for k in range(0, 9):
        g = math.pi * k / 8                          # 0 -> +tangente, pi/2 -> -radial (fondo), pi -> -tangente
        t_c, r_c = math.cos(g), -math.sin(g)         # componente tangencial y radial respecto al centro del semicirculo
        pts.append((p.R_C * ur + a * (t_c * un_ + r_c * ur), p.R_C * vr + a * (t_c * vn + r_c * vr)))
    rout = p.R_W + 2.0
    pts.append((rout * ur - a * un_, rout * vr - a * vn))
    pts.append((rout * ur + a * un_, rout * vr + a * vn))
    return pts


def D_pts(r, plano_x, n=32):
    """Circulo de radio r recortado por un plano en x = plano_x (agujero en D)."""
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        pts.append((min(r * math.cos(a), plano_x), r * math.sin(a)))
    out = [pts[0]]
    for q in pts[1:]:
        if abs(q[0] - out[-1][0]) > 1e-9 or abs(q[1] - out[-1][1]) > 1e-9:
            out.append(q)
    return out


def pieza_rueda(p):
    """R1_rueda: disco con N alveolos en el canto, engrane de la rueda atras y cubo con agujero en D para el eje del NEMA 17."""
    ops = [add("y", [un(C(0, 0, p.R_W))], -p.E_W / 2, p.E_W / 2)]
    ops.append(cut("y", [un(PO(pocket_pts(p, math.radians(90 + k * p.PASO_ALV)))) for k in range(p.N_ALV)], -p.E_W, p.E_W))
    paso = 360.0 / p.Z_G
    ops.append(add("y", [un(PO(engrane_pts(p.M_G, p.Z_G, 0, 0, math.radians(p.TH_P + paso / 2))))], p.Y_G0, p.Y_G1))
    ops.append(add("y", [un(C(0, 0, 8.0))], -11.5, p.Y_G0))
    ops.append(cut("y", [un(PO(D_pts(2.55, 2.05)))], -12.0, 4.0))
    ops.append(cut("z", [un(C(0, -9.5, 1.25))], 0.0, 9.0))
    return ops


def pieza_aspa(p):
    """R4_aspa (marco propio: origen en su eje, ejes paralelos al modulo): pinon + 4 palas; gira sobre un tornillo M3."""
    ops = [add("y", [un(PO(engrane_pts(p.M_G, p.Z_P, 0, 0, math.radians(p.TH_P + 180))))], p.Y_G0, p.Y_G1 - 0.5)]
    ops.append(add("y", [un(C(0, 0, 3.0))], p.Y_G1 - 0.5, -2.8))
    ops.append(add("y", [un(C(0, 0, 2.6))], -2.8, 2.8))
    palas = [un(PO(rot_rect(0, 0, math.radians(45 + 90 * i), p.R_ASPA, 1.6, desde=1.5))) for i in range(4)]    # nacen dentro del cubo
    ops.append(add("y", palas, -2.8, 2.8))
    ops.append(cut("y", [un(C(0, 0, 1.65))], -20.0, 10.0))
    return ops


def lobulo_c(p, extra=0.0):
    return C(p.PX, p.PZ, p.R_LOBULO + extra)


def pieza_carcasa(p):
    """R2_carcasa: placa trasera (monta el NEMA 17), aro con ventana de llenado arriba y salida abajo, lobulo del pinon,
    ranura de la compuerta, agujeros roscados de la tapa y de la tolva, y pie de apoyo en la cubierta."""
    ops = [add("y", [un(C(0, 0, p.R_ARO_E + 1.5))], p.Y_PLACA0, p.Y_PLACA1)]
    ops.append(add("y", [un(lobulo_c(p))], p.Y_PLACA0, p.Y_PLACA1))                 # (se traslapa con la placa: ver nota)
    ops.append(add("y", [un(C(0, 0, p.R_ARO_E))], p.Y_PLACA1, p.Y_TAPA0))
    ops.append(add("y", [un(lobulo_c(p))], p.Y_PLACA1, p.Y_TAPA0))
    ops.append(add("x", [un(RE(p.Y_PLACA0, p.Y_TAPA0, p.Z_PIE, -(p.R_ARO_E - 12.0)))], p.FOOT_X0, p.FOOT_X1))
    # cavidades
    ops.append(cut("y", [un(C(0, 0, p.R_ARO_I))], p.Y_PLACA1, p.Y_TAPA0 + 1))
    ops.append(cut("y", [un(C(p.PX, p.PZ, p.M_G * p.Z_P / 2 + p.M_G + 0.6))], p.Y_PLACA1, p.Y_G1 + 0.3))
    ops.append(cut("y", [un(C(p.PX, p.PZ, p.R_ASPA + 0.6))], p.Y_G1 - 0.5, p.Y_TAPA0 + 1))
    # placa: cavidad del cubo del motor, 4 tornillos del NEMA y tornillo-eje del aspa
    ops.append(cut("y", [un(C(0, 0, p.NEMA_BOSS / 2 + 0.25))], p.Y_PLACA0 - 1, p.Y_PLACA1 + 1))
    h = p.NEMA_TOR / 2
    ops.append(cut("y", [un(C(sx * h, sz * h, 1.6)) for sx in (-1, 1) for sz in (-1, 1)] + [un(C(p.PX, p.PZ, 1.6))], p.Y_PLACA0 - 1, p.Y_PLACA1 + 1))
    # ventana de llenado (arriba) y salida (abajo) con boquilla
    ops.append(add("z", [un(RE(-5.5, 5.5, -9.0, p.Y_TAPA0))], -(p.R_W + 8.0), -(p.R_ARO_E - 1.0)))
    ops.append(cut("x", [un(RE(-p.VENT_Y, p.VENT_Y, p.R_W - 6.0, p.R_W + 14.0))], -p.VENT_X, p.VENT_X))
    ops.append(cut("z", [un(C(0, 0, p.D_SAL / 2))], -(p.R_W + 9.0), -(p.R_W - 6.0)))
    ops.append(cut("x", [un(RE(p.Y_COMP_ATA - 0.3, p.Y_TAPA0 + 1, p.Z_COMP0 - 0.15, p.Z_COMP1 + 0.15))], p.COMP_X0 - 0.3, p.COMP_X1 + 0.3))
    # roscas M3 directas (2.5) para la tapa (6) y para la tolva (2); pasantes M3 en el pie (2)
    rm = (p.R_ARO_I + p.R_ARO_E) / 2
    ops.append(cut("y", [un(C(rm * math.cos(math.radians(a)), rm * math.sin(math.radians(a)), 1.25)) for a in (45, 135, 225, 315, 0, 180)],
                   p.Y_TAPA0 - 8.0, p.Y_TAPA0 + 1))
    ops.append(cut("z", [un(C(p.TORN_TOLVA_X, yy, 1.25)) for yy in p.TORN_TOLVA_Y], p.Z_BLQ0, p.R_W + 8.0))
    ops.append(cut("z", [un(C(x, -6.0, 1.6)) for x in (p.FOOT_X0 + 5.0, p.FOOT_X1 - 5.0)], p.Z_PIE - 1, -(p.R_ARO_E - 8.0)))
    return ops


def pieza_tapa(p):
    """R3_tapa: tapa frontal (PETG transparente o acrilico de 4 mm) con ranura para la compuerta."""
    ops = [add("y", [un(C(0, 0, p.R_ARO_E))], p.Y_TAPA0, p.Y_TAPA1), add("y", [un(lobulo_c(p))], p.Y_TAPA0, p.Y_TAPA1)]
    ops.append(cut("y", [un(C(0, 0, 5.0)), un(C(p.PX, p.PZ, 1.6))], p.Y_TAPA0 - 1, p.Y_TAPA1 + 1))
    rm = (p.R_ARO_I + p.R_ARO_E) / 2
    ops.append(cut("y", [un(C(rm * math.cos(math.radians(a)), rm * math.sin(math.radians(a)), 1.6)) for a in (45, 135, 225, 315, 0, 180)],
                   p.Y_TAPA0 - 1, p.Y_TAPA1 + 1))
    ops.append(cut("x", [un(RE(p.Y_TAPA0 - 1, p.Y_TAPA1 + 1, p.Z_COMP0 - 0.15, p.Z_COMP1 + 0.15))], p.COMP_X0 - 0.3, p.COMP_X1 + 0.3))
    return ops


def pieza_tolva(p):
    """R5_tolva: bloque de llenado sobre la ventana: alojamiento del tubo D16, cono D12 -> D7 (deja caer de a una),
    hueco del aspa, ranura de la compuerta, riser y mensula del servo al frente."""
    x_men0, x_men1 = -20.0, 12.0
    ops = [add("z", [un(RE(-16.0, 16.0, p.Y_PLACA1, p.Y_TAPA1))], p.Z_BLQ0, p.Z_BLQ1)]
    ops.append(cut("y", [un(C(0, 0, p.R_ARO_E))], p.Y_PLACA1 - 1, p.Y_TAPA1 + 1))          # asiento sobre el aro
    ops.append(cut("y", [un(C(p.PX, p.PZ, p.R_LOBULO + 0.4))], p.Y_PLACA1 - 1, p.Y_TAPA1 + 1))  # y sobre el lobulo
    ops.append(cut("z", [un(C(0, 0, p.TUBO_OD / 2 + 0.15))], p.Z_SEAT, p.Z_BLQ1 + 1))
    ops.append(cut("z", [un(C(0, 0, p.TUBO_ID / 2))], p.R_W + 14.0, p.Z_SEAT + 0.5))
    ops.append(rev("cut", [(0, p.R_W + 8.0), (3.5, p.R_W + 8.0), (p.TUBO_ID / 2, p.R_W + 14.0), (0, p.R_W + 14.0)]))
    ops.append(cut("z", [un(C(0, 0, 3.5))], p.R_W - 1.0, p.R_W + 8.5))
    ops.append(cut("z", [un(C(p.TORN_TOLVA_X, yy, 1.6)) for yy in p.TORN_TOLVA_Y], p.Z_BLQ0, p.Z_BLQ1 + 1))
    # mensula del servo (placa horizontal al frente) y riser que la une al bloque
    ops.append(add("z", [un(RE(x_men0, x_men1, p.Y_TAPA1, p.Y_SRV + 12.0))], p.Z_E, p.Z_E + p.Z_MEN))
    ops.append(add("z", [un(RE(-2.0, 12.0, p.Y_TAPA1, p.Y_TAPA1 + 4.0))], p.Z_BLQ1 - 6.0, p.Z_E))
    ops.append(cut("z", [un(C(0, 0, p.TUBO_OD / 2 + 0.3))], p.Z_SEAT, p.Z_E + p.Z_MEN + 1))
    yb0, yb1 = p.Y_SRV - 16.5, p.Y_SRV + 5.9                                                    # cuerpo del SG90 en Y
    ops.append(cut("z", [un(RE(p.X_SRV - 6.2, p.X_SRV + 6.2, yb0 - 0.2, yb1 + 0.2))], p.Z_E - 1, p.Z_E + p.Z_MEN + 1))
    ops.append(cut("z", [un(C(p.X_SRV, (yb0 + yb1) / 2 + s * 13.85, 0.9)) for s in (-1, 1)], p.Z_E - 1, p.Z_E + p.Z_MEN + 1))
    return ops


def pieza_compuerta(p):
    """R6_compuerta: placa de 1.5 mm que corre en Y por la ranura del aro (0 = cerrada, +9 = abierta), con chaflan en el
    borde de ataque, montante y orejeta con ranura para el pasador de J_brazo."""
    ops = [add("z", [un(RE(p.COMP_X0, p.COMP_X1, p.Y_COMP_ATA, p.Y_SRV + 2.0))], p.Z_COMP0, p.Z_COMP1)]
    ops.append(add("z", [un(RE(-6.0, 4.8, p.Y_SRV - 2.0, p.Y_SRV + 2.0))], p.Z_COMP1, p.Z_OR1))
    ops.append(add("z", [un(RE(-6.0, 4.8, p.Y_SRV - 10.0, p.Y_SRV + 2.0))], p.Z_OR0, p.Z_OR1))
    y_ran = p.Y_SRV - p.CARRERA_C / 2
    xs = [p.X_SRV + p.R_HORN_C * math.cos(math.radians(a)) for a in (-p.PHI_C - 3, 0, p.PHI_C + 3)]
    ops.append(cut("z", [un(RE(min(xs) - 1.9, max(xs) + 1.9, y_ran - 1.7, y_ran + 1.7))], p.Z_OR0 - 1.0, p.Z_OR1 + 1.0))
    ya = p.Y_COMP_ATA
    ops.append(cut("x", [un(PO([(ya - 0.01, p.Z_COMP1 + 0.01), (ya + 1.2, p.Z_COMP1 + 0.01), (ya - 0.01, p.Z_COMP1 - 1.2)]))], p.COMP_X0 - 1, p.COMP_X1 + 1))
    return ops


def pieza_tubo(p):
    """R7_tubo (marco propio: origen en la boca de abajo, eje Z): tubo D16/D12, entra 8 mm en la tolva."""
    return [add("z", [un(C(0, 0, p.TUBO_OD / 2), C(0, 0, p.TUBO_ID / 2))], 0.0, p.TUBO_L)]


def pieza_sensor(p):
    """G_sensor (origen en el centro de la boca de arriba, eje Z): tubo D5 de una pepita con LED IR y fototransistor
    enfrentados (D3.2); el vastago de arriba entra en la boquilla de la carcasa."""
    ops = [add("z", [un(C(0, 0, 5.5))], -p.SEN_H, 0.0), add("z", [un(C(0, 0, 3.2))], 0.0, 2.0)]
    ops.append(cut("z", [un(C(0, 0, 2.5))], -p.SEN_H - 1, 3.0))
    ops.append(cut("x", [un(C(0, -p.SEN_H * 0.55, 1.6))], -7.0, 7.0))
    return ops


def pieza_brazoJ(p, R=10.0, L_BR=12.0):
    """J_brazo (origen en el eje del servo, cara de abajo en z = 0, eje Z): cubre el brazo de serie del SG90 recortado a 11 mm
    (rebaje por arriba) y lleva el pasador D3 hacia abajo a R10 sobre +X."""
    ops = [add("z", [un(C(0, 0, 5.0))], 0.0, 4.0), add("z", [un(RE(0.0, L_BR, -4.5, 4.5))], 0.0, 4.0)]
    ops.append(add("z", [un(C(R, 0, 1.5))], -5.5, 0.5))
    ops.append(cut("z", [un(C(0, 0, 3.7))], 2.3, 4.5))
    ops.append(cut("z", [un(RE(0.0, 11.5, -3.2, 3.2))], 2.3, 4.5))
    ops.append(cut("z", [un(C(0, 0, 1.2))], -1.0, 5.0))
    return ops


# ------------------------------------------------------------------ piezas compradas (envolventes)
def comprado_nema(p):
    """NEMA 17 (marco del modulo): cuerpo 42.3 x 42.3 x 40, resalte D22 x 2 y eje D5 con plano hasta la rueda."""
    ops = [add("y", [un(RE(-p.NEMA / 2, p.NEMA / 2, -p.NEMA / 2, p.NEMA / 2))], p.Y_PLACA0 - p.NEMA_L, p.Y_PLACA0)]
    ops.append(add("y", [un(C(0, 0, p.NEMA_BOSS / 2))], p.Y_PLACA0, p.Y_PLACA0 + 2.0))
    ops.append(add("y", [un(PO(D_pts(2.5, 2.0)))], p.Y_PLACA0, p.Y_PLACA0 + 24.0))
    return ops


def comprado_sg90(p):
    """SG90 colgado (origen en el eje de salida, z = 0 en la cara de las orejas, eje hacia -Z, cuerpo hacia +Z)."""
    ops = [add("z", [un(RE(-6.0, 6.0, -5.9, 16.5))], -6.8, 16.0)]
    ops.append(add("z", [un(RE(-6.0, 6.0, -10.6, 21.2))], -2.5, 0.0))
    ops.append(add("z", [un(C(0, 0, 5.9))], -10.8, -6.8))
    ops.append(add("z", [un(C(0, 0, 2.4))], -14.5, -10.8))
    return ops


def comprado_tt(p):
    """Motor TT amarillo acostado, eje hacia arriba (marco: eje del motor en el origen, z = 0 en la base del motor)."""
    ops = [add("z", [un(RE(-p.M_EJE_X, p.M_L - p.M_EJE_X, -p.M_W / 2, p.M_W / 2))], 0.0, p.M_H)]
    ops.append(add("z", [un(PO(D_pts(p.M_D_EJE / 2, p.M_PLANOS / 2)))], p.M_H, p.M_H + p.M_L_EJE))
    return ops


# ------------------------------------------------------------------ bloque inferior (marco del mundo con origen en el eje de la maquina)
def pieza_vaso(p):
    """C_vaso (origen: centro, z = 0 en el fondo exterior): vaso de mezcla con hueco para el cubo del mezclador y orificio de la compuerta."""
    h = p.V_FONDO + p.V_H
    gx, gy = p.R_GATE * math.cos(math.radians(p.ANG_GATE)), p.R_GATE * math.sin(math.radians(p.ANG_GATE))
    ops = [add("z", [un(C(0, 0, p.V_OD / 2))], 0.0, h)]
    ops.append(cut("z", [un(C(0, 0, p.V_ID / 2))], p.V_FONDO, h + 1))
    ops.append(cut("z", [un(C(0, 0, 5.0)), un(C(gx, gy, p.D_GATE / 2))], -1.0, p.V_FONDO + 1))
    return ops


def pieza_mezclador(p):
    """D_mezclador (origen en el eje, z = 0 en la cara de abajo del cubo): cubo D8 con bolsillo en D para el eje del motor + 2 aspas."""
    zt = p.Z_VB + p.V_FONDO + 17.5 - (p.Z_MT + 0.5)                    # altura de la parte de arriba
    ops = [add("z", [un(C(0, 0, p.D_HUB / 2))], 0.0, zt)]
    ops.append(cut("z", [un(PO(D_pts((p.M_D_EJE + 0.2) / 2, (p.M_PLANOS + 0.2) / 2)))], -1.0, p.M_L_EJE + 1.0))
    za0 = p.Z_VB + p.V_FONDO + 1.5 - (p.Z_MT + 0.5)
    ops.append(add("z", [un(RE(-p.R_ASPA_M, p.R_ASPA_M, -1.5, 1.5))], za0, za0 + 16.0))
    ops.append(add("z", [un(RE(-1.5, 1.5, -p.R_ASPA_M, -1.5)), un(RE(-1.5, 1.5, 1.5, p.R_ASPA_M))], za0, za0 + 16.0))
    return ops


def pieza_barra(p):
    """I_barra_compuerta (marco: eje de la maquina, z = 0 en la cara de abajo de la barra, +X hacia el servo): barra con orificio D6;
    cerrada tapa el paso y abierta lo deja libre (carrera 7 hacia el centro) + montante y orejeta para el pasador."""
    xg0 = p.R_GATE - p.D_GATE / 2 - 0.1
    xh = p.R_GATE + p.CARRERA_G
    xpin = p.X_S4 + p.CARRERA_G / 2                                    # pasador en la posicion cerrada
    yp = p.Y_S4 + p.R_HORN4 * math.cos(math.radians(p.PHI_G))          # y del pasador (J gira en un plano horizontal)
    z_t0, z_t1 = 11.5, 15.0                                            # orejeta ranurada, por encima del brazo J (z 7 a 11)
    ops = [add("z", [un(RE(xg0, 60.0, -6.0, 6.0))], 0.0, p.E_BG)]
    ops.append(cut("z", [un(C(xh, 0, p.D_GATE / 2))], -1.0, p.E_BG + 1.0))
    ops.append(add("z", [un(RE(xpin - 6.0, xpin + 4.8, -2.0, 2.0))], p.E_BG, z_t1))          # montante
    ops.append(add("z", [un(RE(xpin - 6.0, xpin + 4.8, -2.0, yp + 5.0))], z_t0, z_t1))       # orejeta
    ops.append(cut("z", [un(RE(xpin - 1.7, xpin + 1.7, yp - 2.5, yp + 2.5))], z_t0 - 1.0, z_t1 + 1.0))  # ranura del pasador
    return ops


def pieza_deck4(p):
    """H_cubierta_inferior (marco 270 grados girado a +X: eje de la maquina en el origen, z = 0 en su cara de abajo):
    placa que sostiene el servo 4, guia la barra con dos rieles y aloja el ducto."""
    e = p.E_DECK4
    xg0 = p.R_GATE - p.D_GATE / 2 - 0.1
    ops = [add("z", [un(RE(11.3, 70.0, -10.0, 42.0))], 0.0, e)]
    ops.append(cut("z", [un(RE(p.X_S4 - 6.2, p.X_S4 + 6.2, p.Y_S4 - 5.9 - 0.2, p.Y_S4 + 16.5 + 0.2))], -1.0, e + 1.0))
    ops.append(cut("z", [un(C(p.X_S4, p.Y_S4 + 5.3 + s * 13.85, 0.9)) for s in (-1, 1)], -1.0, e + 1.0))
    ops.append(cut("z", [un(C(p.R_GATE, 0, p.DUCTO_OD / 2))], -1.0, e + 1.0))
    for s in (-1, 1):
        y_in = 6.25
        y0, y1 = (y_in, y_in + 3.25) if s > 0 else (-y_in - 3.25, -y_in)
        ops.append(add("z", [un(RE(19.0, 37.0, y0, y1))], e, e + p.E_BG + 0.5))
    return ops


def pieza_ducto(p):
    """H2_ducto (origen en el eje del orificio de salida, z = 0 abajo): tubo D9.8 que baja de la cubierta inferior y de la base hasta el vaso final."""
    L = p.Z_GD - p.E_DECK4 - (p.H_CUP - 18.0)
    return [add("z", [un(C(0, 0, p.DUCTO_OD / 2), C(0, 0, p.D_GATE / 2))], 0.0, L)]


def pieza_base(p):
    """B_base (origen: centro de la base, z = 0 en la cara de abajo): placa 150 x 150 con 3 apoyos del vaso, topes del motor TT,
    marco de la ESP32, 2 apoyos de la cubierta inferior, agujeros de los tirantes (patas + postes) y paso del ducto."""
    b = p.BASE / 2
    ops = [add("z", [un(RE(-b, b, -b, b))], 0.0, p.E_BASE)]
    h_ap = p.Z_VB - p.Z_BB
    rap = p.V_OD / 2 - 3.5
    ops.append(add("z", [un(C(rap * math.cos(math.radians(a)), rap * math.sin(math.radians(a)), 3.0)) for a in (45.0, 135.0, 200.0)], p.E_BASE, h_ap))
    # topes del motor TT (4 bloques de 2 mm junto a las caras largas)
    topes = []
    for sy in (-1, 1):
        for (x0, x1) in (((-11.0, -6.0) if sy < 0 else (-8.0, 4.0)), (38.0, 54.0)):
            y0, y1 = (p.M_W / 2, p.M_W / 2 + 2.0) if sy > 0 else (-p.M_W / 2 - 2.0, -p.M_W / 2)
            topes.append(un(RE(x0, x1, y0, y1)))
    ops.append(add("z", topes, p.E_BASE, p.E_BASE + p.M_H - 5.0))
    bx0, bx1 = p.ESP_C[0] - p.ESP_L / 2 - 0.3, p.ESP_C[0] + p.ESP_L / 2 + 0.3
    by0, by1 = p.ESP_C[1] - p.ESP_W / 2 - 0.3, p.ESP_C[1] + p.ESP_W / 2 + 0.3
    ops.append(add("z", [un(RE(bx0 - 2, bx1 + 2, by0 - 2, by1 + 2), RE(bx0, bx1, by0, by1))], p.E_BASE, p.E_BASE + 6.0))
    # apoyos de la cubierta inferior (marco local girado 270 grados: mundo = (ly, -lx))
    hd = p.Z_GD - p.E_DECK4 - p.Z_BB
    ops.append(add("z", [un(C(ly, -lx, 4.0)) for (lx, ly) in ((64.0, 4.0), (64.0, 34.0))], p.E_BASE, hd))
    ops.append(cut("z", [un(C(sx * p.POSTE, sy * p.POSTE, 2.2)) for sx in (-1, 1) for sy in (-1, 1)], -1.0, p.E_BASE + 1.0))
    gx, gy = p.R_GATE * math.cos(math.radians(p.ANG_GATE)), p.R_GATE * math.sin(math.radians(p.ANG_GATE))
    ops.append(cut("z", [un(C(gx, gy, p.DUCTO_OD / 2 + 1.0))], -1.0, p.E_BASE + 1.0))
    return ops


def pieza_pata(p):
    """P_pata (origen en su eje, z = 0 en la mesa): columna D8 con paso M4; 4 piezas."""
    return [add("z", [un(C(0, 0, 4.0), C(0, 0, 2.2))], 0.0, p.Z_BB)]


def pieza_poste(p):
    """P_poste (origen en su eje, z = 0 sobre la base): separador D8 / paso M4 entre la base y la cubierta superior; 4 piezas."""
    return [add("z", [un(C(0, 0, 4.0), C(0, 0, 2.2))], 0.0, p.DECK_TOP - p.DECK_E - p.Z_BT)]


def pieza_embudo(p):
    """E_embudo (revolucion; origen en el eje, z = 0 en el borde de arriba del pico): cono de 'slope_deg' que lleva las pepitas
    de los tres sensores al pico, que entra 5 mm en el vaso; brida plana sobre la cubierta superior."""
    r6, T = p.R_PICO_I, p.T
    top = (p.R_END - r6) * T                         # cota de la cara de arriba del cono en R_END
    flat = top - p.E_EMB                             # cara de abajo de la brida = cara de arriba de la cubierta
    rb = p.R_END - 1.5
    pts = [(r6, -5.0), (r6 + p.E_EMB, -5.0), (r6 + p.E_EMB, 2.0 * T - p.E_EMB), (rb, (rb - r6) * T - p.E_EMB), (rb, flat),
           (p.R_END + 3.0, flat), (p.R_END + 3.0, top), (p.R_END, top), (r6, 0.0)]
    return [rev("add", pts)]


def pieza_decksup(p):
    """S_cubierta_superior (origen en el eje, z = 0 en la cara de abajo): disco D224 con hueco del embudo, 4 agujeros M4 de los
    tirantes y 6 agujeros M3 de los pies de los modulos (a 90/210/330 grados)."""
    ops = [add("z", [un(C(0, 0, p.R_DECK), C(0, 0, p.R_HUECO))], 0.0, p.DECK_E)]
    ops.append(cut("z", [un(C(sx * p.POSTE, sy * p.POSTE, 2.2)) for sx in (-1, 1) for sy in (-1, 1)], -1.0, p.DECK_E + 1.0))
    hs = []
    for a in p.ANG_MOD:
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        for x in (p.FOOT_X0 + 5.0, p.FOOT_X1 - 5.0):
            lx = p.R_MOD + x
            hs.append(un(C(lx * ca + 6.0 * sa, lx * sa - 6.0 * ca, 1.6)))     # y local = -6 -> mundo (+6 sin, -6 cos)
    ops.append(cut("z", hs, -1.0, p.DECK_E + 1.0))
    return ops


def pieza_copa(p):
    """V_copa: vaso comercial supuesto (OD70 / ID66 / alto H_CUP, fondo 2). A VERIFICAR con tu vaso real."""
    return [add("z", [un(C(0, 0, p.CUP_OD / 2))], 0.0, p.H_CUP), cut("z", [un(C(0, 0, p.CUP_ID / 2))], 2.0, p.H_CUP + 1)]


def expandir(ops):
    """Separa los huecos de cada region en operaciones propias (misma carrera): un bloque con huecos pasa a ser
    'bloque exterior' + 'corte de los huecos'; un corte con islas pasa a ser 'corte exterior' + 'bloque de las islas'.
    Motivo: SolidWorks (via API) rechaza extruir un boceto con circunferencias concentricas anidadas; as\u00ed se evita siempre."""
    res = []
    for op in ops:
        if op["k"] != "e" or not any(len(reg) > 1 for reg in op["r"]):
            res.append(op)
            continue
        exteriores = [[reg[0]] for reg in op["r"]]
        huecos = [[h] for reg in op["r"] for h in reg[1:]]
        res.append(dict(op, r=exteriores))
        res.append(dict(op, m=("cut" if op["m"] == "add" else "add"), r=huecos))
    return res
