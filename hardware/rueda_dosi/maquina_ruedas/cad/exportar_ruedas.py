# -*- coding: utf-8 -*-
# Exporta la maquina de ruedas: STL de cada pieza impresa (en orientacion de impresion) y STEP del ensamble con nombres y colores.
import os, math
import cadquery as cq
import maquina_ruedas as R

SAL = "out_ruedas"
os.makedirs(os.path.join(SAL, "impresion_3d"), exist_ok=True)
plano = lambda s: s.rotate((0, 0, 0), (1, 0, 0), 90)        # eje de la rueda (Y) -> Z: se imprimen planas
imp = {
    "R1_rueda_x3": plano(R.rueda()), "R2_carcasa_x3": plano(R.carcasa()), "R3_tapa_x3_PETG_transparente": plano(R.tapa()),
    "R4_aspa_x3": plano(R.aspa()), "R5_tolva_x3": R.tolva(), "R6_compuerta_x3": R.compuerta(), "R7_tubo_x3_o_acrilico": R.tubo(),
    "G_sensor_x3": R.M.sensor_local(), "J_brazo_x4": R.M.brazo_local(), "F_embudo": R.embudo(),
    "B_base_inferior": R.base_inferior(), "C_vaso": R.M.vaso(), "D_mezclador": R.M.mezclador(),
    "H_cubierta_inferior": R.M.cubierta_inferior_local(), "H2_boquilla_manguera": R.boquilla_manguera(),
    "I_barra_compuerta": R.M.barra_compuerta_local(0.0), "L_pata_x4": R.M.pata(0.0, 0.0),
}
for n, s in imp.items():
    bb = s.val().BoundingBox()
    s = s.translate((-bb.xmin, -bb.ymin, -bb.zmin))            # apoyada en la cama
    cq.exporters.export(s, os.path.join(SAL, "impresion_3d", n + ".stl"), tolerance=0.01, angularTolerance=0.1)
P = R.piezas()
col = {"R1": (0.93, 0.55, 0.15), "R2": (0.35, 0.39, 0.45), "R3": (0.75, 0.88, 0.97), "R4": (0.85, 0.45, 0.10), "R5": (0.42, 0.47, 0.53),
       "R6": (0.80, 0.82, 0.85), "R7": (0.80, 0.92, 1.00), "G_": (0.12, 0.43, 0.42), "mo": (0.17, 0.18, 0.21), "se": (0.18, 0.37, 0.82),
       "J_": (0.95, 0.65, 0.35), "to": (0.85, 0.86, 0.88), "F_": (0.80, 0.92, 1.00), "MD": (0.72, 0.60, 0.45), "pe": (0.75, 0.77, 0.80),
       "B_": (0.35, 0.39, 0.45), "C_": (0.70, 0.85, 0.95), "D_": (0.93, 0.55, 0.15), "ES": (0.10, 0.45, 0.25), "H_": (0.42, 0.47, 0.53),
       "I_": (0.93, 0.55, 0.15), "H2": (0.42, 0.47, 0.53), "L_": (0.55, 0.58, 0.62), "ma": (0.85, 0.95, 1.00), "va": (0.95, 0.95, 0.97)}
def color(n):
    if n.startswith("motor_DC"): return (0.95, 0.76, 0.19)
    if n.startswith("servo"): return col["se"]
    return col.get(n[:2], (0.6, 0.6, 0.6))
ens = cq.Assembly(name="mezcladora_ruedas")
for n, s in P.items():
    ens.add(s, name=n, color=cq.Color(*color(n)))
ens.save(os.path.join(SAL, "mezcladora_ruedas.step"))
print("listo:", len(imp), "STL,", len(P), "cuerpos en el STEP")
