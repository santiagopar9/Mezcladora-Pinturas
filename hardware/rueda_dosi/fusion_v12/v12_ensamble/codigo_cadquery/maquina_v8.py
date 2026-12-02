# -*- coding: utf-8 -*-
"""
MAQUINA v7 = v6 + ESTRUCTURA COMPLETA: base con patas y bahia de electronica, postes huecos con zapata, pie de carcasa atornillado,
cubiertas traseras, tapas de tolva, tambor del mezclador con soporte del RB04M022 y abrazaderas, cuna del SG90 atornillada.
CadQuery (no Fusion). Marco local de modulo y mundo como en v5/v6. Sin STL de maquina final.
"""
import math, os, sys, json
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import maquina_v6 as V   # (modelo9: v5/v6 con rueda de 25 alveolos)
M, Q, P = V.M, V.Q, V.P
cyl, caja = Q.cyl, Q.caja

# ---------------- parametros estructurales (todos editables) ----------------
BASE_HALF = 140.0
FOOT_C = 118.0                     # centro de las patas (v8: base de esquinas redondeadas R30)
BASE_R = 30.0                      # radio de esquina de la base y de la cubierta inferior                 # lamina de base 280 x 280
BASE_T = 6.0                      # MDF/acrilico de 6 mm (comprada, corte laser/CNC)
FEET_H = 17.0                     # bahia de electronica bajo la base
COVER_T = 3.0                     # cubierta inferior
PIE_D = 26.0                      # patas de esquina impresas
RM = float(os.environ.get("RM", "50"))            # v9.1: barrido AZ0 x RM x DXF (layout_check): sin choques desde RM 42 (AZ0 20..40); RM 50 es el minimo con acceso en sitio a los 61 tornillos (acceso_tapa.py)
M.RM = RM
M.ALFA = 45.0                     # canaleta a 45 (provisional; angulo minimo a probar)
HOP_HALF = 15.0                   # v9: semiancho superior de la tolva (v8: 12); capacidad estimada ~47 pepitas en la tolva + ~12 en los alveolos cargados
Q.perfiles_canales.__defaults__ = (M.HOP_H, HOP_HALF, M.CHUTE_H, 2.0)   # CORRECCION v7.1: la tolva real mide HOP_H (antes 28 por defecto y la tapa flotaba 15 mm)
M.VASO_H = 24.0                   # vaso mezclador mas bajo (capacidad sobrada) para recuperar altura
AZ0 = float(os.environ.get("AZ0", "30"))
M.AZ = (AZ0, AZ0 + 120.0, AZ0 + 240.0)       # modulos girados: el SG90 y el cuerpo del RB quedan en huecos entre modulos (v9: AZ0 se barre)
M.PORT_AZ = M.AZ
M.BASE_T = BASE_T
V.XS = 42.0                       # eje del SG90 desplazado fuera del tambor
V.BASE_HALF = BASE_HALF
FOOT_X0, FOOT_X1, FOOT_Y0, FOOT_Y1 = 28.0, 58.0, -58.0, -36.0
FOOT_Z0, FOOT_Z1 = -3.0, Q.H_RING + 6.0
POST_Z0, POST_Z1 = -35.0, FOOT_Z1
FIL = 4.0                          # radio de redondeo de pie y poste (v8)
POST_W = float(os.environ.get('POST_W', '1.6'))        # v9.2 (PLA): pared del poste hueco (v9.1: 3,0). Esfuerzo en la raiz < 1 MPa: sobra rigidez
TOP_T = 6.0                        # placa superior del poste
ZAP_X0, ZAP_X1, ZAP_Z0, ZAP_Z1 = 18.0, 72.0, -45.0, 25.0
ZAP_T = float(os.environ.get('ZAP_T', '3.0'))        # v9.2 (PLA): zapata (v9.1: 5,0)
SPG_X0, SPG_X1, SPG_Z0, SPG_Z1, SPG_H = 31.0, 49.0, 2.0, 8.0, 3.0
BOLT_PIE = [(54.0, 3.0), (54.0, 11.0)]                  # (x, z) tornillos M3 verticales del pie al poste
ZAP_BOLTS = [(23.0, -40.0), (66.0, -40.0), (23.0, 20.0), (66.0, 20.0)]
NUT_AF, NUT_T = 5.5, 2.4
M3_PASA, M3_ROSCA = P.v("d_M3_pasa"), P.v("d_M3_rosca")
HOL_PRESS = P.v("hol_press")
BOSS = [(-40.0, 20.0), (-40.0, -20.0), (44.0, 18.0), (44.0, -18.0)]     # bosses de la cubierta trasera (x, y locales)
COV_X0, COV_X1, COV_Y0, COV_Y1 = -46.0, 58.0, -28.0, 28.0
COV_Z0 = -35.0
KB_X0, KB_X1, KB_D, KB_Z0 = -35.8, -22.2, 11.0, -16.0      # abultamiento de la cubierta bajo la placa del KY-003
COV_W = float(os.environ.get('COV_W', '1.6'))        # v9.2 (PLA): pared de cubierta trasera y tapa de tolva (v9.1: 2,5)
COV_FLOOR = float(os.environ.get('COV_FLOOR', '1.6')) # v9.2: fondo de la cubierta (v9.1: 2,5); el asiento de la cabeza del tornillo conserva 2,5 con una almohadilla
PAD_R, PAD_T = 5.8, 2.5
TAIL_Y0 = -58.0
CAP_T, CAP_SKIRT = 3.0, 6.0
# tambor del mezclador
DR_ID = 2 * 25.0 + 0.5; DR_OD = DR_ID + 5.0; DR_TOP = 33.0
LEDGE_Z0, LEDGE_Z1 = 26.0, 28.0
CHAFLAN_CODO = 1.5                # alivio del codo del conducto (mm)

def hexnut(x, z, y0, y1):
    """Prisma hexagonal vertical (eje Y local) para una tuerca M3 (cara a cara NUT_AF + 0,2)."""
    af = NUT_AF + 0.2
    R = af / math.sqrt(3.0)
    pts = [(x + R * math.cos(math.radians(60 * k)), z + R * math.sin(math.radians(60 * k))) for k in range(6)]
    w = cq.Workplane("XZ").polyline(pts).close().extrude(-(y1 - y0))      # XZ normal = -Y => extrude(-d) va hacia +Y
    return w.translate((0, y0, 0))

