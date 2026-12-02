# -*- coding: utf-8 -*-
# Simulacion fisica (MuJoCo) del dosificador v3 con ALIMENTACION EN FILA: las pepitas esperan en una columna
# (tubo D5.0, una sola fila) justo encima del bolsillo. La pepita de abajo siempre queda centrada sobre el bolsillo,
# asi que no se forman "jaulas" como en la tolva ancha (D12) de la v2, que dejaba ciclos vacios.
# Barra de 4.4 mm: la pepita del bolsillo (4.05) queda 0.35 mm bajo la cara superior y la de encima casi no entra.
# Mide por ciclo: pepitas que cruzan el haz IR, dobles, vacios, fuerza maxima del servo (atasco = fuerza al limite).
import math, sys, json
import numpy as np
import mujoco
from sim_corredera import caja_xml, anillo_xml, placa_con_agujero, MM

D_PEP = 4.05
R_DESC, D_DESC = 16.0, 7.0
X_CARGA, CARRERA = 28.0, 12.0
W_COR = 12.0
X_BLQ0, X_BLQ1, W_BLQ = 19.0, 37.0, 20.0
SEN_ID, SEN_Z_BOT, SEN_Z_HAZ = 5.0, -23.0, -14.0
R_HORN = 10.0
PHI_MAX = math.degrees(math.asin(CARRERA / 2 / R_HORN))


def modelo(e_cor=4.4, d_bolsillo=4.5, d_fila=5.0, n_pep=55, mu=0.3, semilla=0):
    est = 'contype="2" conaffinity="1" rgba="0.7 0.7 0.75 1"'
    z_techo0 = e_cor + 0.5
    z_techo1 = z_techo0 + 2.0
    x = ['<mujoco model="columna">', '<compiler angle="radian"/>',
         '<option timestep="0.0002" gravity="0 0 -9.81" integrator="implicitfast" cone="elliptic" impratio="5"/>',
         '<default><geom friction="%.2f 0.002 0.0001" solref="0.0005 1" solimp="0.95 0.99 0.0001"/></default>' % mu,
         '<worldbody>']
    x.append(placa_con_agujero("cub", 0, 70, -20, 20, -5, 0, R_DESC, 0, D_DESC / 2, est))
    x.append(anillo_xml("sen", R_DESC, 0, SEN_ID / 2, 1.5, SEN_Z_BOT, -5, 16, est))
    x.append(caja_xml("piso", -20, 60, -30, 30, -62, -60, est))
    yw = (W_COR + 0.5) / 2
    x.append(caja_xml("pared1", X_BLQ0, X_BLQ1, yw, W_BLQ / 2, 0, z_techo0, est))
    x.append(caja_xml("pared2", X_BLQ0, X_BLQ1, -W_BLQ / 2, -yw, 0, z_techo0, est))
    # techo con agujero D5 y tubo de fila D5 del mismo diametro (sin escalones)
    x.append(placa_con_agujero("techo", X_BLQ0, X_BLQ1, -W_BLQ / 2, W_BLQ / 2, z_techo0, z_techo1, X_CARGA, 0, d_fila / 2, est))
    largo = n_pep * 4.1 + 10
    x.append(anillo_xml("tubo", X_CARGA, 0, d_fila / 2, 1.5, z_techo1, z_techo1 + largo, 16, est))
    x.append('<body name="barra"><joint name="jx" type="slide" axis="1 0 0" damping="0.5" armature="0.01"/>')
    bar = 'contype="2" conaffinity="1" rgba="0.95 0.55 0.15 1" mass="0.0005"'
    x.append(placa_con_agujero("bar", 19, 62, -W_COR / 2, W_COR / 2, 0.05, e_cor, X_CARGA, 0, d_bolsillo / 2, bar))
    x.append('</body>')
    rng = np.random.default_rng(semilla)
    for k in range(n_pep):     # columna con pequenos desplazamientos al azar (la fila real hace zigzag)
        jx, jy = rng.uniform(-0.3, 0.3, 2)
        x.append('<body name="p%d" pos="%.6f %.6f %.6f"><freejoint/><geom type="sphere" size="%.6f" mass="0.0001" contype="1" conaffinity="3"/></body>' % (
            k, (X_CARGA + jx) * MM, jy * MM, (z_techo1 + 3 + k * 4.3) * MM, D_PEP / 2 * MM))
    x.append('</worldbody><actuator><position name="servo" joint="jx" kp="4000" kv="10" forcerange="-22 22"/></actuator></mujoco>')
    return "\n".join(x)


def x_corredera(phi):
    return (-CARRERA / 2 + R_HORN * math.sin(math.radians(phi))) * MM


def correr(ciclos=55, **kw):
    n_pep = kw.get("n_pep", 55)
    m = mujoco.MjModel.from_xml_string(modelo(**kw))
    d = mujoco.MjData(m)
    ids = np.array([mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "p%d" % i) for i in range(n_pep)])
    VEL = 600.0
    st = {"phi": PHI_MAX, "fmax": 0.0}
    cruzo = np.zeros(n_pep, dtype=bool)
    cruces = []

    def avanzar(obj, t):
        for _ in range(int(round(t / m.opt.timestep))):
            st["phi"] += max(-VEL * m.opt.timestep, min(VEL * m.opt.timestep, obj - st["phi"]))
            d.ctrl[0] = x_corredera(st["phi"])
            mujoco.mj_step(m, d)
            st["fmax"] = max(st["fmax"], abs(d.actuator_force[0]))
            z = d.xpos[ids, 2] / MM
            for i in np.where((z < SEN_Z_HAZ) & (~cruzo))[0]:
                cruzo[i] = True
                cruces.append((d.time, int(i)))

    avanzar(PHI_MAX, 2.0)                 # la columna baja y se asienta
    por_ciclo, fuerzas, retrasos = [], [], []
    for c in range(ciclos):
        n0 = len(cruces)
        st["fmax"] = 0.0
        avanzar(PHI_MAX, 0.08)            # espera corta en carga (la pepita cae 4 mm en ~30 ms)
        t_desc = d.time
        avanzar(-PHI_MAX, 0.2)
        avanzar(-PHI_MAX, 0.25)
        avanzar(PHI_MAX, 0.2)
        por_ciclo.append(len(cruces) - n0)
        fuerzas.append(round(st["fmax"], 3))
        for tc, _ in cruces[n0:]:
            retrasos.append(round((tc - t_desc) * 1000, 1))
        if len(cruces) >= n_pep - 1:
            break
    r = v = 0
    for n in por_ciclo:
        r = r + 1 if n == 0 else 0
        v = max(v, r)
    ts = sorted(t for t, _ in cruces)
    return {**{k: kw[k] for k in kw}, "ciclos": len(por_ciclo), "entregadas": len(cruces), "dobles": sum(n >= 2 for n in por_ciclo),
            "vacios": sum(n == 0 for n in por_ciclo), "max_vacios_seguidos": v, "fuerza_max_N": max(fuerzas),
            "fuerza_mediana_N": float(np.median(fuerzas)), "retraso_ms": [min(retrasos), max(retrasos)] if retrasos else None,
            "sep_min_ms": round(float(np.min(np.diff(ts))) * 1000, 1) if len(ts) > 1 else None, "por_ciclo": por_ciclo}


if __name__ == "__main__":
    kw = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    ciclos = kw.pop("ciclos", 55)
    print(json.dumps(correr(ciclos, **kw)))
