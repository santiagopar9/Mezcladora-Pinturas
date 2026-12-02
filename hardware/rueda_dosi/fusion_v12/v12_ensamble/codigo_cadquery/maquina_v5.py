# -*- coding: utf-8 -*-
"""
MAQUINA v5 (rev. 4) - MODELO PARAMETRICO DE LAYOUT (CadQuery). NO es pieza final ni STL de impresion.
Disposicion radial: 3 modulos de rueda a 90/210/330 grados (rueda en plano vertical, eje tangencial), cada uno descarga por su
canaleta inclinada a su puerto de la tapa del mezclador (vaso central). Comprados = envolventes con las cotas de las fichas.
Marco del modulo (local): Z = eje de la rueda, +Y = arriba (tolva), -Y = abajo (conducto), +X = radial hacia afuera.
Marco mundo: Z arriba, origen en el eje del mezclador sobre la cara superior de la base.
"""
import math, os, sys, json
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "probetas")); sys.path.insert(0, HERE)   # v9: modulos de modelo9 primero
import params_v2 as P
import probetas_v2 as Q

# ---------------- parametros de este modelo (los de P vienen de la tabla unica) ----------------
W_CAN = 4.66                                  # canal de la rueda v8: pepita 4,01 + 0,65 (misma holgura relativa que 4,25 + 0,65)
R_C = 24.5  # v9 (25 alveolos): pared 2*pi*24,5/25 - 4,66 = 1,50 mm (v8: 1,47) | v8 era 39.02                                   # fondo del alveolo; con depth = D+0,45 mantiene R_W = 41,15 (envolvente de v7 intacta); pared 1,47
PARED = P.pared(R_C, W_CAN)
G = Q.geom_housing(R_C, W_CAN)
R_O, R_W = G["R_O"], G["R_W"]
HOP_H = 45.0                                  # alto de tolva plana (capacidad a verificar, ver informe)
CHUTE_H = 30.0  # v11: 25 -> 30 (macho de 8 mm bajo el bloque G_in para el manguito de la canaleta)
_OLD_CHUTE_H = 25.0                               # conducto vertical dentro de la carcasa
ALFA = 45.0                                   # inclinacion de la canaleta (provisional)
N_ALV, PITCH = Q.N_ALV, Q.PITCH
assert N_ALV == 25
PHI0 = (270.0 - PITCH / 2.0) % PITCH            # v9: angulo del primer alveolo; en reposo la ventana de descarga (270) queda tapada por un tabique
NUT_T_M = 2.4                                   # tuerca M3 (espesor)
R_MAG = 15.0                                     # v10: radio del iman de 12 mm / chip. Pared al alveolo 1,40 mm (>= 3 perimetros), al hueco D 7,3 mm; la placa del KY-003 libra el collar del motor (se verifica en CAD). v9 con iman de 5 mm: 16,4
# ---------------- KY-003 v12: medidas REALES (calibrador de Santiago, por confirmar): placa 21 x 30 mm, largo total ~40 mm con pines ----------------
# Marco de la placa: origen en el centro del chip; u = direccion chip -> pines (angulo KY_BETA en el marco del modulo); v = u girado +90 grados.
# Se ve desde la cara de componentes (la que mira a la rueda): chip centrado en la placa, ~1,8 mm hacia la izquierda mirando con los pines abajo.
KY_ALPHA = 0.0         # angulo del chip sobre la pista del iman (grados, marco del modulo). v11: 180. Cambiado: la placa de 21 x 30 no cabia junto al collar, las orejas del motor ni los ojales
KY_BETA = 0.0         # direccion chip -> pines (grados); la placa sale hacia +x (radial hacia afuera), lado libre tras girar el motor 180 grados
MOTOR_ROT = 180.0        # v12: giro del motor 28BYJ-48 sobre su eje (cuerpo, orejas, conector). v11: 0 (cuerpo en +x). 180: cuerpo en -x; el eje de planos es simetrico
KY_W, KY_L, KY_T = 21.0, 30.0, 1.6          # placa (ancho, largo sin pines, espesor)
KY_TOP = 3.0            # del centro del chip al borde superior de la placa (cuerpo del chip ~5 mm sobre el borde)
KY_PINS = 5.0           # pines rectos mas alla del borde inferior
KY_VOFF = 1.8           # centro de la placa respecto del eje del chip (v)
KY_HV = 3.3             # centro del cabezal de pines respecto del eje del chip (v); las patas del chip bajan a pads centrados bajo el chip (v = 0)
KY_HOLE_U = KY_TOP + 21.0   # agujero con anillo, abajo al centro (u) ; v = KY_VOFF
KY_PADS_U = KY_TOP + 9.5    # fila de pads de las 3 patas (u)
AZ = (90.0, 210.0, 330.0)                     # azimut de modulos R, G, B
PORT_R = 12.7                                 # puertos a 22 mm de paso (triangulo)
PORT_AZ = AZ
BACK_E = 5.0                                  # placa trasera del modulo (motor y sensor)
Z_PUERTO = None                               # se calcula
BASE_T = 5.0
# mezclador
VASO_ID, VASO_PARED, VASO_FONDO, VASO_H = 46.0, 2.0, 2.0, 30.0
Z_FONDO = 26.0                                # cara superior del fondo del vaso del mezclador (sobre el motor RB)
TAPA_T = 3.0
TUBO_PUERTO_H = 10.0
RB_L = P.v("rb_L_dib")
RB_EJE_X = 10.92                              # eje a 10,92 mm del extremo (dibujo): lectura a confirmar
RB_AZ = 90.0                                  # el cuerpo del RB04M022 sale hacia 90 grados; el vaso final queda a 270 (frente)
def Rm_param(): return RM

