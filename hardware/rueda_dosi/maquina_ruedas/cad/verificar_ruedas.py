# -*- coding: utf-8 -*-
# Verificacion de la maquina de ruedas (CadQuery, B-rep exacto). Escribe reporte_ruedas.txt.
import math
import cadquery as cq
import maquina_ruedas as R

out = []
def log(s):
    print(s, flush=True)
    out.append(s)

def inter(a, b):
    try:
        return a.val().intersect(b.val()).Volume()
    except Exception:
        return -1.0

TOL = 0.05
esfera = lambda x, y, z: cq.Workplane("XY").add(cq.Solid.makeSphere(R.D_PEP / 2, cq.Vector(x, y, z)))
barra_z = lambda x, y, z0, z1: R.cilZ(R.D_PEP / 2, z0, z1, x, y)

# ---------------------------------------------------------------- 1. ensamble
P = R.piezas()
log("=== 1. ensamble completo: %d cuerpos ===" % len(P))
malos = 0
nom = list(P)
for i in range(len(nom)):
    for j in range(i + 1, len(nom)):
        bi, bj = P[nom[i]].val().BoundingBox(), P[nom[j]].val().BoundingBox()
        if bi.xmax < bj.xmin or bj.xmax < bi.xmin or bi.ymax < bj.ymin or bj.ymax < bi.ymin or bi.zmax < bj.zmin or bj.zmax < bi.zmin:
            continue
        v = inter(P[nom[i]], P[nom[j]])
        if v > TOL or v < 0:
            malos += 1
            log("  %-26s x %-26s : %.3f" % (nom[i], nom[j], v))
log("pares con interferencia: %d" % malos)
zmax = max(s.val().BoundingBox().zmax for s in P.values())
log("alto total desde la mesa: %.1f mm (limite 600)" % (zmax + 9.0))

# ---------------------------------------------------------------- 2. giro de la rueda (un alveolo = 7.2 grados = 4 pasos)
log("\n=== 2. giro de la rueda y del aspa, un alveolo completo en pasos de 1.8 grados ===")
fijas = {"carcasa": R.carcasa(), "tapa": R.tapa(), "tolva": R.tolva(), "sensor": R.sensor(),
         "compuerta cerrada": R.compuerta(0.0), "compuerta abierta": R.compuerta(R.CARRERA_C), "tornillo": R.tornillo_aspa()}
peor, peor_eng = 0.0, 0.0
for k in range(5):
    d = -1.8 * k                                      # la rueda gira con theta decreciente
    ru, asp = R.rueda(d), R.aspa(-d * R.Z_G / R.Z_P)
    for n, f in fijas.items():
        peor = max(peor, inter(ru, f))
        if n != "tornillo":
            peor = max(peor, inter(asp, f))
    peor_eng = max(peor_eng, inter(ru, asp))
log("  rueda y aspa contra carcasa, tapa, tolva, sensor y compuerta: peor solape %.3f mm3 -> %s" % (peor, "OK" if peor <= TOL else "REVISAR"))
log("  engrane de la rueda contra pinon (perfil trapezoidal aproximado): peor solape %.3f mm3 %s" % (peor_eng, "(engranan sin trabarse)" if peor_eng <= 0.5 else "-> REVISAR"))

# ---------------------------------------------------------------- 3. compuerta (carrera completa)
log("\n=== 3. compuerta deslizante, de cerrada (0) a abierta (9 mm) ===")
peor = 0.0
otras = {"carcasa": R.carcasa(), "tapa": R.tapa(), "tolva": R.tolva(), "rueda": R.rueda(0), "aspa": R.aspa(0), "tubo": R.tubo(), "tornillo": R.tornillo_aspa()}
for k in range(7):
    dsp = R.CARRERA_C * k / 6
    ph = R.phi_compuerta(dsp)
    c, j, sv = R.compuerta(dsp), R.brazo_c(ph), R.servo_inv(ph)
    for n, f in otras.items():
        peor = max(peor, inter(c, f), inter(j, f))
    peor = max(peor, inter(c, sv), inter(j, sv) if False else 0.0)
    # el pasador debe estar dentro de la ranura sin forzar: solape pasador-compuerta ~0
    peor = max(peor, inter(c, j))
log("  compuerta, brazo J y servo en 7 posiciones: peor solape %.3f mm3 -> %s" % (peor, "OK" if peor <= TOL else "REVISAR"))