# ---------------- modulo ----------------
def carcasa7():
    c = M.carcasa()
    # collar del sensor G_in + dos haces
    y0, y1 = -(M.R_O + 2.0), -(M.R_O + 22.0)
    c = c.union(caja(-13.0, 13.0, y1, y0, -3.0, Q.H_RING))
    c = c.cut(caja(-M.G["W_descarga"] / 2, M.G["W_descarga"] / 2, y1 - 0.1, y0 + 0.1, 0.0, Q.H_RING + 0.01))
    # chaflan de alivio en la esquina interior izquierda de la salida del conducto vertical (codo a 45 grados):
    # sin el, la pepita (D 4,01) que baja por la linea central roza la esquina ~0,15 mm (hallazgo de pepitas_v8.py)
    CH = CHAFLAN_CODO
    yS = -(M.R_O + M.CHUTE_H)
    xw = -M.G["W_descarga"] / 2.0
    tri = [(xw + 0.05, yS + CH), (xw + 0.05, yS - 0.01), (xw - CH, yS - 0.01)]
    c = c.cut(cq.Workplane("XY").polyline(tri).close().extrude(Q.H_RING + 0.01))
    for yb in V.GIN_Y:
        c = c.cut(cq.Workplane("YZ").workplane(offset=-14.0).center(yb, Q.H_RING / 2.0).circle(V.BEAM_D / 2.0).extrude(28.0))
    # pie integral: bloque unido a la placa trasera, al aro y al ojal 315; recortado para no tocar la tapa
    foot = caja(FOOT_X0, FOOT_X1, FOOT_Y0, FOOT_Y1, FOOT_Z0, FOOT_Z1).edges("|Y").fillet(FIL)
    foot = foot.cut(cyl(M.R_O + 4.0 + 0.3, Q.H_RING - 0.1, FOOT_Z1 + 1))                       # holgura con el disco de la tapa
    for (lx, ly) in Q.lug_pos(M.G):
        foot = foot.cut(cyl(4.5 + 0.3, Q.H_RING - 0.1, FOOT_Z1 + 1, lx, ly))                     # y con los ojales de la tapa
    c = c.union(foot)
    # el pie debe quedar fijo a la carcasa: puente de refuerzo con la placa trasera
    # alojamiento del espigon en la cara inferior del pie y agujeros pasantes M3
    c = c.cut(caja(SPG_X0 - HOL_PRESS, SPG_X1 + HOL_PRESS, FOOT_Y0 - 0.1, FOOT_Y0 + SPG_H + 0.2, SPG_Z0 - HOL_PRESS, SPG_Z1 + HOL_PRESS))
    for (bx, bz) in BOLT_PIE:
        c = c.cut(cq.Workplane("XZ").workplane(offset=-FOOT_Y1 - 0.1).center(bx, bz).circle(M3_PASA / 2).extrude(FOOT_Y1 - FOOT_Y0 + 0.4))
        c = c.cut(cq.Workplane("XZ").workplane(offset=-FOOT_Y1 - 0.1).center(bx, bz).circle(3.3).extrude(4.0))   # cabeza avellanada simple (avance 4 mm)
    # canal de cables del sensor G_in hacia el poste (viga con ranura abierta por la cara trasera)
    c = c.union(caja(13.0 - 0.5, FOOT_X0, -70.0 + DYF, -62.0 + DYF, FOOT_Z0, Q.H_RING))
    c = c.cut(caja(13.0 - 0.6, FOOT_X0 + 0.1, -68.0 + DYF, -64.0 + DYF, FOOT_Z0 - 0.1, 1.0))
    # bosses de la cubierta trasera (x, y locales)
COV_X0, COV_X1, COV_Y0, COV_Y1 = -46.0, 58.0, -28.0, 28.0
COV_Z0 = -35.0
KB_X0, KB_X1, KB_D, KB_Z0 = -35.8, -22.2, 11.0, -16.0      # abultamiento de la cubierta bajo la placa del KY-003
TAIL_Y0 = -58.0
CAP_T, CAP_SKIRT = 3.0, 6.0
# tambor del mezclador
DR_ID = 2 * 25.0 + 0.5; DR_OD = DR_ID + 5.0; DR_TOP = 33.0
LEDGE_Z0, LEDGE_Z1 = 26.0, 28.0

# ================= v9: reescalado por la rueda de 25 alveolos (R_O 45,4 -> 30,88) =================
# El pie de la carcasa (y con el el poste, la zapata, los tornillos y la cola de la cubierta) se mueve para que su esquina interior
# conserve la misma separacion radial al aro que en v8 (R_O + 0,21): esquina v8 (28, -36) escalada por (R_O9 + 0,207) / 45,607.
_R_O8 = 45.4
_esc = (M.R_O + (math.hypot(28.0, 36.0) - _R_O8)) / math.hypot(28.0, 36.0)
DXF, DYF = 28.0 * _esc - 28.0, -36.0 * _esc + 36.0
# El desplazamiento radial del pie hacia adentro (DXF) se limita: con -8,9 mm el poste del modulo B choca con la cuna del SG90
# (verificar_v8, RM = 54). DXF_LIM se elige con el barrido de verificar_v8 (ver informe v9).
DXF = max(DXF, float(os.environ.get("DXF_LIM", "-9.0")))   # v9.1: con AZ0 30 el pie va en su posicion natural (-8,91)   # -2: barrido RM 54 -> -6 y -4 chocan con la cuna del SG90; -2 y 0 limpios
FOOT_X0, FOOT_X1, FOOT_Y0, FOOT_Y1 = FOOT_X0 + DXF, FOOT_X1 + DXF, FOOT_Y0 + DYF, FOOT_Y1 + DYF
ZAP_X0, ZAP_X1 = ZAP_X0 + DXF, ZAP_X1 + DXF
SPG_X0, SPG_X1 = SPG_X0 + DXF, SPG_X1 + DXF
BOLT_PIE = [(x + DXF, z) for (x, z) in BOLT_PIE]
ZAP_BOLTS = [(x + DXF, z) for (x, z) in ZAP_BOLTS]
TAIL_Y0 = FOOT_Y0
# cubierta trasera: rodea motor (collar r 16,44 en x = 8), KY-003 (placa x -24,9..-9,9) y llega a la cola del pie
COV_X0, COV_X1, COV_Y0, COV_Y1 = -31.5, FOOT_X1, -31.0, 27.0   # y1: el interior (24,5) libra el refuerzo trasero R 24
# v12: abultamiento de la cubierta = tira girada en el marco de la placa del KY-003 (u desde el chip, v lateral); aloja placa, pines y enchufe Dupont
KB_U0, KB_U1 = 8.0, 50.0                      # u: arranca dentro de la cubierta principal; termina ~14 mm tras los pines (enchufe Dupont de 3 vias)
KB_HALF = (M.KY_W + 1.0) / 2.0 + 1.5 + 0.35 + COV_W      # semiancho exterior: cavidad + pared del basamento + 0,35 de holgura + pared de la cubierta
KB_Z0 = -16.0
BOSS = [(-25.5, 17.0), (6.0, -24.0), (14.0, 20.0), (26.0, -18.0)]  # dentro del disco trasero (R 34,9), libres de motor, orejas, conector y KY-003

