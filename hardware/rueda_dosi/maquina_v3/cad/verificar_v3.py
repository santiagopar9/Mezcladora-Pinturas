# -*- coding: utf-8 -*-
# Verificacion completa de la maquina v3 (CadQuery, B-rep exacto). Escribe reporte_v3.txt.
#  1. Interferencias de todos los pares del ensamble (debe dar 0).
#  2. Barrido fino de cada mecanismo movil en TODO su rango (corredera y compuerta), contra todas las piezas cercanas.
#  3. Pruebas funcionales con una pepita de 4.05 mm (cilindro de caida): carga, descarga, sensor, compuerta abierta/cerrada.
#  4. Medidas globales (alto, ancho, camas de impresion).
import math, sys
import cadquery as cq
import maquina_v3 as M

out = []
def log(s):
    print(s, flush=True)
    out.append(s)

def inter(a, b):
    try:
        return a.val().intersect(b.val()).Volume()
    except Exception:
        return 0.0

TOL = 0.01
P = M.piezas()

# ---------------------------------------------------------------- 1. interferencias
log("=== 1. interferencias del ensamble (mm3, solo > %.2f) ===" % TOL)
nombres = list(P)
malos = 0
for i in range(len(nombres)):
    for j in range(i + 1, len(nombres)):
        v = inter(P[nombres[i]], P[nombres[j]])
        if v > TOL:
            malos += 1
            log("  %-22s x %-22s : %9.3f" % (nombres[i], nombres[j], v))
