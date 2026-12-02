# -*- coding: utf-8 -*-
# Prepara la version de ruedas para Fusion:
#  1. STEP del ensamble ya "de pie" (Y hacia arriba, como trabaja Fusion): (x, y, z) -> (x, z, -y).
#  2. Datos exactos de cada articulacion (circulo o cara plana de la pieza movil) medidos en el B-rep de CadQuery,
#     para que el script de Fusion encuentre la geometria y cree las uniones sin adivinar.
#  3. Escribe el script de Fusion mezcladora_ruedas_fusion.py con esos datos embebidos.
import json, math, os
import cadquery as cq
import maquina_ruedas as R

SAL = "out_ruedas_fusion"
os.makedirs(SAL, exist_ok=True)


def a_fusion(p):
    """Punto o vector del mundo de CadQuery (Z arriba, mm) al de Fusion (Y arriba, cm)."""
    x, y, z = p
    return [round(x / 10.0, 6), round(z / 10.0, 6), round(-y / 10.0, 6)]


def a_fusion_dir(v):
    x, y, z = v
    return [round(x, 6), round(z, 6), round(-y, 6)]


def circulo(solido, radio, normal, cerca=None):
    """Busca en el B-rep un borde circular de ese radio y normal (paralela); si hay varios, el mas cercano a 'cerca'."""
    n = cq.Vector(*normal).normalized()
    mejor, dmin = None, 1e9
    for e in solido.val().Edges():
        if e.geomType() != "CIRCLE" or abs(e.radius() - radio) > 0.02:
            continue
        c = e.arcCenter() if hasattr(e, "arcCenter") else e.Center()
        try:
            eje = e._geomAdaptor().Circle().Axis().Direction()
            ev = cq.Vector(eje.X(), eje.Y(), eje.Z())
        except Exception:
            continue
        if abs(abs(ev.dot(n)) - 1) > 1e-3:
            continue
        d = 0.0 if cerca is None else (c - cq.Vector(*cerca)).Length
        if d < dmin:
            mejor, dmin = c, d
    if mejor is None:
        raise RuntimeError("no hay circulo r=%.2f normal %s" % (radio, normal))
    return [mejor.x, mejor.y, mejor.z]


def cara_plana(solido, normal, elegir="max"):
    """Cara plana con esa normal (exterior); entre varias, la de mayor (o menor) proyeccion sobre la normal."""
    n = cq.Vector(*normal).normalized()
    cands = []
    for f in solido.val().Faces():
        if f.geomType() != "PLANE":
            continue
        fn = f.normalAt()
        if (fn - n).Length < 1e-3:
            c = f.Center()
            cands.append((c.dot(n), c, f.Area()))
    if not cands:
        raise RuntimeError("no hay cara con normal %s" % (normal,))
    cands.sort(key=lambda t: t[0])
    s, c, area = cands[-1] if elegir == "max" else cands[0]
    return [c.x, c.y, c.z]


P = R.piezas()
uniones = []
rot = lambda v, a: (v[0] * math.cos(math.radians(a)) - v[1] * math.sin(math.radians(a)), v[0] * math.sin(math.radians(a)) + v[1] * math.cos(math.radians(a)), v[2])
for ang, n in zip(R.ANG_MOD, "RGB"):
    eje_rueda = rot((0, 1, 0), ang)                          # eje Y local del modulo en el mundo
    centro_mod = (R.R_MOD * math.cos(math.radians(ang)), R.R_MOD * math.sin(math.radians(ang)), R.Z_EJE)
    loc = lambda p: tuple(a + b for a, b in zip(rot(p, ang), centro_mod))
    # rueda: borde del cubo R8 en y = -11.5
    c = circulo(P["R1_rueda_" + n], 8.0, eje_rueda, loc((0, -11.5, 0)))
    uniones.append({"nombre": "Giro_rueda_" + n, "tipo": "rev", "movil": "R1_rueda_" + n, "fija": "R2_carcasa_" + n,
                    "radio": 0.8, "centro": a_fusion(c), "normal": a_fusion_dir(eje_rueda), "eje_esperado": a_fusion_dir(eje_rueda)})
    c = circulo(P["R4_aspa_" + n], 1.65, eje_rueda, loc((R.PX, R.Y_G0, R.PZ)))
    uniones.append({"nombre": "Giro_aspa_" + n, "tipo": "rev", "movil": "R4_aspa_" + n, "fija": "R2_carcasa_" + n,
                    "radio": 0.165, "centro": a_fusion(c), "normal": a_fusion_dir(eje_rueda), "eje_esperado": a_fusion_dir(eje_rueda)})
    atras = rot((0, -1, 0), ang)
    c = cara_plana(P["R6_compuerta_" + n], atras, "max")
    uniones.append({"nombre": "Corredera_compuerta_" + n, "tipo": "desl", "movil": "R6_compuerta_" + n, "fija": "R2_carcasa_" + n,
                    "centro": a_fusion(c), "normal": a_fusion_dir(atras), "dir_abrir": a_fusion_dir(eje_rueda)})
    c = circulo(P["J_brazo_" + n], 1.2, (0, 0, 1), loc((R.X_SRV, R.Y_SRV, 76.0)))
    uniones.append({"nombre": "Giro_servo_" + n, "tipo": "rev", "movil": "J_brazo_" + n, "fija": "servo_SG90_" + n,
                    "radio": 0.12, "centro": a_fusion(c), "normal": a_fusion_dir((0, 0, 1)), "eje_esperado": a_fusion_dir((0, 0, 1))})
