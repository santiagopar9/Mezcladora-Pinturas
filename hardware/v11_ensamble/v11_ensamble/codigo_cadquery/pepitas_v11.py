# -*- coding: utf-8 -*-
"""Recorrido de la pepita (esfera D 4,01) por tolva -> alveolo -> arco -> descarga -> canaleta -> boca del puerto, en el ensamble completo.
Es un barrido GEOMETRICO de una esfera por la linea central y por dos desplazamientos laterales/axiales; NO es una simulacion de caida, rebote o atasco."""
import os, sys, json, math
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maquina_v8 as W
M, Q, P = W.M, W.Q, W.P
D = P.v("pep_D_ext"); R = D / 2.0
ps = W.construir7()
PART = os.environ.get("PARTES", "ABC")
res = {"D_pepita": D, "pasos": 0, "choques": [], "min_holgura": 1e9, "min_holgura_en": None}
fijas = [n for n in ps if not n.startswith(("rueda", "portaiman", "iman", "elec", "pata", "base", "cubierta_inferior", "vaso_final", "compuerta", "sg90", "pasador", "abraz", "paleta", "motor_RB", "tambor", "anillo", "ky003", "motor28", "poste", "cubierta_trasera"))]
rueda0 = M.rueda().val()
def esfera(p, loc):
    return cq.Solid.makeSphere(R, cq.Vector(*p), cq.Vector(0, 0, 1), -90, 90, 360).moved(loc)
def prueba(nombre, puntos, loc, col, excluir_rueda=True, rueda=None):
    for p in puntos:
        s = esfera(p, loc)
        for n in fijas:
            if not n.endswith("_" + col) and not n.startswith(("tapa_mezclador", "vaso_mezclador")): continue
            bb, bs = ps[n].BoundingBox(), s.BoundingBox()
            if bb.xmax < bs.xmin - 3 or bs.xmax + 3 < bb.xmin or bb.ymax < bs.ymin - 3 or bs.ymax + 3 < bb.ymin or bb.zmax < bs.zmin - 3 or bs.zmax + 3 < bb.zmin: continue
            v = s.intersect(ps[n]).Volume(); res["pasos"] += 1
            if v > 1e-3: res["choques"].append([nombre, [round(c, 2) for c in p], n, round(v, 3)])
            else:
                d = s.distance(ps[n])
                if d < res["min_holgura"]: res["min_holgura"] = round(d, 3); res["min_holgura_en"] = [nombre, n, [round(c, 1) for c in p]]
        if rueda is not None:
            v = s.intersect(rueda).Volume()
            if v > 1e-3: res["choques"].append([nombre + "_rueda", [round(c, 2) for c in p], "rueda", round(v, 3)])
r_asiento = M.R_C - M.W_CAN / 2.0 + D / 2.0           # centro de la pepita asentada en el fondo del alveolo
zc = Q.GAP_AX + Q.FONDO + D / 2.0                      # apoyada contra el fondo ciego
zc_d = Q.H_RING / 2.0
                                  # linea central del conducto (canaleta) en z
res["r_asiento"] = round(r_asiento, 3); res["z_asiento"] = round(zc, 3)
def rot_a(s, ang):
    """v9 (25 alveolos, impar): gira la rueda para dejar un alveolo centrado en 'ang' (90 = carga, 270 = descarga)."""
    k = round((ang - M.PHI0) / M.PITCH)
    return s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), ang - (M.PHI0 + k * M.PITCH))