def hexnut(x, z, y0, y1):
    """Prisma hexagonal vertical (eje Y local) para una tuerca M3 (cara a cara NUT_AF + 0,2)."""
    af = NUT_AF + 0.2
    R = af / math.sqrt(3.0)
    pts = [(x + R * math.cos(math.radians(60 * k)), z + R * math.sin(math.radians(60 * k))) for k in range(6)]
    w = cq.Workplane("XZ").polyline(pts).close().extrude(-(y1 - y0))      # XZ normal = -Y => extrude(-d) va hacia +Y
    return w.translate((0, y0, 0))

# ---------------- modulo ----------------
def carcasa7():
    c = M.carcasa()
    # collar del sensor G_in + dos haces
    y0, y1 = -(M.R_O + 2.0), -(M.R_O + 22.0)
    c = c.union(caja(-13.0, 13.0, y1, y0, -3.0, Q.H_RING))
    c = c.cut(caja(-M.G["W_descarga"] / 2, M.G["W_descarga"] / 2, y1 - 0.1, y0 + 0.1, 0.0, Q.H_RING + 0.01))
    # chaflan de alivio en la esquina interior izquierda de la salida del conducto vertical (codo a 45 grados):
    # sin el, la pepita (D 4,01) que baja por la linea central roza la esquina ~0,15 mm (hallazgo de pepitas_v8.py)
    CH = CHAFLAN_CODO
    yS = -(M.R_O + M.CHUTE_H)
    xw = -M.G["W_descarga"] / 2.0
    tri = [(xw + 0.05, yS + CH), (xw + 0.05, yS - 0.01), (xw - CH, yS - 0.01)]
    c = c.cut(cq.Workplane("XY").polyline(tri).close().extrude(Q.H_RING + 0.01))
    for yb in V.GIN_Y:
        c = c.cut(cq.Workplane("YZ").workplane(offset=-14.0).center(yb, Q.H_RING / 2.0).circle(V.BEAM_D / 2.0).extrude(28.0))
    # pie integral: bloque unido a la placa trasera, al aro y al ojal 315; recortado para no tocar la tapa
    foot = caja(FOOT_X0, FOOT_X1, FOOT_Y0, FOOT_Y1, FOOT_Z0, FOOT_Z1).edges("|Y").fillet(FIL)
    foot = foot.cut(cyl(M.R_O + 4.0 + 0.3, Q.H_RING - 0.1, FOOT_Z1 + 1))                       # holgura con el disco de la tapa
    for (lx, ly) in Q.lug_pos(M.G):
        foot = foot.cut(cyl(4.5 + 0.3, Q.H_RING - 0.1, FOOT_Z1 + 1, lx, ly))                     # y con los ojales de la tapa
    c = c.union(foot)
    # el pie debe quedar fijo a la carcasa: puente de refuerzo con la placa trasera
    # alojamiento del espigon en la cara inferior del pie y agujeros pasantes M3
    c = c.cut(caja(SPG_X0 - HOL_PRESS, SPG_X1 + HOL_PRESS, FOOT_Y0 - 0.1, FOOT_Y0 + SPG_H + 0.2, SPG_Z0 - HOL_PRESS, SPG_Z1 + HOL_PRESS))
    for (bx, bz) in BOLT_PIE:
        c = c.cut(cq.Workplane("XZ").workplane(offset=-FOOT_Y1 - 0.1).center(bx, bz).circle(M3_PASA / 2).extrude(FOOT_Y1 - FOOT_Y0 + 0.4))
        c = c.cut(cq.Workplane("XZ").workplane(offset=-FOOT_Y1 - 0.1).center(bx, bz).circle(3.3).extrude(4.0))   # cabeza avellanada simple (avance 4 mm)
    # v12: zanja de 1,3 mm en el techo del basamento del KY-003 para la herramienta (Ø8) del tornillo del pie (x 45, z 3)
    c = c.cut(caja(BOLT_PIE[0][0] - 4.3, BOLT_PIE[0][0] + 4.3, FOOT_Y1, 16.0, -1.3, 0.2))
    # canal de cables del sensor G_in hacia el poste (viga con ranura abierta por la cara trasera)
    c = c.union(caja(13.0 - 0.5, FOOT_X0, -70.0 + DYF, -62.0 + DYF, FOOT_Z0, Q.H_RING))
    c = c.cut(caja(13.0 - 0.6, FOOT_X0 + 0.1, -68.0 + DYF, -64.0 + DYF, FOOT_Z0 - 0.1, 1.0))
    # tornillos M3x4 del KY-003 (posiciones de los agujeros de la placa: PROVISIONALES, sin cota en la ficha)
    # v9: se retiran los agujeros M3 provisionales del KY-003 de v7 (la placa va con los 2 bosses M2 de maquina_v5)
    # bosses de la cubierta trasera
    # v11: orejetas de union con la canaleta (macho-hembra + 2 tornillos M3 pasantes en z): cuelgan de la cara inferior del bloque G_in,
    # fuera de los haces (y < bloque). Tuerca hexagonal hundida 0,2 en la cara delantera (z = TAB_Z1).
    yh = M.y_tab_hole(); af = NUT_AF + 0.3; Rh = af / math.sqrt(3.0)
    for sx in (-1, 1):
        x0, x1 = sx * 7.1, sx * (M.EAR_X + 3.5)
        c = c.union(caja(min(x0, x1), max(x0, x1), yh - 4.0, M.BLOCK_Y + 0.2, M.TAB_Z0, M.TAB_Z1))
        c = c.cut(cyl(M3_PASA / 2, M.TAB_Z0 - 0.1, M.TAB_Z1 + 0.1, sx * M.EAR_X, yh))
        pts = [(sx * M.EAR_X + Rh * math.cos(math.radians(60 * k)), yh + Rh * math.sin(math.radians(60 * k))) for k in range(6)]
        c = c.cut(cq.Workplane("XY").workplane(offset=M.TAB_Z1 - NUT_T - 0.2).polyline(pts).close().extrude(NUT_T + 0.3))
    # v11: bosses de la cubierta con tornillo PASANTE (Ø3,4) y tuerca M3 cautiva en una ranura lateral (sin rosca en PLA).
    # La ranura (5,8 de ancho x 2,6 de alto) abre hacia el interior de la cubierta, se carga con la cubierta retirada.
    for (bx, by) in BOSS:
        c = c.union(cyl(4.3, -9.0, -2.9, bx, by))
        c = c.cut(cyl(M3_PASA / 2, -9.1, -3.2, bx, by))                              # paso del tornillo (ciego arriba: no perfora la placa)
        d = math.hypot(bx, by); ux, uy = -bx / d, -by / d                            # hacia el centro del modulo
        ang = math.degrees(math.atan2(uy, ux))
        slot = cq.Workplane("XY").workplane(offset=-6.4).center(0, 0).rect(10.0, 5.8).extrude(2.6).translate((5.0, 0, 0)).rotate((0, 0, 0), (0, 0, 1), ang).translate((bx, by, 0))
        c = c.cut(slot)
    return c

