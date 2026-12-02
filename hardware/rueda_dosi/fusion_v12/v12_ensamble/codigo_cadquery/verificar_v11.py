# -*- coding: utf-8 -*-
"""Verificacion v7: interferencias, acceso de herramienta a cada tornillo, nuez/punta bajo la base, barridos de compuerta/rueda/paleta, STEP por pieza."""
import os, sys, json, math
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maquina_v8 as W
V, M, Q, P = W.V, W.M, W.Q, W.P
HERE = os.path.dirname(os.path.abspath(__file__))
res = {}
IGN = {("sg90_brazo", "pasador")}

def cil(p, d, r, L):
    return cq.Solid.makeCylinder(r, L, cq.Vector(*p), cq.Vector(*d))

ps = W.construir7()
res["n_piezas"] = len(ps)
res["alto_sobre_base"] = max(s.BoundingBox().zmax for s in ps.values())
res["alto_desde_suelo"] = res["alto_sobre_base"] + W.BASE_T + W.FEET_H + W.COVER_T
res["estatico"] = V.choques(ps, IGN)

# ---- acceso a tornillos (cilindro de herramienta Ø8, 35 mm sobre la cabeza) ----
acc = []   # (nombre, solido)
for az, col in zip(M.AZ, "RGB"):
    loc, zc, _ = M.loc_mod(az)
    yb = -zc
    f = []
    for (bx, bz) in W.BOLT_PIE: f.append(("pie_M3_%s_x%.0fz%.0f" % (col, bx, bz), (bx, W.FOOT_Y1 + 0.6, bz), (0, 1, 0)))
    for (lx, ly) in Q.lug_pos(M.G): f.append(("tapa_M3_%s_%.0f_%.0f" % (col, lx, ly), (lx, ly, Q.H_RING + 3.0 + 0.6), (0, 0, 1)))
    for (bx, by) in W.BOSS: f.append(("cubierta_M3_%s_%.0f_%.0f" % (col, bx, by), (bx, by, W.COV_Z0 - 0.6), (0, 0, -1)))
    for (hx, hy) in M.KY_HOLES: f.append(("ky003_M2_%s_%.0f_%.0f" % (col, hx, hy), (hx, hy, M.KY_COMP_Z - M.KY_BOARD["t"] - 0.6), (0, 0, -1)))
    for (bx, bz) in W.ZAP_BOLTS: f.append(("zapata_M3_%s_x%.0fz%.0f" % (col, bx, bz), (bx, yb + W.ZAP_T + 0.6, bz), (0, 1, 0)))
    for n, p, d in f:
        s = cil(p, d, 2.5 if n.startswith('ky003') else 4.0, 35.0).moved(loc)
        acc.append((n, s))
for k, (x, y) in enumerate([(38.0 * math.cos(math.radians(a)), 38.0 * math.sin(math.radians(a))) for a in (45.0, 135.0, 225.0)]):
    acc.append(("tambor_M3_%d" % k, cil((x, y, 5.6), (0, 0, 1), 4.0, 35.0)))
for k, (x, y) in enumerate(W.abraz_tornillos()):
    acc.append(("abrazadera_M3_%d" % k, cil((x, y, 4.6), (0, 0, 1), 4.0, 35.0)))
for k, (x, y) in enumerate(W.cuna_tornillos()):
    acc.append(("cuna_M3_%d" % k, cil((x, y, V.Z0S + 14.8 + 0.6), (0, 0, 1), 4.0, 35.0)))
# v9.1: las patas se atornillan con el propio tornillo de la zapata (ya incluido arriba como zapata_M3_*)
bloq = []
for n, s in acc:
    bb = s.BoundingBox(); off = []
    for pn, ps_ in ps.items():
        if n.startswith('ky003') and pn.startswith('cubierta_trasera'): continue      # el KY-003 se atornilla con la cubierta retirada
        b = ps_.BoundingBox()
        if b.xmax < bb.xmin or bb.xmax < b.xmin or b.ymax < bb.ymin or bb.ymax < b.ymin or b.zmax < bb.zmin or bb.zmax < b.zmin: continue
        v = s.intersect(ps_).Volume()
        if v > 1.0: off.append((pn, round(v, 1)))
    if off: bloq.append((n, off))
res["acceso_tornillos_total"] = len(acc)
res["acceso_bloqueados"] = bloq

# ---- tuercas y puntas bajo la base (hex 6,4 de ancho, 3,2 de alto + 2 mm de punta) contra la electronica y entre si ----
under = []
for az, col in zip(M.AZ, "RGB"):
    for (bx, bz) in W.ZAP_BOLTS:
        under.append(("nuez_zap_%s_%.0f_%.0f" % (col, bx, bz), W.pt_world(az, bx, bz)))