tolva_top = M.R_O + M.HOP_H - 2.0 - R - 0.3      # v11: la barra de union del aro ocupa los ultimos 2 mm del extremo de la tolva          # centro de la pepita mas alta posible: bajo la tapa (la tapa esta en R_O+HOP_H)
for az, col in zip(M.AZ, "RGB"):
    loc, zc_loc, _ = M.loc_mod(az)
    rue = rot_a(rueda0, 90.0).moved(loc)          # alveolo en la ventana de carga
    rue270 = rot_a(rueda0, 270.0).moved(loc)      # alveolo en la ventana de descarga
    for dz in ((0.0, -1.2, 1.2) if 'A' in PART else ()):                                           # variaciones axiales (la pepita puede apoyar en el fondo o contra la tapa)
        z = min(max(zc + dz, D / 2 + 0.05), Q.H_RING - D / 2 - 0.05)
        # A) caida por la tolva hasta el asiento del alveolo a 90 grados (la rueda SI se comprueba)
        pts = [(0.0, y, z) for y in [tolva_top - k * 2.0 for k in range(int((tolva_top - r_asiento) / 2.0) + 1)]] + [(0.0, r_asiento, z)]
        prueba("A_tolva_col%s_dz%.1f" % (col, dz), pts, loc, col, rueda=rue if dz == 0.0 else None)
        # B) arco de 90 a 270 grados por la izquierda (180) con la rueda girando: la pepita va dentro del alveolo, solo se comprueban las piezas fijas
        pts = [(r_asiento * math.cos(math.radians(a)), r_asiento * math.sin(math.radians(a)), z) for a in range(90, 271, 3)]
        if 'B' in PART:
            prueba("B_arco_col%s_dz%.1f" % (col, dz), pts, loc, col)
        pts = [(r_asiento * math.cos(math.radians(a)), r_asiento * math.sin(math.radians(a)), z) for a in range(90, -91, -3)]   # y por el otro lado (por si el giro es inverso)
        if 'B' in PART:
            prueba("B_arco_inv_col%s_dz%.1f" % (col, dz), [(x, y, zz) for (x, y, zz) in pts if y > -r_asiento + 1e-6 or True], loc, col)
    # C) descarga a 270 grados (v11): conducto vertical -> manguito de la canaleta (repisa) -> canaleta a 45 grados -> caida de 0,3 mm -> embudo -> tubo del puerto
    holg_x = M.G["W_descarga"] / 2.0 - R
    run = M.RM - M.PORT_R; drop = run * math.tan(math.radians(M.ALFA)); L = math.hypot(run, drop)
    ux, uy = -math.cos(math.radians(M.ALFA)), -math.sin(math.radians(M.ALFA))
    nx, ny = -uy, ux
    yb = M.duct_start_y()                                                  # inicio del ducto inclinado (bajo la repisa del manguito)
    zt_port = M.Z_FONDO + M.VASO_H + M.TAPA_T + M.TUBO_PUERTO_H
    y_tubo_ini = zt_port - zc_loc                                          # boca del tubo del puerto (y local)
    y_lid = (M.Z_FONDO + M.VASO_H + M.TAPA_T) - zc_loc                     # cara superior de la tapa del mezclador
    yend = yb - drop
    for dz in ((0.0, -1.0, 1.0) if 'C' in PART else ()):
        z = Q.H_RING / 2.0 + dz
        for e in (0.0, 1.0, -1.0):                                         # la pepita baja pegada a una pared del conducto (|e| <= 1,0 < 1,125)
            vert = [(e, -r_asiento - k * 2.0, z) for k in range(int((-yb - r_asiento) / 2.0) + 1)]
            P0 = (e, yb)
            P1 = (ux * 6.0, yb + uy * 6.0)
            codo = [(P0[0] + (P1[0] - P0[0]) * t / 12.0, P0[1] + (P1[1] - P0[1]) * t / 12.0, z) for t in range(13)]
            for lat in (0.0, 1.0, -1.0):
                tramo = [(ux * s_ + nx * lat * min(1.0, max(0.0, (s_ - 6.0) / 6.0)), yb + uy * s_ + ny * lat * min(1.0, max(0.0, (s_ - 6.0) / 6.0)), z) for s_ in [6.0 + k * 1.5 for k in range(int((L - 6.0) / 1.5) + 1)]]
                # caida vertical desde el extremo de la canaleta por el eje del embudo y el tubo del puerto (desvio radial <= 1,2 < 3,25 - 2,005)
                xf = -run
                cai = [(xf + dx, yy, Q.H_RING / 2.0 + dzz) for (dx, dzz) in ((0.0, 0.0), (1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)) for yy in [yend - 0.0 - k * 2.0 for k in range(int((yend - y_lid) / 2.0) + 1)]] if (lat == 0.0 and dz == 0.0 and e == 0.0) else []
                prueba("C_col%s_dz%.1f_e%.1f_lat%.1f" % (col, dz, e, lat), vert + codo + tramo + cai, loc, col, rueda=rue270 if (dz == 0.0 and e == 0.0 and lat == 0.0) else None)
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultado_pepitas_v11" + ("" if os.environ.get("PARTES","ABC")=="ABC" else "_"+os.environ["PARTES"]) + ".json"), "w"), indent=1)
print("ok", res["pasos"], "pruebas", len(res["choques"]), "choques", res["min_holgura"], res["min_holgura_en"])
for c in res["choques"][:12]: print(c)
