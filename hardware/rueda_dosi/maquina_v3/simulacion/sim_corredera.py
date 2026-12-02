# -*- coding: utf-8 -*-
# Simulacion fisica (MuJoCo) de UN modulo dosificador de la maquina v2, en su marco local.
# Objetivo: comprobar que cada ciclo del servo entrega 0 o 1 pepita (nunca 2), cuantos ciclos salen vacios
# y que el sensor IR ve las pepitas separadas. Geometria tomada de maquina_v2.py (mm), la simulacion usa metros.
# Los agujeros redondos se aproximan con anillos de 16 o 24 cajas (MuJoCo no tiene restas de solidos).
import math, sys, os, json
import numpy as np
import mujoco

MM = 1e-3
# ---- geometria de maquina_v2.py (mm) ----
D_PEP = 4.05
R_DESC, D_DESC = 16.0, 7.0
X_CARGA, CARRERA = 28.0, 12.0
E_COR, W_COR = 5.0, 12.0
X_BLQ0, X_BLQ1, W_BLQ = 19.0, 37.0, 20.0
TUB_ID, TUB_L = 12.0, 80.0
Z_TECHO0, Z_TECHO1 = 5.5, 7.5
SEN_ID, SEN_Z_BOT, SEN_Z_HAZ = 5.0, -23.0, -14.0
R_HORN = 10.0                       # v3: pasador de J_brazo a R 10
PHI_MAX = math.degrees(math.asin(CARRERA / 2 / R_HORN))   # 36.87


def caja_xml(nombre, x0, x1, y0, y1, z0, z1, extra=""):
    """Caja alineada a los ejes dada por sus limites en mm."""
    c = ((x0 + x1) / 2 * MM, (y0 + y1) / 2 * MM, (z0 + z1) / 2 * MM)
    h = ((x1 - x0) / 2 * MM, (y1 - y0) / 2 * MM, (z1 - z0) / 2 * MM)
    return '<geom name="%s" type="box" pos="%.6f %.6f %.6f" size="%.6f %.6f %.6f" %s/>' % (nombre, *c, *h, extra)


def anillo_xml(pref, cx, cy, r_in, espesor, z0, z1, n=16, extra=""):
    """Anillo poligonal de n cajas: la cara interior es un n-gono de apotema r_in (agujero de diametro 2*r_in)."""
    out = []
    lado = 2 * (r_in + espesor) * math.tan(math.pi / n) * 1.02
    for k in range(n):
        a = 2 * math.pi * k / n
        rc = r_in + espesor / 2
        px, py = cx + rc * math.cos(a), cy + rc * math.sin(a)
        out.append('<geom name="%s%d" type="box" pos="%.6f %.6f %.6f" size="%.6f %.6f %.6f" euler="0 0 %.6f" %s/>' % (
            pref, k, px * MM, py * MM, (z0 + z1) / 2 * MM, espesor / 2 * MM, lado / 2 * MM, (z1 - z0) / 2 * MM, a, extra))
    return "\n".join(out)


def placa_con_agujero(pref, x0, x1, y0, y1, z0, z1, cx, cy, r, extra=""):
    """Placa rectangular con agujero redondo: 4 cajas fuera de un cuadrado de semilado a + anillo de radio interior r."""
    esp = max(1.6, 0.6 * r)                   # espesor suficiente para que el cuadrado (semilado a) no invada el agujero
    a = (r + esp) / math.sqrt(2) * 0.98       # las esquinas del cuadrado quedan dentro del anillo
    g = [caja_xml(pref + "a", x0, cx - a, y0, y1, z0, z1, extra), caja_xml(pref + "b", cx + a, x1, y0, y1, z0, z1, extra),
         caja_xml(pref + "c", cx - a, cx + a, y0, cy - a, z0, z1, extra), caja_xml(pref + "d", cx - a, cx + a, cy + a, y1, z0, z1, extra),
         anillo_xml(pref + "r", cx, cy, r, esp, z0, z1, 16, extra)]
    return "\n".join(g)


