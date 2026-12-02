# -*- coding: utf-8 -*-
"""v11: acceso en sitio a los tornillos M3 pasantes (cilindro de herramienta Ø8 x 35 mm desde la cara superior de la cabeza hacia afuera).
Modulo R (los tres son identicos por simetria 3-fold). Cada fila: nombre, punto de inicio local, direccion, piezas que se ignoran (las que la propia union atraviesa)."""
import os, sys, json, math
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maquina_v8 as W
M, Q, V = W.M, W.Q, W.V
ps = W.construir7(con_electronica=False)
loc, zc_loc, _ = M.loc_mod(M.AZ[0])
run = M.RM - M.PORT_R; yend = M.duct_start_y() - run * math.tan(math.radians(M.ALFA))
zc = Q.H_RING / 2.0
L = float(os.environ.get("LONG", "35")); RT = float(os.environ.get("RT", "4.0"))
F = []
for k, (x, y) in enumerate(Q.lug_pos(M.G)):
    F.append(("tapa-carcasa_%d" % k, (x, y, Q.H_RING + 3.0 + 0.5 + 1.8), (0, 0, 1)))
for s in (-1, 1):
    F.append(("oreja_motor_%+d" % s, (8.0 * math.cos(math.radians(M.MOTOR_ROT)) - s * 17.5 * math.sin(math.radians(M.MOTOR_ROT)), 8.0 * math.sin(math.radians(M.MOTOR_ROT)) + s * 17.5 * math.cos(math.radians(M.MOTOR_ROT)), -M.BACK_E - 1.0 - 0.5 - 1.8), (0, 0, -1)))
for k, (bx, by) in enumerate(W.BOSS):
    F.append(("cubierta_boss_%d" % k, (bx, by, W.COV_Z0), (0, 0, -1)))          # cabeza en el cajeado del fondo: la herramienta sale por fuera de la cubierta
for s in (-1, 1):
    F.append(("canaleta-orejeta_%+d" % s, (s * M.EAR_X, M.y_tab_hole(), M.SLV_EAR_Z0 - 0.5 - 1.8), (0, 0, -1)))
for s in (-1, 1):
    F.append(("canaleta-pilar_%+d" % s, (-run + M.PIL_D, yend + M.FLANGE_T + 0.5 + 1.8, zc + s * M.PIL_D), (0, 1, 0)))
out = {}
EXC = tuple(os.environ.get("EXC", "").split(",")) if os.environ.get("EXC") else ()
loc_ps = {n: p for n, p in ps.items() if not n.startswith(("elec_",) + EXC)}
for nom, p0, d in F:
    s = cq.Solid.makeCylinder(RT, L, cq.Vector(*p0), cq.Vector(*d)).moved(loc)
    off = []
    bb = s.BoundingBox()
    for pn, p in loc_ps.items():
        b = p.BoundingBox()
        if b.xmax < bb.xmin or bb.xmax < b.xmin or b.ymax < bb.ymin or bb.ymax < b.ymin or b.zmax < bb.zmin or bb.zmax < b.zmin: continue
        v = s.intersect(p).Volume()
        if v > 0.5: off.append((pn, round(v, 1)))
    out[nom] = off
    print(nom, "OBSTRUIDO por" if off else "libre", off)
json.dump(out, open("resultado_acceso_v11.json", "w"), indent=1)