def poste7():
    _, zc, _ = M.loc_mod(90)
    yb = -zc
    p = caja(FOOT_X0, FOOT_X1, yb, FOOT_Y0, POST_Z0, POST_Z1).edges("|Y").fillet(FIL + 4.0)       # caja exterior con aristas verticales redondeadas
    p = p.cut(caja(FOOT_X0 + POST_W, FOOT_X1 - POST_W, yb - 1, FOOT_Y0 - TOP_T, POST_Z0 + POST_W, POST_Z1 - POST_W).edges("|Y").fillet(FIL + 1.0))   # cavidad (pasa los cables)
    p = p.union(caja(ZAP_X0, ZAP_X1, yb, yb + ZAP_T, ZAP_Z0, ZAP_Z1))                   # zapata
    # costillas de la zapata al poste (4 triangulos simples: rampas de 20 mm)
    for (xa, xb) in ((FOOT_X0 - 20, FOOT_X0), (FOOT_X1, FOOT_X1 + 12)):
        pass
    p = p.union(caja(SPG_X0, SPG_X1, FOOT_Y0 - 1e-3, FOOT_Y0 + SPG_H, SPG_Z0, SPG_Z1))   # espigon
    # puerto de cables hacia la cubierta trasera: z -30..-6, x 34..46 en la placa superior
    p = p.cut(caja(34.0 + DXF, 46.0 + DXF, FOOT_Y0 - TOP_T - 0.1, FOOT_Y0 + 0.1, -30.0, -6.0))
    # trampas de tuerca hexagonales en la cara superior de la placa y agujero pasante
    for (bx, bz) in BOLT_PIE:
        p = p.cut(hexnut(bx, bz, FOOT_Y0 - NUT_T, FOOT_Y0 + 0.01))
        p = p.cut(cq.Workplane("XZ").workplane(offset=-FOOT_Y0 + 0.1).center(bx, bz).circle(M3_PASA / 2).extrude(TOP_T + 0.4))
    # agujeros de la zapata (M3 pasante; la tuerca queda bajo la base)
    for (bx, bz) in ZAP_BOLTS:
        p = p.cut(cq.Workplane("XZ").workplane(offset=-(yb + ZAP_T) - 0.1).center(bx, bz).circle(M3_PASA / 2).extrude(ZAP_T + 0.4))
    # ventana lateral para el cable del G_in (grommet): pared x 28..31, y -68..-64, z -3..1
    p = p.cut(caja(FOOT_X0 - 0.1, FOOT_X0 + POST_W + 0.1, -68.0 + DYF, -64.0 + DYF, -3.0, 1.0))
    # abertura de cables en la zapata hacia la base
    p = p.cut(caja(34.0 + DXF, 46.0 + DXF, yb - 0.1, yb + ZAP_T + 0.1, -30.0, 6.0))
    return p

def cubierta_trasera():
    """Cubierta con cola: cubre motor, KY-003 y cableado; baja hasta la placa superior del poste. Abierta hacia la carcasa (z = -3)."""
    outer = caja(COV_X0, COV_X1, COV_Y0, COV_Y1, COV_Z0, -3.0 - 0.0).union(caja(FOOT_X0, FOOT_X1, TAIL_Y0, COV_Y0 + 0.01, COV_Z0, -3.0))
    vc = M.KY_VOFF
    outer = outer.union(M.kybox(KB_U0, KB_U1, vc - KB_HALF, vc + KB_HALF, KB_Z0, -3.0))   # v12: abultamiento girado para placa, pines y enchufe del KY-003
    inner = caja(COV_X0 + COV_W, COV_X1 - COV_W, COV_Y0 + COV_W, COV_Y1 - COV_W, COV_Z0 + COV_FLOOR, -2.9).union(M.kybox(KB_U0 - 1.0, KB_U1 - COV_W, vc - KB_HALF + COV_W, vc + KB_HALF - COV_W, KB_Z0 + COV_W, -2.9)).union(caja(FOOT_X0 + COV_W, FOOT_X1 - COV_W, TAIL_Y0 - 0.1, COV_Y0 + COV_W + 0.1, COV_Z0 + COV_FLOOR, -2.9))
    c = outer.cut(inner)
    # el contorno exterior se libra del disco de la placa trasera? no: la cubierta se apoya en z = -3. Se recorta por la placa para evitar solape
    for (bx, by) in BOSS:
        # v9.2: almohadilla de 2,5 mm bajo la cabeza (dentro del volumen que antes ocupaba el fondo de 2,5 -> sin choques nuevos)
        c = c.union(cyl(PAD_R, COV_Z0, COV_Z0 + PAD_T, bx, by))
    for (bx, by) in BOSS:
        c = c.cut(cyl(M3_PASA / 2, COV_Z0 - 1, COV_Z0 + PAD_T + 1, bx, by))
        c = c.cut(cyl(3.4, COV_Z0 - 1, COV_Z0 + 1.6, bx, by))           # cajeado de cabeza
    # ventana de acceso al conector del 28BYJ / KY-003: hueco inferior de la cola ya abierto; ranura de cable lateral
    c = c.cut(M.kybox(KB_U1 - COV_W - 0.1, KB_U1 + 0.1, M.KY_HV - 6.0, M.KY_HV + 6.0, KB_Z0 + COV_W, KB_Z0 + COV_W + 7.0))   # v12: salida del cable del KY-003 al final de la tira
    return c

def tapa_tolva():
    """Tapa de la tolva (encaja por fuera): placa + faldon; evita polvo y deja ver el nivel por la ventana frontal? no: lisa."""
    pf = Q.perfiles_canales(M.G, hop_h=Q.perfiles_canales.__defaults__[0] if False else 28.0)
    ytop = M.R_O + M.HOP_H            # la tapa se asienta sobre el borde superior de la tolva (v7.1)
    # contorno exterior del extremo superior de la tolva: +-14 en x ; z -3 .. 10,1
    w = HOP_HALF + 2.0 + 0.25 + COV_W        # v9: sigue al semiancho de la tolva (v8: 14 = 12 + 2)
    z0, z1 = -3.0 - 0.25 - COV_W, Q.H_RING + 6.0 + 0.25 + COV_W
    c = caja(-w, w, ytop - CAP_SKIRT, ytop + CAP_T, z0, z1)
    c = c.cut(caja(-w + COV_W, w - COV_W, ytop - CAP_SKIRT - 0.1, ytop, z0 + COV_W, z1 - COV_W))
    return c