Z_EXTRA = 6.3 + 1.4 + 0.2   # v11: borde del embudo + 0,3 de aire sobre el embudo (CONE_TOP=6,3) + repisa 1,4 + holgura 0,2 (ver canaleta)
_OLD_Z_EXTRA = 6.0                                 # el extremo de la canaleta queda 6 mm sobre la boca del puerto
RM = float(os.environ.get("RM", "60"))        # distancia del eje del modulo al eje del mezclador (se afina por interferencias)

def loc_mod(az):
    a = math.radians(az)
    r = cq.Vector(math.cos(a), math.sin(a), 0)
    t = cq.Vector(-math.sin(a), math.cos(a), 0)
    n = t * -1.0                              # z local = -t  (x local = r, y local = Z)
    z_port_top = Z_FONDO + VASO_H + TAPA_T + TUBO_PUERTO_H
    drop = (RM - PORT_R) * math.tan(math.radians(ALFA))
    zc = z_port_top + Z_EXTRA + drop + (R_O + CHUTE_H)
    # v11: el conducto/canaleta esta en z local = H_RING/2 y el eje del puerto en z local = 0 (desalineo de 3,55 mm medido en v10): el modulo se desplaza H_RING/2 en la tangente para alinearlos
    org = cq.Vector(RM * r.x + (Q.H_RING / 2.0) * t.x, RM * r.y + (Q.H_RING / 2.0) * t.y, zc)
    return cq.Location(cq.Plane(origin=org, xDir=r, normal=n)), zc, drop

