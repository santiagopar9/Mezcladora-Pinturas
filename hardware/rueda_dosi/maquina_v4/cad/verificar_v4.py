# -*- coding: utf-8 -*-
# Verificacion de la maquina v4 (ruedas). Escribe reporte_v4.txt.
#  1. Interferencias de todos los pares (prefiltro por caja envolvente).
#  2. Movimiento: giro de la rueda con el aspa engranada (relacion 82/36), bandera abierta/cerrada, mezclador.
#  3. Funcionales con la pepita de 4.05: fila en la boca, alveolo en boca/IR/salida, caida al canal, salida del vaso.
#  4. Medidas e impresion (cama 220 x 220 x 250).
import math
import cadquery as cq
import maquina_v4 as M

out = []
def log(s):
    print(s, flush=True); out.append(s)

def inter(a, b):
    try:
        return a.val().intersect(b.val()).Volume()
    except Exception as e:
        return -1.0

TOL = 0.01
P = M.piezas()
log("=== 1. interferencias (mm3 > %.2f) ===" % TOL)
nom = list(P)
bbs = {n: P[n].val().BoundingBox() for n in nom}
def cruzan(a, b):
    A, B = bbs[a], bbs[b]
    return not (A.xmax < B.xmin or B.xmax < A.xmin or A.ymax < B.ymin or B.ymax < A.ymin or A.zmax < B.zmin or B.zmax < A.zmin)
malos, revisados = 0, 0
for i in range(len(nom)):
    for j in range(i + 1, len(nom)):
        if not cruzan(nom[i], nom[j]):
            continue
        revisados += 1
        v = inter(P[nom[i]], P[nom[j]])
        if v > TOL or v < 0:
            malos += 1
            log("  %-26s x %-26s : %9.3f" % (nom[i], nom[j], v))
