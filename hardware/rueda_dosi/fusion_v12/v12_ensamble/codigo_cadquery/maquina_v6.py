# -*- coding: utf-8 -*-
"""
MAQUINA v6 = v5 + soportes, compuerta de salida con recorrido, alojamientos de sensores de paso (G_in por canal, G_out por puerto),
embudo de union canaleta-puerto y barridos. Sigue siendo CadQuery (no Fusion). Sin STL de maquina final.
Marco local de modulo: Z eje rueda, +Y arriba, +X radial hacia afuera (igual que v5).
"""
import math, os, sys, json
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import maquina_v5 as M
import probetas_v2 as Q
P = M.P

# ---- ajustes sobre v5 ----
M.Z_FONDO = 30.0                     # sube el vaso mezclador: 6 mm bajo el fondo para la guia de la compuerta
BASE_HALF = 135.0
HOL_MOV = P.v("hol_movil")
# parametros nuevos
BEAM_D = 3.2                         # agujero para LED/fototransistor de 3 mm (+0,2)
GIN_Y = (-(M.R_O + 8.0), -(M.R_O + 18.0))     # dos haces por canal, separados 10 mm
FOOT_X0, FOOT_X1 = 28.0, 40.0
FOOT_Y0, FOOT_Y1 = -56.0, -44.0
FOOT_Z0, FOOT_Z1 = -3.0, Q.H_RING + 2 * 3.0  # -3 .. 13.1
MORT_X, MORT_Z = 10.2, 5.2           # mortaja del poste
TEN_X, TEN_Z = MORT_X - HOL_MOV, MORT_Z - HOL_MOV
MORT_PROF = 10.0
ZAP_X0, ZAP_X1, ZAP_Z0, ZAP_Z1, ZAP_T = 20.0, 48.0, -30.0, 36.0, 4.0
# compuerta
OUT_XY = (0.0, -19.0)
PL_T, PL_W = 1.2, 14.0
LIP_Z0, LIP_Z1 = 22.5, 23.7
PL_Z0 = LIP_Z1 + 0.2                 # 23.9
PL_Z1 = PL_Z0 + PL_T                 # 25.1
CH_Z1 = PL_Z1 + 0.2                  # techo del canal 25.3
XS, YS = 34.0, -27.0                 # eje del SG90
R_H = P.v("gate_horn_R")
CARRERA = P.v("sg_carrera_salida")
PHI = math.asin(CARRERA / 2.0 / R_H)
PIN_D, SLOT_W = 2.0, 2.0 + 0.3
BODY_TOP = PL_Z1 + 0.4 + 0.0 - P.v("sg_horn_sobre_cuerpo") + 0.0   # cara inferior del brazo = PL_Z1+0,4
HORN_Z0 = PL_Z1 + 0.4
Z0S = BODY_TOP - 22.7
HORN_T = 1.5
SG_L, SG_W = P.v("sg_cuerpo_l"), P.v("sg_cuerpo_w")
SG_SHAFT_END = P.v("sg_eje_desde_extremo")

# ---------------- modulo: carcasa con pie, collar G_in y agujeros de haz ----------------
def carcasa6():
    c = M.carcasa()
    # collar del sensor de paso G_in: boss alrededor del conducto
    y0, y1 = -(M.R_O + 2.0), -(M.R_O + 22.0)
    c = c.union(Q.caja(-13.0, 13.0, y1, y0, -3.0, Q.H_RING))
    # se restituye el hueco del conducto y se cortan los dos haces (a lo largo de X, en z medio del aro)
    c = c.cut(Q.caja(-M.G["W_descarga"] / 2, M.G["W_descarga"] / 2, y1 - 0.1, y0 + 0.1, 0.0, Q.H_RING + 0.01))
    for yb in GIN_Y:
        c = c.cut(cq.Workplane("YZ").workplane(offset=-14.0).center(yb, Q.H_RING / 2.0).circle(BEAM_D / 2.0).extrude(28.0))
    # pie integral con pestana y mortaja para el poste
    c = c.union(Q.caja(FOOT_X0, FOOT_X1, FOOT_Y0, -40.0, -3.0, 0.0))                 # pestana sobre la placa trasera
    c = c.union(Q.caja(FOOT_X0, FOOT_X1, FOOT_Y0, FOOT_Y1, FOOT_Z0, FOOT_Z1))        # bloque del pie
    xm = 0.5 * (FOOT_X0 + FOOT_X1); zm = 0.5 * (FOOT_Z0 + FOOT_Z1)
    c = c.cut(Q.caja(xm - MORT_X / 2, xm + MORT_X / 2, FOOT_Y0 - 0.1, FOOT_Y0 + MORT_PROF, zm - MORT_Z / 2, zm + MORT_Z / 2))
    c = c.cut(cq.Workplane("YZ").workplane(offset=FOOT_X0 - 0.1).center(FOOT_Y0 + 5.0, zm).circle(P.v("d_M3_rosca") / 2).extrude(FOOT_X1 - FOOT_X0 + 0.2))
    return c