# ---------------- piezas del modulo (frame local) ----------------
def carcasa():
    c = Q.carcasa_cupon(G)
    # el cupon trae poste de eje: se retira (aqui el eje es el del motor)
    c = c.cut(Q.cyl(Q.POST_D / 2.0 + 0.01, 0.0, 30.0))
    # placa trasera mas gruesa en la zona del motor
    c = c.union(Q.cyl(24.0, -BACK_E, -Q.BACK_E))
    # agujero del resalte del motor (D9 + holgura press... usa movil)
    c = c.cut(Q.cyl((P.v("byj_resalte_D") + P.v("hol_movil")) / 2.0, -BACK_E - 0.1, 0.1))
    # agujeros roscados M3 para las orejas del motor: ejes (8, +-17.5)
    # v11: tornillos PASANTES. Agujero oblongo (4,4 en x, 6,4 en y: +-1 mm de tolerancia en la separacion de orejas) a traves de la placa
    # (z -5..0) y trampa de tuerca hexagonal oblonga en la cara delantera (z = 0), a ras (hundida 0,2). Cabeza + arandela quedan detras de la oreja.
    af = 5.5 + 0.3; Rh = af / math.sqrt(3.0)
    for s in (-1, 1):
        yc = s * P.v("byj_orejas_sep") / 2.0
        c = c.cut(cq.Workplane("XY").workplane(offset=-BACK_E - 0.1).center(8.0, yc).slot2D(6.4, 4.4, 90).extrude(BACK_E + 0.2).rotate((0, 0, 0), (0, 0, 1), MOTOR_ROT))
        for dy in (-1.0, 1.0):
            pts = [(8.0 + Rh * math.cos(math.radians(60 * k + 30)), yc + dy + Rh * math.sin(math.radians(60 * k + 30))) for k in range(6)]
            c = c.cut(cq.Workplane("XY").workplane(offset=-NUT_T_M - 0.2).polyline(pts).close().extrude(NUT_T_M + 0.3).rotate((0, 0, 0), (0, 0, 1), MOTOR_ROT))
        c = c.cut(Q.caja(8.0 - af / 2, 8.0 + af / 2, yc - 1.0, yc + 1.0, -NUT_T_M - 0.2, 0.1).rotate((0, 0, 0), (0, 0, 1), MOTOR_ROT))
    # bolsillo del KY-003 (v12): placa 21 x 30 DETRAS de la placa trasera, cara de componentes hacia la rueda; el chip (patas planas hasta los pads)
    # asoma por una ventana de la placa trasera frente al iman. Todo se dibuja en el marco de la placa (u, v) y se gira/traslada.
    pw = KY_W + 1.0                                            # cavidad: +0,5 por lado (placa por confirmar con calibrador)
    vc = KY_VOFF
    uB0, uB1 = KY_TOP - 1.7, KY_TOP + KY_L + 3.4                # basamento
    uC0, uC1 = KY_TOP - 0.2, KY_TOP + KY_L + 1.9                # cavidad (pasa 1,9 mm el borde: base del cabezal)
    c = c.union(kybox(uB0, uB1, vc - pw / 2 - 1.5, vc + pw / 2 + 1.5, -9.0, 0.0))                          # basamento (techo a ras de la cara delantera z = 0: sin voladizo al imprimir; la zanja de la herramienta del pie se abre en carcasa7)
    c = c.union(kybox(KY_TOP + KY_L - 4.8, uB1, KY_HV - 5.5, KY_HV + 5.5, -9.0, 0.0))                  # bloque del cabezal                       # basamento (techo hasta z 0: fuera del disco de la placa hace de techo)
    c = c.cut(kybox(uC0, uC1, vc - pw / 2, vc + pw / 2, -9.1, KY_PLATE_Z))                              # cavidad (el piso es la placa)
    c = c.cut(kybox(KY_TOP + KY_L - 3.4, uC1, KY_HV - 4.2, KY_HV + 4.2, -9.1, -2.5))                          # nicho del cabezal (base de pines hasta z -2,7)
    c = c.cut(kybox(uC1 - 0.5, uB1 + 0.1, KY_HV - 5.3, KY_HV + 5.3, -9.1, -2.5))                         # ranura de salida de los 3 pines
    c = c.cut(kybox(-3.8 + 0.0 - 0.0, 3.8, -3.8, 3.8, KY_PLATE_Z - 0.1, 0.1)) if False else c
    c = c.cut(kybox(-2.0 - 0.8, 9.0, -3.8, 3.8, KY_PLATE_Z - 0.1, 0.1))                                  # ventana del chip + patas (u -2,8..9, 7,6 de ancho)
    # tope bajo la placa trasera: dos pastillas en las esquinas superiores de la placa (libran el chip, las patas y los SMD L1/R1)
    for sv in (-1, 1):
        c = c.union(kybox(KY_TOP + 0.2, KY_TOP + 2.4, vc + sv * 8.2 - 1.0, vc + sv * 8.2 + 1.0, KY_COMP_Z, KY_PLATE_Z + 0.05))
    # boss del tornillo M2 (autorroscante) en el agujero con anillo de la placa
    c = c.union(kycyl(2.8, KY_COMP_Z, KY_PLATE_Z + 0.05, KY_HOLE_U, vc))
    c = c.cut(kycyl(M2_ROSCA / 2.0, KY_COMP_Z - 0.1, KY_COMP_Z + 4.0, KY_HOLE_U, vc))
    # salida del cable (3 hilos Dupont) por el lado de los pines
    return c