# ---------------- base, patas, bahia ----------------
def base7():
    b = caja(-BASE_HALF, BASE_HALF, -BASE_HALF, BASE_HALF, -BASE_T, 0.0)
    b = b.edges("|Z").fillet(BASE_R)
    # agujeros de zapatas
    for az in M.AZ:
        loc, zc, _ = M.loc_mod(az)
        for (bx, bz) in ZAP_BOLTS:
            pt = cq.Vector(bx, -zc, bz)                       # (x local, y local = -zc, z local)
            w = pt_world(az, bx, bz)
            b = b.cut(cyl(M3_PASA / 2, -BASE_T - 1, 1, w[0], w[1]))
        # cable: ventana bajo la zapata
        w1 = pt_world(az, 40.0 + DXF, -12.0)
        b = b.cut(caja(w1[0] - 8, w1[0] + 8, w1[1] - 8, w1[1] + 8, -BASE_T - 1, 1))
    # tambor: 3 tornillos
    for a in (45.0, 135.0, 225.0):
        x, y = 38.0 * math.cos(math.radians(a)), 38.0 * math.sin(math.radians(a))
        b = b.cut(cyl(M3_PASA / 2, -BASE_T - 1, 1, x, y))
    # paso de cables del mezclador (RB, SG90, anillos G_out) bajo el tambor
    b = b.cut(cq.Workplane("XY").workplane(offset=-BASE_T - 1).center(-12.0, -8.0).slot2D(26.0, 10.0, 0).extrude(BASE_T + 2))
    # cuna SG90 (2 tornillos) y abrazaderas RB (4)
    for (x, y) in cuna_tornillos() + abraz_tornillos():
        b = b.cut(cyl(M3_PASA / 2, -BASE_T - 1, 1, x, y))
    # patas de esquina: 4 tornillos
    for sx in (-1, 1):
        for sy in (-1, 1):
            b = b.cut(cyl(M3_PASA / 2, -BASE_T - 1, 1, sx * FOOT_C, sy * FOOT_C))
    # hueco de la sonda del cable del tambor y marcas de nivelacion no modeladas
    # bolsillo del SG90 (como en v6)
    cx0 = V.XS - V.SG_SHAFT_END
    h = P.v("hol_servo")
    b = b.cut(caja(cx0 - h / 2, cx0 + V.SG_L + h / 2, V.YS - (V.SG_W + h) / 2, V.YS + (V.SG_W + h) / 2, V.Z0S - 0.3, 0.1))
    return b

def pt_world(az, x, z):
    """Punto de la zapata (x local, z local) en coordenadas del mundo XY."""
    a = math.radians(az)
    r = (math.cos(a), math.sin(a)); t = (-math.sin(a), math.cos(a))
    px = M.RM * r[0] + x * r[0] - z * t[0]
    py = M.RM * r[1] + x * r[1] - z * t[1]
    return (px, py)

def patas():
    res = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * FOOT_C, sy * FOOT_C
            p = cyl(PIE_D / 2, -BASE_T - FEET_H, -BASE_T, cx, cy)
            p = p.cut(cyl(M3_PASA / 2, -BASE_T - FEET_H - 1, -BASE_T + 1, cx, cy))
            p = p.cut(hexnut_z(cx, cy, -BASE_T - NUT_T, -BASE_T + 0.01))        # trampa de tuerca en la cara superior de la pata (la base la cubre)
            p = p.cut(cyl(M3_ROSCA / 2, -BASE_T - FEET_H - 0.1, -BASE_T - FEET_H + 8.0, cx + 8.0, cy))   # rosca para la cubierta inferior
            res.append(p)
    return res

def hexnut_z(x, y, z0, z1):
    af = NUT_AF + 0.2; R = af / math.sqrt(3.0)
    pts = [(x + R * math.cos(math.radians(60 * k)), y + R * math.sin(math.radians(60 * k))) for k in range(6)]
    return cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)

def cubierta_inferior():
    c = caja(-BASE_HALF, BASE_HALF, -BASE_HALF, BASE_HALF, -BASE_T - FEET_H - COVER_T, -BASE_T - FEET_H)
    c = c.edges("|Z").fillet(BASE_R)
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = c.cut(cyl(M3_PASA / 2, -BASE_T - FEET_H - COVER_T - 1, -BASE_T - FEET_H + 1, sx * FOOT_C + (8.0 if sx > 0 else 8.0), sy * FOOT_C))
    return c

_ELEC = {}
def electronica():
    """Envolventes bajo la base (valores tipicos, SIN CONFIRMAR). Colocacion automatica esquivando tuercas, patas y orificios de la base."""
    if _ELEC:
        return {k: caja(*v) for k, v in _ELEC.items()}
    from shapely.geometry import Point, box as sbox
    obst = []
    for az in M.AZ:
        for (bx, bz) in ZAP_BOLTS:
            x, y = pt_world(az, bx, bz); obst.append(Point(x, y).buffer(6.0))
        x, y = pt_world(az, 40.0 + DXF, -12.0); obst.append(sbox(x - 12, y - 12, x + 12, y + 12))
    for a in (45.0, 135.0, 225.0): obst.append(Point(38.0 * math.cos(math.radians(a)), 38.0 * math.sin(math.radians(a))).buffer(6.0))
    for (x, y) in abraz_tornillos() + cuna_tornillos(): obst.append(Point(x, y).buffer(6.0))
    obst.append(sbox(-24, -18, 2, 2))      # paso de cables del mezclador
    for sx in (-1, 1):
        for sy in (-1, 1): obst.append(Point(sx * FOOT_C, sy * FOOT_C).buffer(PIE_D / 2 + 2))
    from shapely.ops import unary_union
    O = unary_union(obst)
    tam = [("esp32", 55, 28, 13), ("uln_R", 35, 31, 12), ("uln_G", 35, 31, 12), ("uln_B", 35, 31, 12), ("puenteH", 25, 25, 12), ("regulador", 40, 20, 12)]
    placed = []
    z0 = -BASE_T - 1.0
    for (n, dx, dy, dz) in tam:
        ok = False
        for r in range(0, 120, 4):
            for ang in range(0, 360, 10):
                cx, cy = r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang))
                b = sbox(cx - dx / 2 - 3, cy - dy / 2 - 3, cx + dx / 2 + 3, cy + dy / 2 + 3)
                if abs(cx) + dx / 2 > BASE_HALF - 8 or abs(cy) + dy / 2 > BASE_HALF - 8: continue
                if b.intersects(O): continue
                _ELEC[n] = (cx - dx / 2, cx + dx / 2, cy - dy / 2, cy + dy / 2, z0 - dz, z0)
                O = unary_union([O, b]); ok = True; break
            if ok: break
        if not ok: raise RuntimeError("no cabe " + n)
    return {k: caja(*v) for k, v in _ELEC.items()}