log("pares con interferencia: %d (pares con cajas cruzadas revisados: %d de %d)" % (malos, revisados, len(nom) * (len(nom) - 1) // 2))

# ------------------------------------------------------------------ 2. movimiento (modulo en marco local)
log("\n=== 2. movimiento ===")
rueda, carc, tapa, boca, aspa, eng = M.rueda(), M.carcasa_trasera(), M.tapa_delantera(), M.boca(), M.aspa(), M.engrane_rueda()
fijas = {"carcasa": carc, "tapa": tapa, "boca": boca}
ax, az = M.polar(M.R_ASPA_EJE, M.TH_ASPA)
peor = {}
for k in range(13):
    a = -k * 7.2 / 4                         # medio paso de motor cada vez (0 a -21.6 grados)
    r = rueda.rotate((0, 0, 0), (0, 1, 0), -a)        # theta decreciente
    e = eng.rotate((0, 0, 0), (0, 1, 0), -a)
    s = aspa.rotate((ax, 0, az), (ax, 1, az), a * M.Z_ENG_RUEDA / M.Z_PINON)   # el pinon gira al reves y mas rapido
    pares = {"rueda-" + n: inter(r, f) for n, f in fijas.items()}
    pares.update({"aspa-" + n: inter(s, f) for n, f in fijas.items()})
    pares["rueda-aspa"] = inter(r, s)
    pares["engrane-pinon"] = inter(e, s)
    pares["engrane-carcasa"] = inter(e, carc)
    for n, v in pares.items():
        peor[n] = max(peor.get(n, 0), v)
log("  rueda + aspa engranada, 13 posiciones en 3 pasos de alveolo: " + ", ".join("%s %.3f" % kv for kv in peor.items()))

band = M.bandera().translate((M.X_SERVO, 0, M.Z_BAND0))
paso = cq.Workplane("XY").circle(M.D_PEP / 2).extrude(M.Z_BOCA1 - M.R_W).translate((0, 0, M.R_W))
for nombre, phi in (("CERRADA", 0), ("ABIERTA 60", 60)):
    b = band.rotate((M.X_SERVO, 0, 0), (M.X_SERVO, 0, 1), phi)
    log("  bandera %s: con la boca %.3f | con la fila de pepitas %.3f (%s)" % (nombre, inter(b, boca), inter(b, paso), "corta la fila" if inter(b, paso) > 1 else "fila libre"))
servo = M.sg90(invertido=True).translate((M.X_SERVO, 0, M.Z_OREJA))
log("  servo invertido contra la boca: %.3f | contra el tubo: %.3f" % (inter(servo, boca), inter(servo, M.tubo_fila(1))))
for ph in (0, 60):
    log("  cuerno + bandera girados %d: contra la boca %.3f" % (ph, inter(M.sg90(True, ph).translate((M.X_SERVO, 0, M.Z_OREJA)).union(band.rotate((M.X_SERVO, 0, 0), (M.X_SERVO, 0, 1), ph)), boca)))
mz = P["P14_mezclador"]
pm = 0
for a in range(0, 120, 10):
    m = mz.rotate((0, 0, 0), (0, 0, 1), a)
    pm = max(pm, inter(m, P["P13_vaso"]), inter(m, P["P15_soporte_vaso"]))
log("  mezclador girando (0-120 grados) contra vaso y soporte: %.3f" % pm)

# ------------------------------------------------------------------ 3. funcionales
log("\n=== 3. funcionales con la pepita D4.05 ===")
pep = lambda x, y, z: cq.Workplane("XY").sphere(M.D_PEP / 2).translate((x, y, z))
for nombre, th in (("boca", M.TH_BOCA), ("aspa", M.TH_ASPA + 3.6), ("IR", M.TH_IR), ("salida", M.TH_SAL)):
    x, z = M.polar(M.R_ALV, th)
    p = pep(x, 0, z)
    r = rueda.rotate((0, 0, 0), (0, 1, 0), 90.0 - th)          # el alveolo 0 (theta 90) llevado a theta
    log("  alveolo en %-6s (theta %6.1f): pepita contra rueda %.3f, carcasa %.3f, tapa %.3f, aspa %.3f" % (nombre, th, inter(p, r), inter(p, carc), inter(p, tapa), inter(p, aspa)))
# fila: pepita de precarga sobre el canto y la columna hasta el embudo de carga, con la bandera abierta
col = cq.Workplane("XY").circle(M.D_PEP / 2).extrude(M.Z_ZOCALO + M.L_FILA1 + M.L_FILA2 - M.R_W).translate((0, 0, M.R_W + 0.05))
bab = band.rotate((M.X_SERVO, 0, 0), (M.X_SERVO, 0, 1), 60)
v = sum(inter(col, x) for x in (carc, tapa, boca, M.tubo_fila(1), M.tubo_fila(2), bab))
log("  fila de pepitas (D4.05) desde el canto hasta el embudo, bandera abierta: solape %.3f -> %s" % (v, "libre" if v < 1e-3 else "SE TRABA"))
prec = pep(0, 0, M.R_W + M.D_PEP / 2)
log("  pepita de precarga bajo la bandera cerrada: contra la bandera %.3f (luz %.2f mm hasta la bandera)" % (inter(prec, band), M.Z_BAND0 - (M.R_W + M.D_PEP)))
log("  la bandera levanta la 2a pepita %.2f mm al cerrar (cuña de 2 mm en la punta)" % (M.Z_BAND1 - (M.R_W + M.D_PEP)))
# caida por la salida y la cubierta media hasta el canal
x, y, z = M.punto_mundo(0, 0, -M.R_ALV, 90.0)
caida = cq.Workplane("XY").circle(M.D_PEP / 2).extrude(z - (M.Z_CUB - M.E_CUB - 2)).translate((x, y, M.Z_CUB - M.E_CUB - 2))
v = sum(inter(caida, P[n]) for n in ("P02_carcasa_trasera_R", "P03_tapa_delantera_R", "L2_cubierta_media", "P11_canal_R", "P01_rueda_R"))
log("  caida desde el alveolo de salida hasta el canal: solape %.3f -> %s" % (v, "libre" if v < 1e-3 else "SE TRABA"))
a = math.radians(90.0)
p0 = (M.R_MOD * math.cos(a), M.R_MOD * math.sin(a), M.Z_CUB - M.E_CUB - 1)
p1 = (52.0 * math.cos(a), 52.0 * math.sin(a), M.Z_EMB1 + 2.0)
ang = math.degrees(math.atan2(p0[2] - p1[2], math.hypot(p0[0] - p1[0], p0[1] - p1[1])))
log("  pendiente del canal: %.1f grados (las pepitas ruedan sobre PLA desde ~25)" % ang)
cuerpo = M.linea(p0, p1, M.D_PEP / 2)
log("  pepita por dentro del canal: solape con el canal %.3f" % inter(cuerpo, P["P11_canal_R"]))
log("  angulo del embudo: %.1f grados" % math.degrees(math.atan2(M.Z_EMB1 - M.Z_EMB0, M.R_EMB1 - M.R_EMB0)))
sx, sy = M.SAL
salida = cq.Workplane("XY").circle(M.D_PEP / 2).extrude(M.Z_FONDO - (M.Z_BLQ0 - 10)).translate((sx, sy, M.Z_BLQ0 - 10))
for nombre, ph in (("ABIERTA", 60), ("CERRADA", 0)):
    b4 = P["P07_bandera_4"].rotate((M.SERVO4[0], M.SERVO4[1], 0), (M.SERVO4[0], M.SERVO4[1], 1), ph)
    v = sum(inter(salida, P[n]) for n in ("P13_vaso", "P15_soporte_vaso", "P16_compuerta_vaso")) + inter(salida, b4)
    log("  salida del vaso con la compuerta 4 %s: solape %.3f -> %s" % (nombre, v, "pasa" if v < 1e-3 else "bloqueada"))
log("  luz aspas del mezclador - pared del vaso: %.1f mm (%.2f pepitas)" % (M.R_VASO_I - M.R_ASPA_MEZ, (M.R_VASO_I - M.R_ASPA_MEZ) / M.D_PEP))
log("  capacidad de la fila: %d pepitas (canto a embudo de carga)" % int((M.Z_ZOCALO + M.L_FILA1 + M.L_FILA2 - M.R_W) / M.D_PEP))

# ------------------------------------------------------------------ 4. medidas
log("\n=== 4. medidas ===")
zmax = max(bbs[n].zmax for n in nom)
log("  alto total sobre la base: %.1f mm (limite 600)" % zmax)
imp = {"P01_rueda": rueda, "P02_carcasa_trasera": carc, "P03_tapa_delantera": tapa, "P04_engrane_rueda": eng, "P05_aspa": aspa,
       "P06_boca_compuerta": boca, "P07_bandera": M.bandera(), "P08a_tubo_fila": M.tubo_fila(1), "P08b_tubo_fila": M.tubo_fila(2),
       "P09_torre": M.torre(), "P10_soporte_motor": M.soporte_motor(), "P11_canal": P["P11_canal_R"], "P12_embudo": P["P12_embudo"],
       "P13_vaso": P["P13_vaso"], "P14_mezclador": P["P14_mezclador"], "P15_soporte_vaso": P["P15_soporte_vaso"],
       "P16_compuerta_vaso": P["P16_compuerta_vaso"], "P17_cuna_motor": P["P17_cuna_motor"], "P18_escuadra": P["P18_escuadra_1"]}
for n, s in imp.items():
    bb = s.val().BoundingBox()
    l = sorted([bb.xlen, bb.ylen, bb.zlen])
    log("  %-22s %6.1f x %6.1f x %6.1f  vol %8.0f mm3  %s" % (n, bb.xlen, bb.ylen, bb.zlen, s.val().Volume(), "cabe en 220x220x250" if l[2] <= 250 and l[1] <= 220 else "NO CABE"))
open("reporte_v4.txt", "w").write("\n".join(out) + "\n")