def tapa():
    return Q.tapa_cupon(G)

def rueda():
    z0, zt = Q.GAP_AX, Q.GAP_AX + Q.E_W
    w = W_CAN
    cuerpo = Q.cyl(R_W, z0, zt)
    for k in range(N_ALV):
        phi = PHI0 + k * PITCH
        L = (R_W + 3.0 - R_C) + w
        rc = 0.5 * (R_C + R_W + 3.0)
        x, y = rc * math.cos(math.radians(phi)), rc * math.sin(math.radians(phi))
        cuerpo = cuerpo.cut(cq.Workplane("XY").workplane(offset=z0 + Q.FONDO).center(x, y).slot2D(L, w, phi).extrude(Q.E_W - Q.FONDO + 1.0))
    # cubo con alojamiento del eje en D (hol_press 0,075 recomendado + prisionero M3 radial)
    cuerpo = cuerpo.cut(Q.hueco_D(0.075, z0 - 0.1, z0 + 8.0))
    # v10: bolsillo DIRECTO del iman de neodimio (D 12 + 0,15, profundidad IMAN_T = 2,0, a ras de la cara trasera).
    # Sin portaiman: menos piezas y menos PLA. El iman se retiene con la placa trasera de la carcasa (0,3 mm) y una gota de pegamento.
    ang = math.radians(IMAN_ANG)
    mx, my = R_MAG * math.cos(ang), R_MAG * math.sin(ang)
    cuerpo = cuerpo.cut(Q.cyl((IMAN_D + IMAN_HOL_D) / 2.0, z0 - 0.1, z0 + IMAN_T + IMAN_HUND, mx, my))
    # orificio de extraccion D 2 desde la cara delantera hasta el bolsillo: permite empujar el iman fuera sin desmontar la rueda
    cuerpo = cuerpo.cut(Q.cyl(1.0, z0 + IMAN_T + IMAN_HUND - 0.1, zt + 0.1, mx, my))
    return cuerpo

# ---------------- portaiman configurable (v8) ----------------
PORTA_D = 9.0                                # (v9, ya no se usa: el iman va en un bolsillo directo de la rueda)
SEAT_D = PORTA_D + 0.075                        # asiento del portaiman (ajuste a presion, hol_press)
SEAT_H = 4.2                                 # profundidad del asiento desde la cara trasera
IMAN_D = P.v("iman_D")                       # 5 a 10 mm (X: SIN DEFINIR)
IMAN_T = P.v("iman_t")                       # <= 3,4 mm
IMAN_ANG = KY_ALPHA + PHI0                    # v12: el iman sigue al chip (v11: chip a 180 grados)
IMAN_HOL_D = 0.25                            # v11: holgura diametral del bolsillo (PLA se encoge: v10 0,15 quedaba justo)
IMAN_HUND = 0.2                              # v11: el iman queda hundido 0,2 mm respecto de la cara trasera de la rueda (no rebosa)
assert abs(IMAN_D - 12.0) < 1e-6 and 1.5 <= IMAN_T <= 2.0, "v10: iman de 12 mm x 1,5..2,0 mm (bolsillo directo en la rueda)"

def portaiman():
    return None   # v10: eliminado; el iman de 12 mm va en un bolsillo directo en la rueda

def tolva_extra():
    return None   # la tolva plana ya viene en la carcasa y la tapa (perfiles_canales con hop_h)

