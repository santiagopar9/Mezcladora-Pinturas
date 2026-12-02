# -*- coding: utf-8 -*-
# Simulacion fisica (MuJoCo) del vaso de mezcla de la maquina v3: 50 pepitas, mezcla de 5 s con la compuerta
# cerrada y luego vaciado (compuerta abierta + mezclador empujando + espera). Cuenta cuantas pepitas salen
# por el orificio D7 del piso (R 16) y cuantas quedan. Geometria de maquina_v3.py (mm); la simulacion usa metros.
import math, sys, json
import numpy as np
import mujoco
from sim_corredera import caja_xml, anillo_xml, placa_con_agujero, MM

V_ID, V_H, V_FONDO = 44.0, 40.0, 3.0
R_GATE, D_GATE = 18.5, 7.0          # v3: orificio de salida pegado a la pared (las pepitas giran junto a la pared)
ANG_GATE = 270.0
R_ASPA = 20.5
Z_PISO = 0.0                 # cara superior del piso del vaso (en la maquina es z = -46)
Z_ASPA0, Z_ASPA1 = 2.0, 20.0  # aspas de 2 a 20 mm sobre el piso
D_PEP = 4.05


def modelo(n_pep=50, mu=0.3, semilla=0, r_gate=R_GATE):
    est = 'contype="2" conaffinity="1" rgba="0.7 0.85 0.95 0.4"'
    gx, gy = r_gate * math.cos(math.radians(ANG_GATE)), r_gate * math.sin(math.radians(ANG_GATE))
    x = ['<mujoco model="vaciado">', '<compiler angle="radian"/>',
         '<option timestep="0.0002" gravity="0 0 -9.81" integrator="implicitfast" cone="elliptic" impratio="5"/>',
         '<default><geom friction="%.2f 0.002 0.0001" solref="0.0005 1" solimp="0.95 0.99 0.0001"/></default>' % mu,
         '<worldbody>']
    # piso del vaso (3 mm) con el orificio de la compuerta y el agujero central del eje (tapado por el cubo)
    x.append(placa_con_agujero("piso", -30, 30, -30, 30, -V_FONDO, Z_PISO, gx, gy, D_GATE / 2, est))
    # pared del vaso: anillo de 32 cajas, radio interior 22
    x.append(anillo_xml("pared", 0, 0, V_ID / 2, 2.0, -V_FONDO, V_H, 32, est))
    x.append(caja_xml("tapa", -30, 30, -30, 30, V_H + 1, V_H + 3, est))      # la cubierta A queda 1 mm sobre el borde del vaso
    # piso de captura (vaso final) bajo el orificio
    x.append(caja_xml("captura", -40, 40, -40, 40, -62, -60, est))
    # compuerta: placa deslizante bajo el piso (0.5 mm de luz), se aparta en x al abrir
    x.append('<body name="compuerta" pos="0 0 0"><joint name="jg" type="slide" axis="1 0 0" damping="0.5" armature="0.01"/>')
    x.append(caja_xml("gate", gx - 8, gx + 8, gy - 8, gy + 8, -V_FONDO - 0.5 - 5, -V_FONDO - 0.5, 'contype="2" conaffinity="1" rgba="0.95 0.55 0.15 1" mass="0.001"'))
    x.append('</body>')
    # mezclador: cubo D8 + dos aspas de 3 mm en cruz, gira sobre z
    x.append('<body name="mezclador" pos="0 0 0"><joint name="jm" type="hinge" axis="0 0 1" damping="0.001" armature="0.0001"/>')
    me = 'contype="2" conaffinity="1" rgba="0.93 0.55 0.15 1" mass="0.003"'
    x.append('<geom type="cylinder" size="%.6f %.6f" pos="0 0 %.6f" %s/>' % (4 * MM, (Z_ASPA1 + 1) / 2 * MM, (Z_ASPA1 + 1) / 2 * MM, me))
    x.append(caja_xml("aspa1", -R_ASPA, R_ASPA, -1.5, 1.5, Z_ASPA0, Z_ASPA1, me))
    x.append(caja_xml("aspa2", -1.5, 1.5, -R_ASPA, R_ASPA, Z_ASPA0, Z_ASPA1, me))
    x.append('</body>')
    rng = np.random.default_rng(semilla)
    pts = []
    while len(pts) < n_pep:   # pepitas repartidas al azar (como si acabaran de caer de los tres orificios), en capas
        r = rng.uniform(5, V_ID / 2 - 2.2)
        a = rng.uniform(0, 2 * math.pi)
        z = 2.1 + 4.3 * (len(pts) // 18) + rng.uniform(0, 1)
        p = (r * math.cos(a), r * math.sin(a), z)
        lejos_aspas = abs(p[0]) > 3.8 and abs(p[1]) > 3.8          # no nacer encima de las aspas (en cruz sobre x e y)
        if lejos_aspas and all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2 > 4.3 ** 2 for q in pts):
            pts.append(p)
    for k, p in enumerate(pts):
        x.append('<body name="p%d" pos="%.6f %.6f %.6f"><freejoint/><geom type="sphere" size="%.6f" mass="0.0001" contype="1" conaffinity="3" rgba="0.2 0.4 0.9 1"/></body>' % (
            k, p[0] * MM, p[1] * MM, p[2] * MM, D_PEP / 2 * MM))
    x.append('</worldbody><actuator>')
    x.append('<velocity name="motor" joint="jm" kv="0.02" forcerange="-0.08 0.08"/>')      # par maximo 0.08 N m (motor TT ~0.8 kgf cm, SUPUESTO)
    x.append('<position name="servo_g" joint="jg" kp="4000" kv="10" forcerange="-22 22"/>')
    x.append('</actuator></mujoco>')
    return "\n".join(x)