def poste6():
    """Poste en el plano del modulo desde la base hasta el pie, con zapata ancha y espiga; se imprime acostado."""
    _, zc, _ = M.loc_mod(90)
    xm = 0.5 * (FOOT_X0 + FOOT_X1); zm = 0.5 * (FOOT_Z0 + FOOT_Z1)
    yb = -zc                                                      # cara de la base
    p = Q.caja(FOOT_X0, FOOT_X1, yb, FOOT_Y0, FOOT_Z0, FOOT_Z1)
    p = p.union(Q.caja(ZAP_X0, ZAP_X1, yb, yb + ZAP_T, ZAP_Z0, ZAP_Z1))                  # zapata
    p = p.union(Q.caja(xm - TEN_X / 2, xm + TEN_X / 2, FOOT_Y0 - 1e-3, FOOT_Y0 + MORT_PROF - 0.2, zm - TEN_Z / 2, zm + TEN_Z / 2))   # espiga
    p = p.cut(cq.Workplane("YZ").workplane(offset=FOOT_X0 - 0.1).center(FOOT_Y0 + 5.0, zm).circle(P.v("d_M3_pasa") / 2).extrude(FOOT_X1 - FOOT_X0 + 0.2))
    return p

# ---------------- mezclador: vaso con guia de la compuerta, tapa con embudos, anillos G_out ----------------
def vaso6():
    v = M.vaso_mezclador()
    ox, oy = OUT_XY
    # pad/guia bajo el fondo
    pad = Q.caja(-18.0, 18.0, -30.0, -9.5, LIP_Z0, M.Z_FONDO - M.VASO_FONDO)
    v = v.union(pad)
    v = v.cut(Q.caja(-17.7, 18.5, oy - (PL_W + 0.6) / 2, oy + (PL_W + 0.6) / 2, LIP_Z1, CH_Z1))        # canal abierto hacia +X
    v = v.cut(Q.cyl(P.v("gate_orificio_D") / 2, LIP_Z0 - 1, M.Z_FONDO + 1, ox, oy))
    v = v.cut(Q.cyl(3.5, 0, M.Z_FONDO + 1))                                                          # paso del eje de la paleta
    return v