def motor_28byj():
    D, Lc = P.v("byj_D_cuerpo"), P.v("byj_L_cuerpo")
    b = Q.cyl(D / 2, -BACK_E - Lc, -BACK_E, 8.0, 0.0)
    b = b.union(Q.cyl(P.v("byj_resalte_D") / 2, -BACK_E, -BACK_E + P.v("byj_resalte_h")))
    # eje: z desde -BACK_E hasta -BACK_E + eje_L (con 2 planos en la parte final)
    eje = Q.cyl(P.v("byj_eje_D") / 2, -BACK_E, -BACK_E + P.v("byj_eje_L"))
    sl = Q.caja(-1.5, 1.5, -10, 10, -BACK_E + P.v("byj_eje_L") - P.v("byj_planos_L"), -BACK_E + P.v("byj_eje_L") + 0.1)
    eje = eje.cut(Q.cyl(5, -BACK_E + P.v("byj_eje_L") - P.v("byj_planos_L"), -BACK_E + P.v("byj_eje_L") + 0.1).cut(sl))
    b = b.union(eje)
    for s in (-1, 1):                                       # orejas
        b = b.union(Q.caja(8 - 1.5, 8 + 1.5, s * 17.5 - 3.5, s * 17.5 + 3.5, -BACK_E - 1.0, -BACK_E - 0.0 + 0.0 - 0.0))
    b = b.union(Q.caja(8 + 14.0 - 0.0, 8 + P.v("byj_conector_dist") , -P.v("byj_conector_ancho") / 2, P.v("byj_conector_ancho") / 2, -BACK_E - Lc, -BACK_E - 2.0)) if False else b
    return b.rotate((0, 0, 0), (0, 0, 1), MOTOR_ROT)     # v12: motor girado sobre su eje

# ---------------- KY-003 (v12): geometria en el marco de la placa ----------------
M2_ROSCA = 1.75                                  # rosca directa M2 en PLA (agujero de la placa -> tornillo M2); no figura en la skill: a validar
KY_PLATE_Z = -3.0                                # cara inferior de la placa trasera de la carcasa
HALL_GAP = 1.5                                   # distancia aire entre la cara del iman y la cara delantera del chip (ajustable)
KY_CHIP_T = 1.6                                  # espesor del TO-92 en z (estimado)
KY_COMP_Z = -5.2                                 # cara de componentes de la placa (2,2 mm bajo la placa trasera: L1, R1 y base del cabezal de 2,5)
KY_CHIP = (R_MAG * math.cos(math.radians(KY_ALPHA)), R_MAG * math.sin(math.radians(KY_ALPHA)))   # centro del chip sobre la pista del iman
_cb, _sb = math.cos(math.radians(KY_BETA)), math.sin(math.radians(KY_BETA))
def ky_xy(u, v):
    """(u, v) del marco de la placa -> (x, y) del marco del modulo."""
    return (KY_CHIP[0] + u * _cb - v * _sb, KY_CHIP[1] + u * _sb + v * _cb)
_kc = ky_xy(KY_TOP + KY_L / 2.0, KY_VOFF)
KY_BOARD = dict(w=KY_W, l=KY_L, t=KY_T, pins_out=KY_PINS, cx=_kc[0], cy=_kc[1])     # centro de la placa (para listados)
KY_HOLES = [ky_xy(KY_HOLE_U, KY_VOFF)]                                              # agujero M2 de la placa (1 por modulo)

def kybox(u0, u1, v0, v1, z0, z1):
    """Caja alineada con la placa (marco u, v), girada KY_BETA y llevada al chip."""
    return Q.caja(u0, u1, v0, v1, z0, z1).rotate((0, 0, 0), (0, 0, 1), KY_BETA).translate((KY_CHIP[0], KY_CHIP[1], 0))

def kycyl(r, z0, z1, u, v):
    x, y = ky_xy(u, v)
    return Q.cyl(r, z0, z1, x, y)

def ky003():
    """Modulo KY-003 v12: placa 21 x 30 x 1,6 (cara de componentes hacia +z), pines rectos hacia u+ y chip Hall en patas planas
    que asoma por la ventana. Cotas de calibrador de Santiago (por confirmar); la altura del chip sobre la placa es estimada."""
    zt, zb = KY_COMP_Z, KY_COMP_Z - KY_T
    b = kybox(KY_TOP, KY_TOP + KY_L, KY_VOFF - KY_W / 2, KY_VOFF + KY_W / 2, zb, zt)
    b = b.cut(kycyl(1.5, zb - 0.1, zt + 0.1, KY_HOLE_U, KY_VOFF))                      # agujero con anillo
    # cabezal de 3 pines (2,54) en el borde inferior + puntas
    b = b.union(kybox(KY_TOP + KY_L - 3.0, KY_TOP + KY_L - 0.5, KY_HV - 3.8, KY_HV + 3.8, zt, zt + 2.5))
    for k in (-1, 0, 1):
        b = b.union(kybox(KY_TOP + KY_L - 3.0, KY_TOP + KY_L + KY_PINS, KY_HV + k * 2.54 - 0.32, KY_HV + k * 2.54 + 0.32, zt + 0.7, zt + 1.35))
    # chip TO-92 (5 x 4 x 1,6): cara delantera a HALL_GAP del iman; patas rectas hasta la fila de pads
    zf = Q.GAP_AX - HALL_GAP
    b = b.union(kybox(-2.5, 2.5, -2.05, 2.05, zf - KY_CHIP_T, zf))
    for k in (-1, 0, 1):
        p0 = cq.Vector(*ky_xy(KY_PADS_U, k * 2.54), zt)
        p1 = cq.Vector(*ky_xy(2.5, k * 1.27), zf - KY_CHIP_T / 2)
        d = p1 - p0
        b = b.union(cq.Workplane(obj=cq.Solid.makeCylinder(0.25, d.Length, p0, d)))
    return b