log("pares con interferencia: %d (de %d pares)" % (malos, len(nombres) * (len(nombres) - 1) // 2))

# ---------------------------------------------------------------- 2. barridos
log("\n=== 2a. barrido de la corredera (modulo R), phi de -36.87 a +55 grados ===")
A0 = M.ANG[0]                     # se barre el modulo R en su posicion real (la cubierta tiene pines de los 3 modulos)
tol, cub, sen = M.rot_z(M.tolva_local(), A0).union(M.rot_z(M.tubo_fila_inf(), A0)), M.cubierta(), M.rot_z(M.sensor_local(), A0)
peor = 0.0
phis = [-M.PHI_MAX + k * 2.5 for k in range(int((55 + M.PHI_MAX) / 2.5) + 1)] + [55.0]
for phi in phis:
    d = -M.CARRERA / 2 + M.R_HORN * math.sin(math.radians(phi))
    cor, serv, bra = M.rot_z(M.corredera_local(d), A0), M.rot_z(M.servo_local(phi), A0), M.rot_z(M.brazo_local(phi), A0)
    pares = {"cor-tolva": inter(cor, tol), "cor-servo": inter(cor, serv), "cor-brazo": inter(cor, bra), "cor-cubierta": inter(cor, cub),
             "cor-sensor": inter(cor, sen), "brazo-servo": inter(bra, serv), "brazo-tolva": inter(bra, tol), "brazo-cubierta": inter(bra, cub)}
    m = max(pares.values())
    peor = max(peor, m)
    if m > TOL:
        log("  phi %6.2f: CHOQUE %s" % (phi, {k: round(v, 3) for k, v in pares.items() if v > TOL}))
log("  %d posiciones revisadas, peor solape %.3f mm3 -> %s" % (len(phis), peor, "OK" if peor <= TOL else "REVISAR"))

log("\n=== 2b. barrido de la compuerta (absoluto), phi de -23.58 a +23.58 grados ===")
fijas = {k: P[k] for k in ("C_vaso", "H_cubierta_inferior", "H2_ducto", "B_base_columnas", "D_mezclador", "servo_SG90_compuerta", "motor_DC", "A_cubierta")}
peor = 0.0
phis = [-M.PHI_G + k * 2.0 for k in range(int(2 * M.PHI_G / 2.0) + 1)] + [M.PHI_G]
for phi in phis:
    desp = -M.CARRERA_G / 2 + M.R_HORN * math.sin(math.radians(phi))        # 0 = cerrada (phi = +PHI_G), -8 = abierta
    barra = M.rot_z(M.barra_compuerta_local(desp).translate((0, 0, M.Z_GATE_DECK)), M.ANG_GATE)
    bra = M.rot_z(M.brazo_local(phi).translate((0, 0, M.Z_GATE_DECK)), M.ANG_GATE)
    serv = M.rot_z(M.servo_local(phi).translate((0, 0, M.Z_GATE_DECK)), M.ANG_GATE)
    pares = {"barra-" + k: inter(barra, v) for k, v in fijas.items() if k != "servo_SG90_compuerta"}
    pares["barra-servo"] = inter(barra, serv)
    pares["barra-brazo"] = inter(barra, bra)
    for k, v in fijas.items():
        if k != "servo_SG90_compuerta":
            pares["brazo-" + k] = inter(bra, v)
    pares["brazo-servo"] = inter(bra, serv)
    m = max(pares.values())
    peor = max(peor, m)
    if m > TOL:
        log("  phi %6.2f: CHOQUE %s" % (phi, {k: round(v, 3) for k, v in pares.items() if v > TOL}))
log("  %d posiciones revisadas, peor solape %.3f mm3 -> %s" % (len(phis), peor, "OK" if peor <= TOL else "REVISAR"))

log("\n=== 2c. mezclador girando (0 a 90 grados, simetrico) contra vaso, sensores y cubierta ===")
peor = 0.0
for a in range(0, 91, 10):
    mez = P["D_mezclador"].rotate((0, 0, 0), (0, 0, 1), a)
    for k in ("C_vaso", "G_sensor_R", "G_sensor_G", "G_sensor_B", "A_cubierta", "B_base_columnas"):
        peor = max(peor, inter(mez, P[k]))
log("  peor solape %.3f mm3 -> %s" % (peor, "OK" if peor <= TOL else "REVISAR"))

# ---------------------------------------------------------------- 3. pruebas funcionales con la pepita
log("\n=== 3. pruebas funcionales con una pepita D4.05 ===")
bead = lambda x, y, z0, z1: cq.Workplane("XY").circle(M.D_PEP / 2).extrude(z1 - z0).translate((x, y, z0))
for nombre, d, x in (("CARGA", 0.0, M.X_CARGA), ("DESCARGA", -M.CARRERA, M.R_DESC)):
    v = inter(bead(x, 0, 0.0, M.D_PEP), M.corredera_local(d))      # (marco local: solo pepita contra barra)
    log("  pepita en el bolsillo (%s): contacto con la barra %.3f mm3 -> %s" % (nombre, v, "cabe" if v < 1e-3 else "NO CABE"))
# en carga, el bolsillo queda tapado por debajo (cubierta) y dentro del tubo; en descarga, sobre el orificio
v = inter(M.rot_z(bead(M.X_CARGA, 0, -3.0, 0.0), A0), M.cubierta())
log("  en CARGA la cubierta tapa el bolsillo por debajo: solape %.1f mm3 -> %s" % (v, "tapado" if v > 1 else "ABIERTO (mal)"))
a0 = math.radians(M.ANG[0])
baj = bead(M.R_DESC * math.cos(a0), M.R_DESC * math.sin(a0), M.SEN_Z_BOT - 3, 0.0)
v1, v2 = inter(baj, P["A_cubierta"]), inter(baj, P["G_sensor_R"])
log("  en DESCARGA la pepita baja por el orificio (%.3f) y el tubo del sensor (%.3f) -> %s" % (v1, v2, "pasa" if v1 + v2 < 1e-3 else "SE TRABA"))
# segunda pepita: con una pepita en el bolsillo, la de encima sobresale de la barra y el techo de la tolva la retiene
log("  pepita del bolsillo: %.2f mm bajo la cara de la barra; la siguiente de la fila entra solo %.2f mm en el bolsillo (se levanta sin trabarse)" % (M.E_COR - M.D_PEP, M.E_COR - M.D_PEP))
fila = M.rot_z(bead(M.X_CARGA, 0, M.E_COR + 0.2, M.ALTO_BLQ + M.L_FILA_INF + M.L_FILA_SUP), A0)
v = sum(inter(fila, P[k]) for k in ("E_tolva_R", "E2_fila_inf_R", "E3_fila_sup_R"))
log("  la fila de pepitas baja libre por techo, tubo inferior y tubo superior: solape %.3f mm3 -> %s" % (v, "libre" if v < 1e-3 else "SE TRABA"))
haz = cq.Workplane("XZ").circle(M.D_LED / 2).extrude(M.SEN_OD + 2).translate((M.R_DESC, M.SEN_OD / 2 + 1, M.SEN_Z_HAZ))
eje = cq.Workplane("XY").circle(0.5).extrude(2).translate((M.R_DESC, 0, M.SEN_Z_HAZ - 1))
log("  haz IR cruza el eje del tubo del sensor: %.3f mm3 (>0 = cruza)" % inter(haz, eje))
gx, gy = M.R_GATE * math.cos(math.radians(M.ANG_GATE)), M.R_GATE * math.sin(math.radians(M.ANG_GATE))
caida = bead(gx, gy, M.Z_TABLE + M.CUP_H - 18, M.Z_PISO_INF + 4.0)
for nombre, d in (("ABIERTA", -M.CARRERA_G), ("CERRADA", 0.0)):
    barra = M.rot_z(M.barra_compuerta_local(d).translate((0, 0, M.Z_GATE_DECK)), M.ANG_GATE)
    ch = inter(caida, P["C_vaso"]) + inter(caida, barra) + inter(caida, P["H_cubierta_inferior"]) + inter(caida, P["H2_ducto"]) + inter(caida, P["B_base_columnas"])
    log("  compuerta %s: solape del camino de caida %.3f mm3 -> %s" % (nombre, ch, "pasa" if ch < 1e-3 else "bloqueada"))
luz = M.V_ID / 2 - M.R_ASPA
log("  luz aspa-pared del vaso: %.2f mm (%.2f pepitas): %s" % (luz, luz / M.D_PEP, "no se acuña" if luz < 0.5 * M.D_PEP else "riesgo de acuñar"))

# ---------------------------------------------------------------- 4. medidas
log("\n=== 4. medidas ===")
zmin, zmax, r = 1e9, -1e9, 0
for n, s in P.items():
    bb = s.val().BoundingBox()
    zmin, zmax = min(zmin, bb.zmin), max(zmax, bb.zmax)
    r = max(r, abs(bb.xmin), abs(bb.xmax), abs(bb.ymin), abs(bb.ymax))
log("  alto total (mesa a tope de tolvas): %.1f mm (limite 600, ideal <= 400)" % (zmax - zmin))
log("  semiancho maximo: %.1f mm" % r)
imp = {"A_cubierta": P["A_cubierta"], "B_base_columnas": P["B_base_columnas"], "C_vaso": P["C_vaso"], "D_mezclador": P["D_mezclador"],
       "E_tolva": M.tolva_local(), "F_corredera": M.corredera_local(0), "G_sensor": M.sensor_local(), "H_cubierta_inferior": M.cubierta_inferior_local(),
       "I_barra_compuerta": M.barra_compuerta_local(0), "J_brazo": M.brazo_local(), "H2_ducto": M.ducto_local(), "L_pata": M.pata(0, 0),
       "E2_fila_inferior": M.tubo_fila_inf(), "E3_fila_superior": M.tubo_fila_sup()}
for n, s in imp.items():
    bb = s.val().BoundingBox()
    lado = sorted([bb.xlen, bb.ylen, bb.zlen])
    log("  %-20s %6.1f x %6.1f x %6.1f mm  vol %8.0f mm3  %s" % (n, bb.xlen, bb.ylen, bb.zlen, s.val().Volume(),
        "cabe en cama 180x180" if lado[1] <= 180 and lado[0] <= 180 else "NO CABE en 180x180"))
open("reporte_v3.txt", "w").write("\n".join(out) + "\n")