def correr(rpm=150.0, mu=0.3, semilla=0, t_mezcla=5.0, t_vaciado=6.0, t_espera=1.5, r_gate=R_GATE):
    m = mujoco.MjModel.from_xml_string(modelo(50, mu, semilla, r_gate))
    d = mujoco.MjData(m)
    ids = np.array([mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "p%d" % i) for i in range(50)])
    w = rpm * 2 * math.pi / 60
    def fase(t, motor, abierta):
        for _ in range(int(t / m.opt.timestep)):
            d.ctrl[0] = w if motor else 0.0
            d.ctrl[1] = 16 * MM if abierta else 0.0      # la placa se aparta 16 mm: el orificio queda libre
            mujoco.mj_step(m, d)
    fase(0.5, False, False)                      # asentamiento
    fase(t_mezcla, True, False)
    z = d.xpos[ids, 2] / MM
    salidas_en_mezcla = int(np.sum(z < -V_FONDO - 6))
    fuera_vaso = int(np.sum(np.hypot(d.xpos[ids, 0], d.xpos[ids, 1]) / MM > V_ID / 2 + 3))
    fase(0.6, False, True)                       # la compuerta se abre despacio (~0.6 s)
    fase(t_vaciado, True, True)
    fase(t_espera, False, True)
    z = d.xpos[ids, 2] / MM
    return {"rpm": rpm, "mu": mu, "semilla": semilla, "r_gate": r_gate, "salidas": int(np.sum(z < -V_FONDO - 6)),
            "quedan_en_vaso": int(np.sum(z > -V_FONDO - 1)), "salieron_durante_mezcla": salidas_en_mezcla,
            "fuera_del_vaso_en_mezcla": fuera_vaso, "vel_motor_rpm_final": None}


if __name__ == "__main__":
    rpm = float(sys.argv[1]) if len(sys.argv) > 1 else 150
    mu = float(sys.argv[2]) if len(sys.argv) > 2 else 0.3
    sem = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    rg = float(sys.argv[4]) if len(sys.argv) > 4 else R_GATE
    tv = float(sys.argv[5]) if len(sys.argv) > 5 else 6.0
    print(json.dumps(correr(rpm, mu, sem, t_vaciado=tv, r_gate=rg)))