def iman():
    ang = math.radians(IMAN_ANG)
    return Q.cyl(IMAN_D / 2, Q.GAP_AX + IMAN_HUND, Q.GAP_AX + IMAN_HUND + IMAN_T, R_MAG * math.cos(ang), R_MAG * math.sin(ang))   # v11: apoyado en el fondo del bolsillo, hundido 0,2 mm

# ---------------- canaleta v11: manguito macho-hembra con la carcasa + orejas atornilladas + pilares en la tapa del mezclador ----------------
LEDGE_T = 1.4                                    # repisa del manguito (tope del extremo del conducto)
SLEEVE_GAP = 0.2                                 # holgura del manguito sobre el conducto de la carcasa
BLOCK_Y = -(R_O + 22.0)                          # cara inferior del bloque G_in de la carcasa (y local)
EAR_X, EAR_YH = 10.5, None                       # eje de los tornillos de union (x = +-EAR_X), y se fija abajo
TAB_Z0, TAB_Z1 = -4.5, 0.0                       # orejeta de la carcasa (z local)
SLV_EAR_Z0, SLV_EAR_Z1 = -7.5, -4.5              # oreja del manguito, detras de la orejeta
D_M3 = 3.4
FLANGE_T = 3.0
CONE_TOP = 6.3                                   # el extremo inferior de la canaleta queda 0,3 mm sobre el borde del embudo (zt + 6)
PIL_D = 11.0                                     # pilares de la tapa del mezclador: posicion diagonal (+-PIL_D, +-PIL_D) respecto del eje del puerto: libra los haces G_out
def y_stub_end(): return -(R_O + CHUTE_H)
def y_sleeve_bottom(): return y_stub_end() - SLEEVE_GAP - LEDGE_T
def duct_start_y(): return y_sleeve_bottom()
def y_tab_hole(): return 0.5 * (BLOCK_Y + y_sleeve_bottom())