# bloque inferior
c = circulo(P["D_mezclador"], 4.0, (0, 0, 1), (0, 0, R.M.Z_MOTOR_TOP + R.OFF + 30))
uniones.append({"nombre": "Giro_mezclador", "tipo": "rev", "movil": "D_mezclador", "fija": "B_base_inferior",
                "radio": 0.4, "centro": a_fusion(c), "normal": a_fusion_dir((0, 0, 1)), "eje_esperado": a_fusion_dir((0, 0, 1))})
ga = R.M.ANG_GATE
hacia_centro = (-math.cos(math.radians(ga)), -math.sin(math.radians(ga)), 0.0)
c = cara_plana(P["I_barra_compuerta"], hacia_centro, "max")
uniones.append({"nombre": "Corredera_compuerta_4", "tipo": "desl", "movil": "I_barra_compuerta", "fija": "H_cubierta_inferior",
                "centro": a_fusion(c), "normal": a_fusion_dir(hacia_centro), "dir_abrir": a_fusion_dir(hacia_centro)})
cj = R.M.rot_xy(R.M.X_PIN0, R.M.SV_Y, ga)
c = circulo(P["J_brazo_4"], 1.2, (0, 0, 1), (cj[0], cj[1], R.M.Z_GATE_DECK + R.OFF + 18.5))
uniones.append({"nombre": "Giro_servo_4", "tipo": "rev", "movil": "J_brazo_4", "fija": "servo_SG90_4",
                "radio": 0.12, "centro": a_fusion(c), "normal": a_fusion_dir((0, 0, 1)), "eje_esperado": a_fusion_dir((0, 0, 1))})

datos = {
    "uniones": uniones,
    "paso_alveolo_grados": 360.0 / R.N_ALV, "relacion_aspa": R.Z_G / R.Z_P,
    "compuerta": {"carrera_mm": R.CARRERA_C, "r_brazo": R.R_HORN_C, "phi_cerrada": -R.PHI_C, "phi_abierta": R.PHI_C},
    "compuerta4": {"carrera_mm": R.M.CARRERA_G, "r_brazo": R.M.R_HORN, "phi_ensamble": 0.0, "phi_cerrada": R.M.PHI_G, "phi_abierta": -R.M.PHI_G,
                    "desp_ensamble_mm": -R.M.CARRERA_G / 2},
    "alveolos_hasta_salida": 25,
    # piezas compradas que giran con la pieza impresa: grupo rigido en Fusion
    "rigidos": [[m + "_" + n, e + "_" + n] for n in "RGB" for m, e in (("R1_rueda", "eje_NEMA17"), ("J_brazo", "horn_SG90"))]
               + [["D_mezclador", "eje_motor_DC"], ["J_brazo_4", "horn_SG90_4"]],
}
print(json.dumps(uniones, indent=1)[:1500])

# STEP de pie
ens = cq.Assembly(name="mezcladora_ruedas")
COL = {"R1": (0.93, 0.55, 0.15), "R2": (0.35, 0.39, 0.45), "R3": (0.75, 0.88, 0.97), "R4": (0.85, 0.45, 0.10), "R5": (0.42, 0.47, 0.53),
       "R6": (0.80, 0.82, 0.85), "R7": (0.80, 0.92, 1.00), "G_": (0.12, 0.43, 0.42), "mo": (0.17, 0.18, 0.21), "J_": (0.95, 0.65, 0.35),
       "to": (0.85, 0.86, 0.88), "F_": (0.80, 0.92, 1.00), "MD": (0.72, 0.60, 0.45), "pe": (0.75, 0.77, 0.80), "B_": (0.35, 0.39, 0.45),
       "C_": (0.70, 0.85, 0.95), "D_": (0.93, 0.55, 0.15), "ES": (0.10, 0.45, 0.25), "H_": (0.42, 0.47, 0.53), "I_": (0.93, 0.55, 0.15),
       "H2": (0.42, 0.47, 0.53), "L_": (0.55, 0.58, 0.62), "ma": (0.85, 0.95, 1.00), "va": (0.95, 0.95, 0.97)}
def color(n):
    if n.startswith("motor_DC"): return (0.95, 0.76, 0.19)
    if n.startswith("servo"): return (0.18, 0.37, 0.82)
    if n.startswith("eje_"): return (0.78, 0.80, 0.83)
    if n.startswith("horn"): return (0.96, 0.96, 0.96)
    return COL.get(n[:2], (0.6, 0.6, 0.6))
for n, s in P.items():
    ens.add(s.rotate((0, 0, 0), (1, 0, 0), -90), name=n, color=cq.Color(*color(n)))
ens.save(os.path.join(SAL, "mezcladora_ruedas.step"))

plantilla = open("plantilla_fusion_ruedas.py", encoding="utf-8").read()
open(os.path.join(SAL, "mezcladora_ruedas_fusion.py"), "w", encoding="utf-8").write(plantilla.replace("__DATOS__", json.dumps(datos, indent=1)))
open(os.path.join(SAL, "mezcladora_ruedas_fusion.manifest"), "w", encoding="utf-8").write(json.dumps({
    "autodeskProduct": "Fusion", "type": "script", "author": "santiagopar9", "description": {"": "Mezcladora de ruedas: ensamble con uniones y animacion"},
    "supportedOS": "windows|mac", "editEnabled": True}, indent=1))
print("listo")