# ---------------- mezclador: tambor, abrazaderas, cuna del SG90 ----------------
def tambor():
    ro, ri = DR_OD / 2, DR_ID / 2
    t = cyl(ro, 0.0, DR_TOP).cut(cyl(ri, -0.1, DR_TOP + 0.1))
    t = t.union(cyl(ri + 0.1, LEDGE_Z0, LEDGE_Z1).cut(cyl(21.0, LEDGE_Z0 - 0.1, LEDGE_Z1 + 0.1)))      # repisa de apoyo del vaso
    for a in (45.0, 135.0, 225.0):                                                                      # orejas de fijacion a la base
        x, y = 38.0 * math.cos(math.radians(a)), 38.0 * math.sin(math.radians(a))
        t = t.union(cq.Workplane("XY").workplane(offset=0).moveTo(0, 0).polyline([(ro * 0.8 * math.cos(math.radians(a - 12)), ro * 0.8 * math.sin(math.radians(a - 12))), (x + 6 * math.cos(math.radians(a - 90)), y + 6 * math.sin(math.radians(a - 90))), (x - 6 * math.cos(math.radians(a - 90)), y - 6 * math.sin(math.radians(a - 90))), (ro * 0.8 * math.cos(math.radians(a + 12)), ro * 0.8 * math.sin(math.radians(a + 12)))]).close().extrude(5.0))
        t = t.cut(cyl(M3_PASA / 2, -1, 6, x, y))
    # ventanas: trasera (motor), frontal (vaso final), lateral de la placa de la compuerta y acceso a limpieza lateral
    t = t.cut(caja(-11.5, 11.5, 0.0, ro + 1, -0.1, 24.5))
    t = t.cut(caja(-20.0, 20.0, -ro - 1, 0.0, -0.1, LEDGE_Z0 + 0.0))
    t = t.cut(caja(0.0, ro + 1, V.OUT_XY[1] - 8.0, V.OUT_XY[1] + 8.0, V.PL_Z0 - 0.3, V.PL_Z1 + 0.3))
    # repisa no debe cerrar la ventana frontal ni la trasera
    t = t.cut(caja(-20.0, 20.0, -ro - 1, -10.0, LEDGE_Z0 - 0.1, LEDGE_Z1 + 0.1))
    t = t.cut(caja(-11.5, 11.5, 10.0, ro + 1, LEDGE_Z0 - 0.1, LEDGE_Z1 + 0.1))
    return t

def abraz_tornillos():
    res = []
    for yc in (36.0, 48.0):
        for sx in (-1, 1):
            res.append((sx * 21.0, yc))
    return res

def abrazaderas():
    res = []
    ew = P.v("rb_espesor_dib") + 0.25; eh = P.v("rb_ancho_dib") + 0.25
    for yc in (36.0, 48.0):
        b = caja(-ew / 2 - 3.0, ew / 2 + 3.0, yc - 4.0, yc + 4.0, 0.0, eh + 3.0).cut(caja(-ew / 2, ew / 2, yc - 4.1, yc + 4.1, -0.1, eh))
        b = b.union(caja(-ew / 2 - 3.0 - 9.0, ew / 2 + 3.0 + 9.0, yc - 4.0, yc + 4.0, 0.0, 4.0)).cut(caja(-ew / 2, ew / 2, yc - 4.1, yc + 4.1, -0.1, eh))
        for sx in (-1, 1):
            b = b.cut(cyl(M3_PASA / 2, -1, 5, sx * 21.0, yc))
        res.append(b)
    return res

def cuna_tornillos():
    cxm = (V.XS - V.SG_SHAFT_END) + V.SG_L / 2.0
    return [(cxm - 12.0, V.YS - V.SG_W / 2 - 4.5), (cxm + 12.0, V.YS - V.SG_W / 2 - 4.5)]

def cuna7():
    cx0 = V.XS - V.SG_SHAFT_END
    cxm = cx0 + V.SG_L / 2.0
    h = P.v("hol_servo")
    hy = V.SG_W / 2 + 8.5
    b = caja(cxm - P.v("sg_orejas_l") / 2 - 2.0, cxm + P.v("sg_orejas_l") / 2 + 2.0, V.YS - hy, V.YS + hy, 0.0, V.Z0S + 14.9 - 0.1)
    b = b.cut(caja(cx0 - h / 2, cx0 + V.SG_L + h / 2, V.YS - (V.SG_W + h) / 2, V.YS + (V.SG_W + h) / 2, -1.0, V.Z0S + 30))
    for (x, y) in cuna_tornillos():
        b = b.cut(cyl(M3_PASA / 2, -1, 5, x, y))
    return b

def placa7(u=0.0):
    ox, oy = V.OUT_XY
    p = caja(-17.0, V.XS + 9.0, oy - V.PL_W / 2, oy + V.PL_W / 2, V.PL_Z0, V.PL_Z1)
    p = p.cut(cyl(P.v("gate_orificio_D") / 2, V.PL_Z0 - 1, V.PL_Z1 + 1, -V.CARRERA, oy))
    slot = cq.Workplane("XY").workplane(offset=V.PL_Z0 - 1).center(V.XS - V.CARRERA / 2, -18.76).slot2D(5.0, V.SLOT_W, 90).extrude(V.PL_T + 2)
    p = p.cut(slot)
    p = p.cut(caja(V.XS - 12.0, V.XS + 12.0, oy - V.PL_W / 2 - 1, V.YS + 3.5 + 1.5, V.PL_Z0 - 1, V.PL_Z1 + 1))
    return p.translate((u, 0, 0))

# ---------------- ensamble ----------------

# ---------------- v8.1: alojamiento a presion del 28BYJ-48 (collar en C detras de la placa trasera) ----------------
# Antes el motor solo se ubicaba por el resalte (agujero D 9,25, holgura movil) y 2 tornillos M3 en las orejas: el cuerpo quedaba
# colgando. Ahora un collar abraza el cuerpo D 28 con el ajuste a presion validado en las probetas (+0,075 en diametro),
# con muescas para las orejas y una ranura para la caja del conector. Cotas de la ficha (params_v2): cuerpo D 28 x 19,
# eje a 8 mm del centro del cuerpo, orejas a +-17,5 (R 3,5), conector 14,6 de ancho hasta 17 mm del centro.
BYJ_CX = P.v("byj_eje_desfase")              # centro del cuerpo respecto al eje (x local)
BYJ_ID = P.v("byj_D_cuerpo") + HOL_PRESS     # 28,075
COLLAR_W = 2.4                               # pared (3 perimetros de 0,45 + margen)
COLLAR_H = 10.0                              # profundidad de abrazado (el cuerpo mide 19)
OREJA_T = 1.5                                # muesca para la oreja (oreja real ~1 mm; sin cota en la ficha)
_carcasa7_base = carcasa7
def carcasa7():
    c = _carcasa7_base()
    z0, z1 = -M.BACK_E - COLLAR_H, -M.BACK_E + 0.01
    ro = BYJ_ID / 2 + COLLAR_W
    col = cyl(ro, z0, z1, BYJ_CX, 0.0).cut(cyl(BYJ_ID / 2, z0 - 0.1, z1 + 0.1, BYJ_CX, 0.0))
    # v11: ranuras de las orejas en TODA la altura del collar (v10: solo 1,5 mm -> las orejas chocaban con la pared al presionar el motor).
    # Ancho 8,6 (oreja 7,0 + arandela M3 de 7 mm + holgura), desde y = 12 (dentro del hueco del cuerpo) hasta fuera del collar.
    for s_ in (-1, 1):
        col = col.cut(caja(BYJ_CX - 4.3, BYJ_CX + 4.3, min(s_ * 12.0, s_ * 24.0), max(s_ * 12.0, s_ * 24.0), z0 - 0.1, z1 + 0.1))
    # ranura para la caja del conector (lado +x, toda la altura del collar)
    w = P.v("byj_conector_ancho") + 0.4
    col = col.cut(caja(BYJ_CX + 9.0, BYJ_CX + ro + 1.0, -w / 2, w / 2, z0 - 0.1, z1 + 0.1))
    # chaflan de entrada (0,6 x 45) en el borde libre del collar para que el cuerpo entre centrado al presionar
    ch = cq.Workplane("XY").workplane(offset=z0 - 0.01).center(BYJ_CX, 0).circle(BYJ_ID / 2 + 0.6).workplane(offset=0.61).circle(BYJ_ID / 2).loft()
    col = col.cut(ch)
    col = col.rotate((0, 0, 0), (0, 0, 1), M.MOTOR_ROT)      # v12: el collar sigue al motor
    return c.union(col)