def canaleta():
    """Canaleta v11 (marco local): manguito vertical HEMBRA sobre el conducto macho de la carcasa (tope en la repisa, holgura 0,2), ducto a 45 grados
    con ambos extremos cortados en horizontal, brida inferior con dos orejas, y orejas traseras del manguito para atornillar a las orejetas de la carcasa."""
    wi, ai, c = G["W_descarga"], Q.H_RING, 1.6
    run = RM - PORT_R
    drop = run * math.tan(math.radians(ALFA))
    Sy = duct_start_y()
    yend = Sy - drop
    zc = Q.H_RING / 2.0
    Lbox = 3.0 * (run + drop)
    ext = cq.Workplane("XY").box(Lbox, wi + 2 * c, ai + 2 * c, centered=(False, True, True)).translate((-30.0, 0, 0))
    inn = cq.Workplane("XY").box(Lbox + 2, wi, ai, centered=(False, True, True)).translate((-31.0, 0, 0))
    d = ext.cut(inn)
    d = d.rotate((0, 0, 0), (0, 0, 1), 180.0 + ALFA).translate((0, Sy, zc))
    d = d.intersect(Q.caja(-300, 300, yend, Sy, -50, 50))
    # manguito hembra
    xs = 5.1 + SLEEVE_GAP + c                       # semiancho exterior del manguito
    zs0, zs1 = -3.0 - SLEEVE_GAP - c, 10.1 + SLEEVE_GAP + c
    yT = Sy + LEDGE_T
    sl = Q.caja(-xs, xs, Sy, BLOCK_Y - 0.1, zs0, zs1)
    sl = sl.cut(Q.caja(-5.1 - SLEEVE_GAP, 5.1 + SLEEVE_GAP, yT, BLOCK_Y + 1.0, -3.0 - SLEEVE_GAP, 10.1 + SLEEVE_GAP))
    sl = sl.cut(Q.caja(-wi / 2, wi / 2, Sy - 0.1, yT + 0.1, 0.0, ai))
    # alivio de 1,0 x 45 grados en la cara inferior de la repisa (ambos lados): la pepita (D 4,01) que baja pegada a una pared rozaba la esquina 0,1 mm (prueba de pepitas v11)
    for sx in (-1, 1):
        tri = [(sx * wi / 2, Sy - 0.01), (sx * wi / 2, Sy + 1.0), (sx * (wi / 2 + 1.0), Sy - 0.01)]
        sl = sl.cut(cq.Workplane("XY").workplane(offset=0.0).polyline(tri).close().extrude(ai))
    # orejas traseras del manguito (detras de las orejetas de la carcasa), con agujero pasante Ø3,4 en z
    yh = y_tab_hole()
    for sx in (-1, 1):
        e = Q.caja(min(sx * (xs - 0.1), sx * (EAR_X + 3.5)), max(sx * (xs - 0.1), sx * (EAR_X + 3.5)), yh - 4.0, yh + 4.0, SLV_EAR_Z0, SLV_EAR_Z1)
        e = e.cut(Q.cyl(D_M3 / 2.0, SLV_EAR_Z0 - 0.1, SLV_EAR_Z1 + 0.2, sx * EAR_X, yh))
        sl = sl.union(e)
    # brida inferior: dos orejas diagonales con agujero vertical sobre los pilares de la tapa del mezclador
    xf = -run
    yb = yend + FLANGE_T
    fl = None
    for sg in (1, -1):
        hx, hz = xf + PIL_D, zc + sg * PIL_D                  # ambos pilares hacia afuera (radial +): hacia adentro estan los otros puertos
        z_in = zc + sg * (ai / 2 + c - 0.1)
        z_out = hz + sg * 3.5
        x_lo, x_hi = xf - 3.5, hx + 3.5
        t = Q.caja(min(x_lo, x_hi), max(x_lo, x_hi), yend, yb, min(z_in, z_out), max(z_in, z_out))
        t = t.cut(Q.cyl(D_M3 / 2.0, yend - 0.1, yb + 0.1, hx, hz).rotate((0, 0, 0), (1, 0, 0), 0) if False else cq.Workplane("XZ").workplane(offset=-(yb + 0.1)).center(hx, hz).circle(D_M3 / 2.0).extrude(FLANGE_T + 0.2))
        fl = t if fl is None else fl.union(t)
    return d.union(sl).union(fl)

def barrera_G_in():
    # collar del sensor de paso por canal (ID 6, dos haces cruzados): envolvente
    return None

def columna():
    # columna de soporte bajo el modulo, lado exterior (radial), hasta la base
    return None

# ---------------- mezclador y compradas (frame mundo) ----------------
def vaso_mezclador():
    ro = VASO_ID / 2 + VASO_PARED
    v = Q.cyl(ro, Z_FONDO - VASO_FONDO, Z_FONDO + VASO_H).cut(Q.cyl(VASO_ID / 2, Z_FONDO, Z_FONDO + VASO_H + 1))
    # orificio de salida (puerto de descarga) a 270 grados, r=16, D=8, y orificio del eje
    v = v.cut(Q.cyl(4.0, Z_FONDO - VASO_FONDO - 1, Z_FONDO + 1, 0, -19.0)).cut(Q.cyl(3.5, Z_FONDO - VASO_FONDO - 1, Z_FONDO + 1))
    return v

def tapa_mezclador():
    ro = VASO_ID / 2 + VASO_PARED
    z0 = Z_FONDO + VASO_H
    t = Q.cyl(ro, z0, z0 + TAPA_T)
    for az in PORT_AZ:
        x, y = PORT_R * math.cos(math.radians(az)), PORT_R * math.sin(math.radians(az))
        t = t.union(Q.cyl(5.0, z0 + TAPA_T, z0 + TAPA_T + TUBO_PUERTO_H, x, y))
    for az in PORT_AZ:
        x, y = PORT_R * math.cos(math.radians(az)), PORT_R * math.sin(math.radians(az))
        t = t.cut(Q.cyl(3.25, z0 - 0.1, z0 + TAPA_T + TUBO_PUERTO_H + 0.1, x, y))
    return t