def tapa6():
    t = M.tapa_mezclador()
    z0 = M.Z_FONDO + M.VASO_H + M.TAPA_T
    zt = z0 + M.TUBO_PUERTO_H
    for az in M.PORT_AZ:
        x, y = M.PORT_R * math.cos(math.radians(az)), M.PORT_R * math.sin(math.radians(az))
        # embudo (revolucion) sobre el tubo del puerto: r interior 3,25 -> 8,0 ; exterior 5 -> 9,5 ; alto 6
        perf = [(3.25, zt), (5.0, zt), (9.5, zt + 6.0), (8.0, zt + 6.0)]
        f = cq.Workplane("XZ").polyline(perf).close().revolve(360, (0, 0, 0), (0, 1, 0)).translate((x, y, 0))
        t = t.union(f)
        # agujeros de los dos haces cruzados en la pared del tubo
        for zb, ang in ((z0 + 3.0, az), (z0 + 6.5, az + 90.0)):
            h = cq.Workplane("YZ").workplane(offset=-8.0).center(0, zb).circle(BEAM_D / 2).extrude(16.0).rotate((0, 0, 0), (0, 0, 1), ang).translate((x, y, 0))
            t = t.cut(h)
    # v11: pilares de fijacion de la canaleta (diagonales a los haces G_out); tornillo M3 pasante vertical desde la brida, tuerca cautiva en ranura lateral
    for az in M.PORT_AZ:
        loc, zc_, _ = M.loc_mod(az)
        run = M.RM - M.PORT_R
        for sg in (1, -1):
            lx, lz = -run + M.PIL_D, M.Q.H_RING / 2.0 + sg * M.PIL_D
            w = cq.Vector(lx, 0.0, lz).transform(loc.wrapped.Transformation()) if False else loc.toTuple()
            import OCP
            pt = cq.Vertex.makeVertex(lx, 0.0, lz).moved(loc).toTuple()
            px_, py_ = pt[0], pt[1]
            ztop = zt + M.CONE_TOP
            pil = Q.cyl(4.5, z0 - 0.1, ztop, px_, py_)
            pil = pil.cut(Q.cyl(M.D_M3 / 2.0, zt - 1.5, ztop + 0.1, px_, py_))
            ang = math.degrees(math.atan2(py_ - M.PORT_R * math.sin(math.radians(az)), px_ - M.PORT_R * math.cos(math.radians(az))))
            slot = cq.Workplane("XY").workplane(offset=zt + 1.0).rect(10.0, 5.8).extrude(2.6).translate((5.0, 0, 0)).rotate((0, 0, 0), (0, 0, 1), ang).translate((px_, py_, 0))
            pil = pil.cut(slot)
            t = t.union(pil)
    return t

def anillos_Gout():
    z0 = M.Z_FONDO + M.VASO_H + M.TAPA_T
    res = []
    for az in M.PORT_AZ:
        x, y = M.PORT_R * math.cos(math.radians(az)), M.PORT_R * math.sin(math.radians(az))
        r = Q.cyl(10.0, z0 + 1.0, z0 + 9.0).cut(Q.cyl(5.0 + P.v("hol_press") / 2, z0, z0 + 10.0))
        for zb, ang in ((z0 + 3.0, az), (z0 + 6.5, az + 90.0)):
            h = cq.Workplane("YZ").workplane(offset=-11.0).center(0, zb).circle(BEAM_D / 2).extrude(22.0).rotate((0, 0, 0), (0, 0, 1), ang)
            r = r.cut(h.translate((0, 0, 0)))
        res.append(r.translate((x, y, 0)))
    return res

# ---------------- compuerta ----------------
def placa(u=0.0):
    ox, oy = OUT_XY
    p = Q.caja(-17.0, 35.0, oy - PL_W / 2, oy + PL_W / 2, PL_Z0, PL_Z1)
    p = p.cut(Q.cyl(P.v("gate_orificio_D") / 2, PL_Z0 - 1, PL_Z1 + 1, -CARRERA, oy))               # hueco: queda bajo la salida al abrir (u = carrera)
    yp = YS + R_H * math.cos(PHI) * 1.0
    slot = cq.Workplane("XY").workplane(offset=PL_Z0 - 1).center(XS - CARRERA / 2, -18.76).slot2D(5.0, SLOT_W, 90).extrude(PL_T + 2)
    p = p.cut(slot)
    p = p.cut(Q.caja(22.0, 40.0, oy - PL_W / 2 - 1, YS + 3.5 + 1.5, PL_Z0 - 1, PL_Z1 + 1))     # escote: libra el eje y el cubo del brazo (r 3,5)
    return p.translate((u, 0, 0))

def servo_y_brazo(phi=-PHI):
    cx0 = XS - SG_SHAFT_END
    body = Q.caja(cx0, cx0 + SG_L, YS - SG_W / 2, YS + SG_W / 2, Z0S, BODY_TOP)
    cxm = cx0 + SG_L / 2.0
    ears = Q.caja(cxm - P.v("sg_orejas_l") / 2, cxm + P.v("sg_orejas_l") / 2, YS - SG_W / 2, YS + SG_W / 2, Z0S + 14.9, Z0S + 14.9 + P.v("sg_oreja_t"))
    eje = Q.cyl(2.4, BODY_TOP, Z0S + P.v("sg_altura_total") - 0.5, XS, YS)
    hub = Q.cyl(3.5, HORN_Z0, HORN_Z0 + HORN_T, XS, YS)
    L = R_H + 3.0
    arm = Q.caja(-2.25, 2.25, 0, L, HORN_Z0, HORN_Z0 + HORN_T).rotate((0, 0, 0), (0, 0, 1), -math.degrees(phi)).translate((XS, YS, 0))
    pin = Q.cyl(PIN_D / 2, PL_Z0 + 0.2, HORN_Z0 + HORN_T, XS + R_H * math.sin(phi), YS + R_H * math.cos(phi))
    return body.union(ears), eje.union(hub).union(arm), pin