# ================= v9.1: base ajustada a la huella (en vez de una lamina cuadrada de 280) =================
# La base y la cubierta inferior siguen el casco convexo de las tres zapatas mas el mezclador, con un margen; las patas se eligen
# automaticamente (4, lo mas separadas posible) esquivando tornillos, ventanas y el bolsillo del SG90.
from shapely.geometry import Point as _Pt, MultiPoint as _MP, box as _sbox
from shapely.ops import unary_union as _uu
BASE_MARGEN = float(os.environ.get("BASE_MARGEN", "12.0"))     # margen entre la zapata y el borde de la lamina
R_MEZCLADOR = 62.0                                              # circulo que cubre tambor, SG90, RB04M022 y copa
_CACHE = {}

def _obstaculos_bajo_base():
    """Puntos (radio de exclusion) y cajas bajo la base que una pata no puede tapar."""
    pts, cajas = [], []
    for az in M.AZ:
        for (bx, bz) in ZAP_BOLTS: pts.append((pt_world(az, bx, bz), 4.0))
        x, y = pt_world(az, 40.0 + DXF, -12.0); cajas.append(_sbox(x - 8, y - 8, x + 8, y + 8))
    for a in (45.0, 135.0, 225.0): pts.append(((38.0 * math.cos(math.radians(a)), 38.0 * math.sin(math.radians(a))), 4.0))
    for (x, y) in cuna_tornillos() + abraz_tornillos(): pts.append(((x, y), 4.0))
    cajas.append(_sbox(-25, -13, 1, 3))                           # paso de cables del mezclador (slot 26 x 10 en (-12, -8))
    cx0 = V.XS - V.SG_SHAFT_END; h = P.v("hol_servo")
    cajas.append(_sbox(cx0 - h / 2, V.YS - (V.SG_W + h) / 2, cx0 + V.SG_L + h / 2, V.YS + (V.SG_W + h) / 2))   # bolsillo del SG90
    return pts, cajas

def contorno_base():
    """Poligono (shapely) de la base: casco convexo de las zapatas y del mezclador + margen (esquinas redondeadas con radio = margen)."""
    if "outline" in _CACHE: return _CACHE["outline"]
    pts = []
    for az in M.AZ:
        for x in (ZAP_X0, ZAP_X1):
            for z in (ZAP_Z0, ZAP_Z1): pts.append(pt_world(az, x, z))
    hull = _uu([_MP(pts).convex_hull, _Pt(0, 0).buffer(R_MEZCLADOR)]).convex_hull
    _CACHE["outline"] = hull.buffer(BASE_MARGEN, resolution=12).simplify(0.05)
    return _CACHE["outline"]

def patas_pos():
    """v9.1: TRIPODE. Una pata bajo el extremo exterior de cada zapata: la pata se atornilla con el propio tornillo de la zapata (la tuerca
    queda en la trampa hexagonal de la cara superior de la pata). Por modulo se elige el tornillo exterior (x maximo) mas metido en el contorno."""
    if "legs" in _CACHE: return _CACHE["legs"]
    out = contorno_base()
    xs = max(bx for (bx, bz) in ZAP_BOLTS)
    ch = []
    for az in M.AZ:
        c = [pt_world(az, bx, bz) for (bx, bz) in ZAP_BOLTS if bx == xs]
        ch.append(max(c, key=lambda q: out.exterior.distance(_Pt(q))))
    for q in ch:
        if out.exterior.distance(_Pt(q)) < PIE_D / 2 + 1.0: raise RuntimeError("pata fuera del contorno: %s" % (q,))
    _CACHE["legs"] = ch
    return ch

def pata_tornillo(c):
    d = math.hypot(*c) or 1.0
    return (c[0] - 8.0 * c[0] / d, c[1] - 8.0 * c[1] / d)

def _extruir_contorno(z0, z1):
    co = list(contorno_base().exterior.coords)[:-1]
    return cq.Workplane("XY").workplane(offset=z0).polyline(co).close().extrude(z1 - z0)

def base7():
    b = _extruir_contorno(-BASE_T, 0.0)
    for az in M.AZ:
        loc, zc, _ = M.loc_mod(az)
        for (bx, bz) in ZAP_BOLTS:
            w = pt_world(az, bx, bz)
            b = b.cut(cyl(M3_PASA / 2, -BASE_T - 1, 1, w[0], w[1]))
        w1 = pt_world(az, 40.0 + DXF, -12.0)
        b = b.cut(caja(w1[0] - 8, w1[0] + 8, w1[1] - 8, w1[1] + 8, -BASE_T - 1, 1))
    for a in (45.0, 135.0, 225.0):
        x, y = 38.0 * math.cos(math.radians(a)), 38.0 * math.sin(math.radians(a))
        b = b.cut(cyl(M3_PASA / 2, -BASE_T - 1, 1, x, y))
    b = b.cut(cq.Workplane("XY").workplane(offset=-BASE_T - 1).center(-12.0, -8.0).slot2D(26.0, 10.0, 0).extrude(BASE_T + 2))
    for (x, y) in cuna_tornillos() + abraz_tornillos():
        b = b.cut(cyl(M3_PASA / 2, -BASE_T - 1, 1, x, y))
    cx0 = V.XS - V.SG_SHAFT_END
    h = P.v("hol_servo")
    b = b.cut(caja(cx0 - h / 2, cx0 + V.SG_L + h / 2, V.YS - (V.SG_W + h) / 2, V.YS + (V.SG_W + h) / 2, V.Z0S - 0.3, 0.1))
    return b