for a in (45.0, 135.0, 225.0): under.append(("nuez_tambor_%.0f" % a, (38.0 * math.cos(math.radians(a)), 38.0 * math.sin(math.radians(a)))))
for k, (x, y) in enumerate(W.abraz_tornillos() + W.cuna_tornillos()): under.append(("nuez_aux_%d" % k, (x, y)))
elec = {k: v for k, v in ps.items() if k.startswith("elec_")}
choque_under = []
for n, (x, y) in under:
    s = cq.Solid.makeCylinder(3.4, 5.2, cq.Vector(x, y, -W.BASE_T - 5.2), cq.Vector(0, 0, 1))
    for en, e in elec.items():
        v = s.intersect(e).Volume()
        if v > 0.5: choque_under.append((n, en, round(v, 1)))
res["tuercas_vs_electronica"] = choque_under

# ---- barrido de compuerta (11 poses) ----
fil = []
for k in range(11):
    u = V.CARRERA * k / 10.0
    phi = math.asin(min(1.0, u / V.R_H - math.sin(V.PHI)))
    sub = {"placa": W.placa7(u).val(), "brazo": V.servo_y_brazo(phi)[1].val(), "pas": V.servo_y_brazo(phi)[2].val(), "cuerpo": V.servo_y_brazo(phi)[0].val(),
           "cuna": ps["sg90_cuna"], "vaso": ps["vaso_mezclador"], "tambor": ps["tambor"], "vaso_final": ps["vaso_final"], "rb": ps["motor_RB04M022"], "base": ps["base"]}
    ch = V.choques(sub, {("brazo", "pas")})
    fil.append((round(u, 1), round(math.degrees(phi), 2), ch))
res["compuerta"] = fil
orif = Q.cyl(P.v("gate_orificio_D") / 2, V.LIP_Z0 - 2, V.PL_Z1 + 2, *V.OUT_XY).val()
res["orificio"] = dict(cerrado=round(orif.intersect(W.placa7(0).val()).Volume(), 1), abierto=round(orif.intersect(W.placa7(V.CARRERA).val()).Volume(), 3))
# ---- rueda (0..9 grados) en carcasa y tapa del modulo con la geometria v7; paleta vs vaso/tapa/tambor ----
car, tap, rue = W.carcasa7(), M.tapa(), M.rueda()
rr = []
for a in range(0, 10):
    r = rue.rotate((0, 0, 0), (0, 0, 1), a)
    i1, i2 = car.intersect(r).vals(), tap.intersect(r).vals()
    rr.append((a, round(i1[0].Volume() if i1 else 0, 3), round(i2[0].Volume() if i2 else 0, 3)))
res["rueda"] = rr
res["holg_rueda_carcasa"] = round(car.val().distance(rue.val()), 3); res["holg_rueda_tapa"] = round(tap.val().distance(rue.val()), 3)
pal = M.paleta()
pp = []
for a in range(0, 91, 15):
    r = pal.rotate((0, 0, 0), (0, 0, 1), a)
    tot = 0.0
    for n in ("vaso_mezclador", "tapa_mezclador", "tambor"):
        i = cq.Workplane(obj=ps[n]).intersect(r).vals(); tot += i[0].Volume() if i else 0
    pp.append((a, round(tot, 3)))
res["paleta"] = pp
res["holg_paleta_vaso"] = round(ps["vaso_mezclador"].distance(ps["paleta"]), 3)
res["holg_paleta_tapa"] = round(ps["tapa_mezclador"].distance(ps["paleta"]), 2)
# distancias minimas utiles
res["dist_min_carcasas"] = round(min(ps["carcasa_placa_%s" % a].distance(ps["carcasa_placa_%s" % b]) for a, b in (("R", "G"), ("G", "B"), ("R", "B"))), 2)
res["dist_min_cubiertas"] = round(min(ps["cubierta_trasera_%s" % a].distance(ps["cubierta_trasera_%s" % b]) for a, b in (("R", "G"), ("G", "B"), ("R", "B"))), 2)
res["dist_zapata_motorRB"] = round(min(ps["poste_%s" % c].distance(ps["motor_RB04M022"]) for c in "RGB"), 2)
res["dist_poste_sg90"] = round(min(ps["poste_%s" % c].distance(ps["sg90_cuna"]) for c in "RGB"), 2)
# STEP por pieza
od = os.path.join(HERE, "partes_step_v11"); os.makedirs(od, exist_ok=True)
vol = {}
for n, s in ps.items():
    cq.exporters.export(cq.Workplane(obj=s), os.path.join(od, n + ".step"))
    vol[n] = s.Volume()
res["volumenes"] = vol
cq.exporters.export(cq.Workplane(obj=cq.Compound.makeCompound(list(ps.values()))), os.path.join(HERE, "maquina_v11_ensamble.step"))
# ensamble con ARBOL de nombres (un producto STEP por pieza): al abrirlo en SolidWorks/Fusion cada pieza aparece con su nombre
asm = cq.Assembly(name="mezcladora_v11")
for n, s_ in sorted(ps.items()):
    asm.add(s_, name=n)
asm.save(os.path.join(HERE, "maquina_v11_ensamble_arbol.step"))
json.dump(res, open(os.path.join(HERE, "resultado_v11_full.json"), "w"), indent=1, default=str)
print("ok")