def paleta():
    """Eje + aspa plana en cruz (provisional): sube del eje del RB a 5,83 mm sobre el motor y se prolonga por el acople."""
    eje = Q.cyl(3.0, RB_H, Z_FONDO + 12.0)
    asp = Q.caja(-19.0, 19.0, -2.0, 2.0, Z_FONDO + 2.0, Z_FONDO + 12.0).union(Q.caja(-2.0, 2.0, -19.0, 19.0, Z_FONDO + 2.0, Z_FONDO + 12.0))
    return eje.union(asp)

def motor_rb():
    az = math.radians(RB_AZ)
    box = Q.caja(-RB_EJE_X, RB_L - RB_EJE_X, -RB_ESP / 2, RB_ESP / 2, 0.0, RB_H)
    return box.rotate((0, 0, 0), (0, 0, 1), RB_AZ)

RB_ESP = P.v("rb_espesor_dib")
RB_H = P.v("rb_ancho_dib")                                  # la caja se apoya sobre su cara de 22,35 de alto

def base():
    return Q.caja(-120, 120, -120, 120, -BASE_T, 0.0)

def sg90_y_compuerta():
    # SG90 envolvente bajo el puerto de salida del vaso mezclador (a 270 grados), cuerpo horizontal junto al vaso
    cw, cl = P.v("sg_cuerpo_w"), P.v("sg_cuerpo_l")
    s = Q.caja(-cw / 2, cw / 2, -cl / 2, cl / 2, 0, P.v("sg_h_cuerpo"))
    s = s.translate((33.0, -19.0, 0))
    return s

def vaso_final():
    ro, ri = 16.5, 15.0
    v = Q.cyl(ro, 0.0, 22.0).cut(Q.cyl(ri, 2.0, 23.0))
    return v.translate((0, -28.0, 0))

def construir():
    partes = {}
    ensamb_mod = {}
    for i, az in enumerate(AZ):
        loc, zc, drop = loc_mod(az)
        col = "RGB"[i]
        for nombre, f in (("carcasa", carcasa), ("tapa", tapa), ("rueda", rueda), ("motor28byj", motor_28byj), ("ky003", ky003), ("iman", iman), ("canaleta", canaleta)):
            s = f()
            if s is None: continue
            partes["%s_%s" % (nombre, col)] = s.val().moved(loc)
    partes["base"] = base().val()
    partes["vaso_mezclador"] = vaso_mezclador().val()
    partes["tapa_mezclador"] = tapa_mezclador().val()
    partes["paleta"] = paleta().val()
    partes["motor_RB04M022"] = motor_rb().val()
    partes["sg90_salida"] = sg90_y_compuerta().val()
    partes["vaso_final"] = vaso_final().val()
    return partes

if __name__ == "__main__":
    ps = construir()
    zmax = max(s.BoundingBox().zmax for s in ps.values())
    print("RM", RM, "pared", round(PARED, 3), "R_O", round(R_O, 2), "alto total", round(zmax, 1), "objetivo", P.v("H_objetivo"))
    nombres = list(ps)
    choques = []
    for i in range(len(nombres)):
        for j in range(i + 1, len(nombres)):
            a, b = ps[nombres[i]], ps[nombres[j]]
            ba, bb = a.BoundingBox(), b.BoundingBox()
            if ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin or ba.zmax < bb.zmin or bb.zmax < ba.zmin:
                continue
            vol = a.intersect(b).Volume()
            if vol > 0.5:
                choques.append((nombres[i], nombres[j], round(vol, 1)))
    print("interferencias (>0,5 mm3):", len(choques))
    for c in choques: print("  ", c)
    comp = cq.Compound.makeCompound(list(ps.values()))
    cq.exporters.export(cq.Workplane(obj=comp), os.path.join(HERE, "maquina_v5_layout.step"))
    json.dump({"RM": RM, "alto": zmax, "choques": choques}, open(os.path.join(HERE, "resultado_layout.json"), "w"))