def patas():
    res = []
    for c in patas_pos():
        cx, cy = c
        p = cyl(PIE_D / 2, -BASE_T - FEET_H, -BASE_T, cx, cy)
        p = p.cut(cyl(M3_PASA / 2, -BASE_T - FEET_H - 1, -BASE_T + 1, cx, cy))
        p = p.cut(hexnut_z(cx, cy, -BASE_T - NUT_T, -BASE_T + 0.01))
        sx_, sy_ = pata_tornillo(c)
        # v11: tornillo pasante desde la cubierta inferior a traves de toda la pata; tuerca hexagonal en la cara superior (la base la cubre)
        p = p.cut(cyl(M3_PASA / 2, -BASE_T - FEET_H - 0.1, -BASE_T + 0.1, sx_, sy_))
        p = p.cut(hexnut_z(sx_, sy_, -BASE_T - NUT_T - 0.2, -BASE_T + 0.01))
        res.append(p)
    return res

def cubierta_inferior():
    c = _extruir_contorno(-BASE_T - FEET_H - COVER_T, -BASE_T - FEET_H)
    for p in patas_pos():
        sx_, sy_ = pata_tornillo(p)
        c = c.cut(cyl(M3_PASA / 2, -BASE_T - FEET_H - COVER_T - 1, -BASE_T - FEET_H + 1, sx_, sy_))
    return c

def electronica():
    """Envolventes bajo la base (valores tipicos, SIN CONFIRMAR) colocadas dentro del contorno, esquivando tuercas, patas y orificios."""
    if _ELEC:
        return {k: caja(*v) for k, v in _ELEC.items()}
    obst = []
    for az in M.AZ:
        for (bx, bz) in ZAP_BOLTS:
            x, y = pt_world(az, bx, bz); obst.append(_Pt(x, y).buffer(3.6))                 # tuerca hexagonal 6,4 de ancho + punta del tornillo
        x, y = pt_world(az, 40.0 + DXF, -12.0); obst.append(_sbox(x - 8, y - 8, x + 8, y + 8))   # ventana de cables de la zapata (16 x 16)
    for a in (45.0, 135.0, 225.0): obst.append(_Pt(38.0 * math.cos(math.radians(a)), 38.0 * math.sin(math.radians(a))).buffer(3.6))
    for (x, y) in abraz_tornillos() + cuna_tornillos(): obst.append(_Pt(x, y).buffer(3.6))
    obst.append(_sbox(-25, -13, 1, 3))                                                     # paso de cables del mezclador (26 x 10)
    cx0 = V.XS - V.SG_SHAFT_END; h = P.v("hol_servo")
    obst.append(_sbox(cx0 - h / 2, V.YS - (V.SG_W + h) / 2, cx0 + V.SG_L + h / 2, V.YS + (V.SG_W + h) / 2))   # bolsillo del SG90
    for c in patas_pos(): obst.append(_Pt(c[0], c[1]).buffer(PIE_D / 2 + 1.0))
    O = _uu(obst)
    zona = contorno_base().buffer(-6.0)
    MG = 1.5                                                                               # separacion entre placas
    # orden: primero las placas de lado menor mas grande (ULN2003 35 x 31), despues las alargadas, que caben en los huecos que quedan
    tam = [("uln_R", 35, 31, 12), ("uln_G", 35, 31, 12), ("uln_B", 35, 31, 12), ("esp32", 55, 28, 13), ("regulador", 40, 20, 12), ("puenteH", 25, 25, 12)]
    z0 = -BASE_T - 1.0
    bx0, by0, bx1, by1 = zona.bounds
    for (n, dx, dy, dz) in tam:
        mejor = None
        # rejilla de 2 mm, las dos orientaciones (la placa se puede girar 90 grados); gana la posicion mas pegada a lo ya ocupado (empaquetado)
        for (ax, ay) in ((dx, dy), (dy, dx)):
            cx = bx0 + ax / 2 + MG
            while cx <= bx1 - ax / 2 - MG:
                cy = by0 + ay / 2 + MG
                while cy <= by1 - ay / 2 - MG:
                    b = _sbox(cx - ax / 2 - MG, cy - ay / 2 - MG, cx + ax / 2 + MG, cy + ay / 2 + MG)
                    if zona.contains(b) and not b.intersects(O):
                        d = b.distance(O) + 0.02 * math.hypot(cx, cy)
                        if mejor is None or d < mejor[0]: mejor = (d, cx, cy, ax, ay, b)
                    cy += 2.0
                cx += 2.0
        if mejor is None: raise RuntimeError("no cabe " + n)
        _, cx, cy, ax, ay, b = mejor
        _ELEC[n] = (cx - ax / 2, cx + ax / 2, cy - ay / 2, cy + ay / 2, z0 - dz, z0)
        O = _uu([O, b])
    return {k: caja(*v) for k, v in _ELEC.items()}

def construir7(u=0.0, phi=-V.PHI, con_electronica=True):
    ps = {}
    import modular_v11 as _MV                      # v11: carcasa partida en placa trasera + aro
    _placa, _aro = _MV.partir_carcasa(carcasa7())
    for i, az in enumerate(M.AZ):
        loc, zc, drop = M.loc_mod(az)
        col = "RGB"[i]
        ps["carcasa_placa_" + col] = _placa.val().moved(loc)
        ps["carcasa_aro_" + col] = _aro.val().moved(loc)
        for nombre, f in (("tapa", M.tapa), ("rueda", M.rueda), ("motor28byj", M.motor_28byj), ("ky003", M.ky003), ("iman", M.iman),
                          ("canaleta", M.canaleta), ("poste", poste7), ("cubierta_trasera", cubierta_trasera), ("tapa_tolva", tapa_tolva)):
            ps["%s_%s" % (nombre, col)] = f().val().moved(loc)
    ps["base"] = base7().val()
    for k, p in enumerate(patas()): ps["pata_%d" % (k + 1)] = p.val()
    ps["cubierta_inferior"] = cubierta_inferior().val()
    if con_electronica:
        for k, s in electronica().items(): ps["elec_" + k] = s.val()
    ps["vaso_mezclador"] = V.vaso6().val()
    ps["tapa_mezclador"] = V.tapa6().val()      # v11: la canaleta ya no entra al embudo (queda 0,3 mm sobre el borde y se atornilla a los pilares)
    ps["paleta"] = M.paleta().val()
    ps["motor_RB04M022"] = M.motor_rb().val()
    ps["vaso_final"] = M.vaso_final().val()
    ps["tambor"] = tambor().val()
    for k, a in enumerate(abrazaderas()): ps["abrazadera_RB_%d" % (k + 1)] = a.val()
    ps["compuerta_placa"] = placa7(u).val()
    cuerpo, brazo, pin = V.servo_y_brazo(phi)
    ps["sg90_cuerpo"] = cuerpo.val(); ps["sg90_brazo"] = brazo.val(); ps["pasador"] = pin.val()
    ps["sg90_cuna"] = cuna7().val()
    for k, a in zip("RGB", V.anillos_Gout()): ps["anillo_Gout_" + k] = a.val()
    return ps

if __name__ == "__main__":
    ps = construir7()
    print("n piezas", len(ps), "alto sobre la base", round(max(s.BoundingBox().zmax for s in ps.values()), 1))
    ch = V.choques(ps, {("sg90_brazo", "pasador")})
    print(ch)
