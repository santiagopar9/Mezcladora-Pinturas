# -*- coding: utf-8 -*-
"""Barrido de 360 grados de cada rueda (con portaiman e iman) contra carcasa, tapa, motor 28BYJ-48, KY-003 (chip), canaleta y cubierta.
Los tres modulos son geometricamente identicos (solo cambia la transformacion), asi que se barre UNO en su marco local y se declara
la equivalencia; ademas se hace la comprobacion estatica de los tres en el ensamble (verificar_v8.py). Salida: resultado_360_v8.json."""
import os, sys, json, math, time
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maquina_v8 as W
M, Q = W.M, W.Q
M.IMAN_D = float(os.environ.get("IMAN_D", M.IMAN_D)); M.IMAN_T = float(os.environ.get("IMAN_T", M.IMAN_T))
SUF = os.environ.get("SUF", "")
PASO = float(os.environ.get("PASO", "1.5"))              # grados entre poses
# piezas fijas (marco local del modulo)
fijas = {"carcasa": W.carcasa7().val(), "tapa": M.tapa().val(), "motor28byj": M.motor_28byj().val().cut(Q.cyl(2.65, -M.BACK_E - 30.0, 40.0).val()),   # cuerpo sin eje: el eje gira con la rueda
          "ky003": M.ky003().val(),
         "canaleta": M.canaleta().val(), "cubierta_trasera": W.cubierta_trasera().val(), "poste": W.poste7().val(), "tapa_tolva": W.tapa_tolva().val()}
# grupo giratorio: rueda + portaiman + iman, alrededor del eje z local por el origen
movil = {"rueda": M.rueda().val(), "iman": M.iman().val()}
def rot(s, a): return s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), a)
def solapa(a, b):
    ba, bb = a.BoundingBox(), b.BoundingBox()
    return not (ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin or ba.zmax < bb.zmin or bb.zmax < ba.zmin)
res = {"paso_deg": PASO, "poses": 0, "interferencias": [], "dist_min": {}, "iman_chip_min": 1e9}
t0 = time.time()
# eje del motor contra la rueda en su posicion de montaje (giran juntos): sin interferencia
eje = M.motor_28byj().val().intersect(Q.cyl(2.65, -M.BACK_E - 30.0, 40.0).val())
res['eje_vs_rueda_vol'] = round(eje.intersect(movil['rueda']).Volume(), 3)
# pares movil-movil (deben estar en ajuste, no interferir: portaiman en el asiento, iman en el portaiman)
pares_internos = [("rueda", "iman")]
for a in (0.0,):
    for p, q in pares_internos:
        v = movil[p].intersect(movil[q]).Volume()
        if v > 0.5: res["interferencias"].append(["interno", p, q, round(v, 2)])
n = int(round(360.0 / PASO))
for k in range(n):
    ang = k * PASO
    pose = {m: rot(s, ang) for m, s in movil.items()}
    for mn, ms in pose.items():
        for fn, fs in fijas.items():
            if fn in ("poste", "tapa_tolva", "cubierta_trasera") and mn != "rueda": pass
            if not solapa(ms, fs): continue
            v = ms.intersect(fs).Volume()
            if v > 1e-3: res["interferencias"].append([round(ang, 2), mn, fn, round(v, 3)])   # v9: umbral 0,001 mm3
    res["poses"] += 1
    if k % int(round(9.0 / PASO)) == 0:           # distancias minimas cada 9 grados
        for fn in ("carcasa", "tapa", "motor28byj", "ky003"):
            d = pose["rueda"].distance(fijas[fn])
            res["dist_min"][fn] = round(min(res["dist_min"].get(fn, 1e9), d), 3)
        res["iman_chip_min"] = round(min(res["iman_chip_min"], pose["iman"].distance(fijas["ky003"])), 3)
        d2 = pose["iman"].distance(fijas["carcasa"]); res["dist_min"]["iman_carcasa"] = round(min(res["dist_min"].get("iman_carcasa", 1e9), d2), 3)
res["tiempo_s"] = round(time.time() - t0, 1)
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultado_360_v9%s.json" % SUF), "w"), indent=1)
print("ok", res["poses"], "poses", len(res["interferencias"]), "interferencias", res["dist_min"], res["iman_chip_min"], res["tiempo_s"], "s")