def cono_xml(pref, cx, cy, r0, z0, r1, z1, n=16, extra=""):
    """Chaflan conico (r0 en z0 -> r1 en z1, r1 > r0) hecho con n cajas inclinadas; el material queda afuera y abajo."""
    out = []
    t = 1.2
    dr, dz = r1 - r0, z1 - z0
    lon = math.hypot(dr, dz)
    ur, uz = dr / lon, dz / lon              # direccion de la generatriz
    nr, nz = uz, -ur                         # normal hacia el material
    L = (r1 + t) * math.tan(math.pi / n) * 1.05
    for k in range(n):
        a = 2 * math.pi * k / n
        er = (math.cos(a), math.sin(a))
        rm, zm = (r0 + r1) / 2 + nr * t / 2, (z0 + z1) / 2 + nz * t / 2
        px, py = cx + rm * er[0], cy + rm * er[1]
        xa = (nr * er[0], nr * er[1], nz)                  # eje x de la caja: normal
        ya = (-er[1], er[0], 0.0)                          # eje y: tangencial
        out.append('<geom name="%s%d" type="box" pos="%.6f %.6f %.6f" size="%.6f %.6f %.6f" xyaxes="%.6f %.6f %.6f %.6f %.6f %.6f" %s/>' % (
            pref, k, px * MM, py * MM, zm * MM, t / 2 * MM, L * MM, lon / 2 * MM, *xa, *ya, extra))
    return "\n".join(out)


def modelo(d_bolsillo=4.5, n_pep=60, mu=0.3, semilla=0, d_chaflan=0.0, h_chaflan=1.0):
    est = 'contype="2" conaffinity="1" rgba="0.7 0.7 0.75 1"'
    r_b = d_bolsillo / 2
    xml = ['<mujoco model="corredera">', '<compiler angle="radian"/>',
           '<option timestep="0.0002" gravity="0 0 -9.81" integrator="implicitfast" cone="elliptic" impratio="5"/>',
           '<default><geom friction="%.2f 0.002 0.0001" solref="0.0005 1" solimp="0.95 0.99 0.0001"/></default>' % mu,
           '<worldbody>']
    # cubierta superior (z -5..0) con el orificio de descarga D7 en x = 16
    xml.append(placa_con_agujero("cub", 0, 70, -20, 20, -5, 0, R_DESC, 0, D_DESC / 2, est))
    # tubo del sensor: D5.0 interior, de z -23 a -5
    xml.append(anillo_xml("sen", R_DESC, 0, SEN_ID / 2, 1.5, SEN_Z_BOT, -5, 16, est))
    # piso de captura (vaso) muy abajo
    xml.append(caja_xml("piso", -20, 60, -30, 30, -62, -60, est))
    # bloque de la tolva: paredes laterales del canal, techo con agujero D12 y tubo D12
    yw = (W_COR + 0.5) / 2
    xml.append(caja_xml("pared1", X_BLQ0, X_BLQ1, yw, W_BLQ / 2, 0, Z_TECHO0, est))
    xml.append(caja_xml("pared2", X_BLQ0, X_BLQ1, -W_BLQ / 2, -yw, 0, Z_TECHO0, est))
    xml.append(placa_con_agujero("techo", X_BLQ0, X_BLQ1, -W_BLQ / 2, W_BLQ / 2, Z_TECHO0, Z_TECHO1, X_CARGA, 0, TUB_ID / 2, est))
    xml.append(anillo_xml("tubo", X_CARGA, 0, TUB_ID / 2, 1.0, Z_TECHO1, Z_TECHO1 + TUB_L, 24, est))
    # corredera: cuerpo con junta prismatica en x; bolsillo en x = 28 (posicion de carga, q = 0)
    xml.append('<body name="barra" pos="0 0 0"><joint name="jx" type="slide" axis="1 0 0" damping="0.5" armature="0.01"/>')
    bar = 'contype="2" conaffinity="1" rgba="0.95 0.55 0.15 1" mass="0.0005"'
    if d_chaflan > 0:
        # bolsillo recto D d_bolsillo hasta z = E_COR - h_chaflan, luego chaflan conico hasta D d_chaflan en la cara superior
        zc = E_COR - h_chaflan
        xml.append(placa_con_agujero("bar", 19, 62, -W_COR / 2, W_COR / 2, 0.05, zc, X_CARGA, 0, r_b, bar))
        xml.append(placa_con_agujero("bas", 19, 62, -W_COR / 2, W_COR / 2, zc, E_COR, X_CARGA, 0, d_chaflan / 2, bar))
        xml.append(cono_xml("bac", X_CARGA, 0, r_b, zc, d_chaflan / 2, E_COR, 16, bar))
    else:
        xml.append(placa_con_agujero("bar", 19, 62, -W_COR / 2, W_COR / 2, 0.05, E_COR, X_CARGA, 0, r_b, bar))
    xml.append('</body>')
    # pepitas dentro del tubo, en una rejilla con algo de azar
    rng = np.random.default_rng(semilla)
    k = 0
    z = 12.0
    while k < n_pep:
        for (dx, dy) in [(-2.6, -2.6), (2.6, -2.6), (-2.6, 2.6), (2.6, 2.6), (0, 0)]:
            if k >= n_pep:
                break
            jx, jy = rng.uniform(-0.3, 0.3, 2)
            xml.append('<body name="p%d" pos="%.6f %.6f %.6f"><freejoint/><geom type="sphere" size="%.6f" mass="0.0001" contype="1" conaffinity="3" rgba="0.9 0.1 0.1 1"/></body>' % (
                k, (X_CARGA + dx + jx) * MM, (dy + jy) * MM, z * MM, D_PEP / 2 * MM))
            k += 1
        z += 4.3
    xml.append('</worldbody>')
    xml.append('<actuator><position name="servo" joint="jx" kp="4000" kv="10" forcerange="-22 22"/></actuator>')
    xml.append('</mujoco>')
    return "\n".join(xml)