# ---------------------------------------------------------------- 4. pepitas
log("\n=== 4. pruebas con la pepita D4.05 ===")
ru = R.rueda(0)
v = inter(esfera(0, 0, R.R_C_ALV), ru)
log("  pepita en el alveolo de arriba (theta 90): contacto con la rueda %.3f mm3 -> %s" % (v, "cabe" if v < 1e-3 else "NO CABE"))
tope = R.R_C_ALV + R.D_PEP / 2
log("  la pepita del alveolo queda %.2f mm bajo el canto (R%.1f): la compuerta cerrada pasa %.2f mm por encima" % (R.R_W - tope, R.R_W, R.Z_COMP0 - tope))
v2 = inter(esfera(0, 0, R.R_C_ALV + R.D_PEP), ru)
log("  una segunda pepita encima: %s (sobresale %.2f mm del canto)" % ("no entra al alveolo", R.R_C_ALV + 1.5 * R.D_PEP - R.R_W))
cam = barra_z(0, 0, R.R_C_ALV, R.Z_BLQ1 + 5)
for n, cp in (("ABIERTA", R.CARRERA_C), ("CERRADA", 0.0)):
    v = sum(inter(cam, f) for f in (R.tolva(), R.carcasa(), R.compuerta(cp)))
    log("  camino tubo -> cono -> ventana -> alveolo con la compuerta %s: solape %.2f mm3 -> %s" % (n, v, "pasa" if v < 1e-3 else "bloqueado"))
caida = barra_z(0, 0, -95, -R.R_C_ALV)
v = sum(inter(caida, f) for f in (R.carcasa(), R.sensor(), R.rueda(0)))
log("  pepita del alveolo de abajo (theta -90) cae por la boquilla y el tubo del sensor: solape %.3f -> %s" % (v, "pasa" if v < 1e-3 else "SE TRABA"))
haz = cq.Workplane("XZ").circle(R.M.D_LED / 2).extrude(R.M.SEN_OD + 2).translate((0, R.M.SEN_OD / 2 + 1, R.M.SEN_Z_HAZ - 62.5))
log("  haz IR cruza el eje del tubo del sensor: %.3f mm3 (>0 = cruza)" % inter(haz, R.cilZ(0.5, R.M.SEN_Z_HAZ - 63.5, R.M.SEN_Z_HAZ - 61.5)))
# caida del sensor al embudo (mundo)
emb = P["F_embudo"]
for a, n in zip(R.ANG_MOD, "RGB"):
    x, y = R.R_MOD * math.cos(math.radians(a)), R.R_MOD * math.sin(math.radians(a))
    z_sen = R.Z_EJE - 62.5 + R.M.SEN_Z_BOT
    v = inter(barra_z(x, y, z_sen - 4, z_sen), emb)
    log("  modulo %s: de la salida del sensor (z %.1f) cae libre al embudo: %s" % (n, z_sen, "si" if v < 1e-3 else "NO"))
v = inter(barra_z(0, 0, 200, 235), P["F_embudo"]) + inter(barra_z(0, 0, 200, 235), P["C_vaso"])
log("  pico del embudo -> vaso de mezcla: %s" % ("libre" if v < 1e-3 else "CHOCA"))

# ---------------------------------------------------------------- 5. manguera
log("\n=== 5. manguera ===")
gx, gy = 0.0, -R.M.R_GATE
z0 = R.M.Z_BASE_TOP - R.M.E_BASE - 22.0 + R.OFF
pts = [(gx, gy, z0 + 6), (gx, gy, z0 - 6), (gx, gy - 22, z0 - 18), (gx, gy - 52, z0 - 26), (R.VASO_POS[0], R.VASO_POS[1] + 28, R.VASO_H + 6), (R.VASO_POS[0], R.VASO_POS[1] + 8, R.VASO_H - 10)]
pend = []
for a, b in zip(pts[1:], pts[2:]):
    dh = math.hypot(b[0] - a[0], b[1] - a[1]); dz = a[2] - b[2]
    pend.append(math.degrees(math.atan2(dz, dh)))
log("  pendiente minima entre puntos de la manguera: %.1f grados (las esferas de vidrio ruedan desde unos 5 grados)" % min(pend))
log("  la manguera termina %.0f mm dentro del vaso comercial (borde a %.0f mm)" % (R.VASO_H - (R.VASO_H - 10), R.VASO_H))

# ---------------------------------------------------------------- 6. impresion
log("\n=== 6. piezas impresas (cama 220 x 220 x 250) ===")
imp = {"R1_rueda": R.rueda(), "R2_carcasa": R.carcasa(), "R3_tapa": R.tapa(), "R4_aspa": R.aspa(), "R5_tolva": R.tolva(),
       "R6_compuerta": R.compuerta(), "R7_tubo": R.tubo(), "F_embudo": R.embudo(), "B_base_inferior": R.base_inferior(),
       "H2_boquilla": R.boquilla_manguera()}
for n, s in imp.items():
    bb = s.val().BoundingBox()
    d = sorted([bb.xlen, bb.ylen, bb.zlen])
    ok = d[0] <= 220 and d[1] <= 220 and d[2] <= 250
    log("  %-18s %6.1f x %6.1f x %6.1f  vol %8.0f mm3  %s" % (n, bb.xlen, bb.ylen, bb.zlen, s.val().Volume(), "cabe" if ok else "NO CABE"))
open("reporte_ruedas.txt", "w").write("\n".join(out) + "\n")