def cuna_servo():
    cx0 = XS - SG_SHAFT_END
    cxm = cx0 + SG_L / 2.0
    h = P.v("hol_servo")
    b = Q.caja(cxm - P.v("sg_orejas_l") / 2 - 2.0, cxm + P.v("sg_orejas_l") / 2 + 2.0, YS - SG_W / 2 - 3.5, YS + SG_W / 2 + 3.5, 0.0, Z0S + 14.9 - 0.1)
    b = b.cut(Q.caja(cx0 - h / 2, cx0 + SG_L + h / 2, YS - (SG_W + h) / 2, YS + (SG_W + h) / 2, -1.0, Z0S + 30))
    return b

def base6():
    b = Q.caja(-BASE_HALF, BASE_HALF, -BASE_HALF, BASE_HALF, -M.BASE_T, 0.0)
    cx0 = XS - SG_SHAFT_END
    h = P.v("hol_servo")
    b = b.cut(Q.caja(cx0 - h / 2, cx0 + SG_L + h / 2, YS - (SG_W + h) / 2, YS + (SG_W + h) / 2, Z0S - 0.3, 0.1))
    return b

# ---------------- ensamble v6 ----------------
M.base = lambda: base6()
def construir6(u=0.0, phi=-PHI):
    M.sg90_y_compuerta = lambda: None
    ps = {}
    for i, az in enumerate(M.AZ):
        loc, zc, drop = M.loc_mod(az)
        col = "RGB"[i]
        for nombre, f in (("carcasa", carcasa6), ("tapa", M.tapa), ("rueda", M.rueda), ("motor28byj", M.motor_28byj), ("ky003", M.ky003), ("iman", M.iman), ("canaleta", M.canaleta), ("poste", poste6)):
            ps["%s_%s" % (nombre, col)] = f().val().moved(loc)
    ps["base"] = base6().val()
    ps["vaso_mezclador"] = vaso6().val()
    tm = tapa6().val()
    for k in 'RGB':                                                # muesca de entrada en el embudo para el extremo de cada canaleta
        tm = tm.cut(ps['canaleta_' + k])
    ps["tapa_mezclador"] = tm
    ps["paleta"] = M.paleta().val()
    ps["motor_RB04M022"] = M.motor_rb().val()
    ps["vaso_final"] = M.vaso_final().val()
    ps["compuerta_placa"] = placa(u).val()
    cuerpo, brazo, pin = servo_y_brazo(phi)
    ps["sg90_cuerpo"] = cuerpo.val(); ps["sg90_brazo"] = brazo.val(); ps["pasador"] = pin.val()
    ps["sg90_cuna"] = cuna_servo().val()
    for k, a in zip("RGB", anillos_Gout()):
        ps["anillo_Gout_" + k] = a.val()
    return ps

def choques(ps, ignorar=(), umbral=0.5):
    nom = list(ps); out = []
    for i in range(len(nom)):
        for j in range(i + 1, len(nom)):
            if (nom[i], nom[j]) in ignorar or (nom[j], nom[i]) in ignorar: continue
            a, b = ps[nom[i]], ps[nom[j]]
            ba, bb = a.BoundingBox(), b.BoundingBox()
            if ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin or ba.zmax < bb.zmin or bb.zmax < ba.zmin: continue
            v = a.intersect(b).Volume()
            if v > umbral: out.append((nom[i], nom[j], round(v, 1)))
    return out

if __name__ == "__main__":
    ps = construir6()
    print("alto", round(max(s.BoundingBox().zmax for s in ps.values()), 1), "PHI", round(math.degrees(PHI), 2), "Z0S", round(Z0S, 2))
    print(choques(ps))