def x_corredera(phi_deg):
    """Desplazamiento de la corredera (m) respecto a la carga para el angulo del brazo phi (yugo escoces)."""
    return (-CARRERA / 2 + R_HORN * math.sin(math.radians(phi_deg))) * MM


def phi_de_x(x_bolsillo):
    """Angulo del brazo (grados) que pone el bolsillo en x (mm): x = 22 + 8 sin(phi)."""
    return math.degrees(math.asin(max(-1.0, min(1.0, (x_bolsillo - (X_CARGA - CARRERA / 2)) / R_HORN))))


def correr(d_bolsillo=4.5, ciclos=55, mu=0.3, semilla=0, n_pep=60, vaiven=6.0, t_vaiven=0.12, t_viaje=0.2, t_det=0.3, verbose=False,
           d_chaflan=0.0, barrido_carga=False):
    m = mujoco.MjModel.from_xml_string(modelo(d_bolsillo, n_pep, mu, semilla, d_chaflan))
    d = mujoco.MjData(m)
    ids = [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "p%d" % i) for i in range(n_pep)]
    jadr = m.jnt_qposadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, "jx")]
    VEL = 600.0                  # grados/s del SG90 sin carga (0.1 s / 60 grados)
    estado = {"phi": PHI_MAX}

    def avanzar(phi_obj, t):
        """Lleva el servo hacia phi_obj con velocidad limitada durante t segundos."""
        pasos = int(round(t / m.opt.timestep))
        for _ in range(pasos):
            dphi = phi_obj - estado["phi"]
            lim = VEL * m.opt.timestep
            estado["phi"] += max(-lim, min(lim, dphi))
            d.ctrl[0] = x_corredera(estado["phi"])
            mujoco.mj_step(m, d)
            # registro de cruces del haz IR (z = -14 mm) dentro del tubo del sensor
            zs = d.xpos[ids_np, 2] / MM          # alturas de todas las pepitas (vectorizado)
            nuevos = np.where((zs < SEN_Z_HAZ) & (~cruzo))[0]
            for i in nuevos:
                cruzo[i] = True
                cruces.append((d.time, int(i)))

    cruzo = np.zeros(n_pep, dtype=bool)
    ids_np = np.array(ids)
    cruces = []
    d.qpos[jadr] = 0.0
    d.ctrl[0] = 0.0
    avanzar(PHI_MAX, 1.5)        # asentamiento de la pila
    por_ciclo = []
    retrasos = []
    t_ciclos = []
    for c in range(ciclos):
        n0 = len(cruces)
        t0 = d.time
        if barrido_carga:
            # barrido de llenado bajo la pila: bolsillo 28 -> 30 -> 25 -> 30 -> 28 mm (dentro del tubo, x 22..34)
            for xo in (30.0, 25.0, 30.0, 28.0):
                avanzar(phi_de_x(xo), 0.12)
        else:
            avanzar(PHI_MAX - vaiven, t_vaiven)    # vaiven de llenado pequeno
            avanzar(PHI_MAX, t_vaiven)
        t_desc = d.time
        avanzar(-PHI_MAX, t_viaje)             # a la descarga
        avanzar(-PHI_MAX, t_det)               # caida por el tubo del sensor
        avanzar(PHI_MAX, t_viaje)              # vuelta a carga
        por_ciclo.append(len(cruces) - n0)
        for tc, _ in cruces[n0:]:
            retrasos.append(round((tc - t_desc) * 1000, 1))     # ms desde que el servo empieza a ir a la descarga
        t_ciclos.append((t0, d.time))
        if verbose:
            print("ciclo %2d: %d pepita(s), total %d, max |error de seguimiento| %.2f mm" % (
                c + 1, por_ciclo[-1], len(cruces), 0.0))
        if len(cruces) >= n_pep:
            break
    # separacion minima entre cruces consecutivos del haz
    ts = sorted(t for t, _ in cruces)
    sep = min(np.diff(ts)) * 1000 if len(ts) > 1 else float("nan")
    # pepitas atrapadas fuera de lugar (entre barra y techo, o fuera del tubo y no caidas)
    fuera = 0
    for b in ids:
        x, y, z = d.xpos[b] / MM
        if z > 0 and math.hypot(x - X_CARGA, y) > TUB_ID / 2 + 0.5:
            fuera += 1
    return {"d_bolsillo": d_bolsillo, "mu": mu, "semilla": semilla, "ciclos": len(por_ciclo),
            "entregadas": len(cruces), "dobles": sum(1 for n in por_ciclo if n >= 2), "vacios": sum(1 for n in por_ciclo if n == 0),
            "max_vacios_seguidos": max_racha(por_ciclo), "sep_min_ms": round(sep, 1), "fuera_de_lugar": fuera,
            "retraso_ms_min": min(retrasos) if retrasos else None, "retraso_ms_max": max(retrasos) if retrasos else None,
            "por_ciclo": por_ciclo}


def max_racha(v):
    r = mx = 0
    for n in v:
        r = r + 1 if n == 0 else 0
        mx = max(mx, r)
    return mx


if __name__ == "__main__":
    db = float(sys.argv[1]) if len(sys.argv) > 1 else 4.5
    mu = float(sys.argv[2]) if len(sys.argv) > 2 else 0.3
    sem = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    ciclos = int(sys.argv[4]) if len(sys.argv) > 4 else 55
    dch = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
    bar = (sys.argv[6] == "1") if len(sys.argv) > 6 else False
    r = correr(db, ciclos, mu, sem, verbose=False, d_chaflan=dch, barrido_carga=bar)
    r["d_chaflan"] = dch
    r["barrido_carga"] = bar
    print(json.dumps(r))
