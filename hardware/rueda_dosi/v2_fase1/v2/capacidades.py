# -*- coding: utf-8 -*-
"""
Capacidad de las camaras de retencion, del vaso final y tiempo de dosificacion segun la masa por pepita.
La masa NO esta medida: la unica lectura es 0,01 g (una pepita, resolucion de balanza desconocida). Se barre un rango.
Todo es CALCULO (estimado), no verificacion fisica.
"""
import math
import params_v2 as P

D = P.v("pep_D_ext")
EMP = P.v("empaque_volumetrico")
V_BULK = P.volumen_a_granel_por_pepita(D, EMP)           # mm3 de volumen a granel por pepita (envolvente esferica / empaque)
MARGEN = P.v("margen_camara")
CAM_ID = P.v("camara_ID")
V_VASO = math.pi / 4 * P.v("vaso_ID") ** 2 * P.v("vaso_prof")   # mm3, 14,1 ml
LLENADO_MAX = 0.80                                          # fraccion util del vaso (no al ras)
FULL_STEPS_REV = P.v("byj_medios_pasos_vuelta_nom") / 2.0   # 2048 pasos completos por vuelta de salida (nominal)
N_ALV = P.v("N_alv")


def fila(m, ID=CAM_ID):
    n_nom = 5.00 / m                                  # pepitas para 5,00 g
    n_max = 5.10 / m                                  # limite superior de la ventana
    V_cam = n_max * V_BULK * (1 + MARGEN)             # mm3
    h = V_cam / (math.pi / 4 * ID ** 2)
    n_en_vaso = LLENADO_MAX * V_VASO / V_BULK         # pepitas que caben en el vaso final
    g_en_vaso = n_en_vaso * m
    V_vaso_necesario = n_max * V_BULK / LLENADO_MAX
    vueltas = n_nom / N_ALV
    t120 = vueltas * FULL_STEPS_REV / 120.0           # s a 120 pasos completos/s (frecuencia del dato de par)
    t600 = vueltas * FULL_STEPS_REV / 600.0           # s a 600 pasos completos/s (limite en vacio del datasheet; con carga sin verificar)
    return dict(m=m, n_nom=n_nom, V_cam_ml=V_cam / 1000, h_cam=h, h_cam_ID40=V_cam / (math.pi / 4 * 40 ** 2),
                n_vaso=n_en_vaso, g_vaso=g_en_vaso, V_vaso_nec_ml=V_vaso_necesario / 1000, vueltas=vueltas, t120=t120, t600=t600)


MASAS = [0.005, 0.0075, 0.01, 0.0125, 0.015, 0.02, 0.03, 0.04, 0.05]

if __name__ == "__main__":
    print("D_ext de diseno %.2f mm -> volumen envolvente %.1f mm3; a granel por pepita %.1f mm3 (empaque %.2f)" % (D, P.volumen_pepita_envolvente(D), V_BULK, EMP))
    print("sensibilidad al diametro: " + ", ".join("D=%.2f -> %.1f mm3/pepita" % (d, P.volumen_a_granel_por_pepita(d)) for d in (4.01, 4.25, 4.5)))
    print("vaso final: %.0f mm3 = %.2f ml; util al %d %% = %.0f pepitas" % (V_VASO, V_VASO / 1000, LLENADO_MAX * 100, LLENADO_MAX * V_VASO / V_BULK))
    print()
    print("| m por pepita (g) | pepitas para 5,00 g | camara +20 % (ml) | alto camara ID28 (mm) | alto camara ID40 (mm) | g que caben en vaso 14,1 ml (80 %) | vaso necesario (ml) | vueltas de rueda | t a 120 Hz (s) | t a 600 Hz (s) |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for m in MASAS:
        r = fila(m)
        print("| %.4f | %.0f | %.1f | %.0f | %.0f | %.2f | %.1f | %.1f | %.0f | %.0f |" % (r["m"], r["n_nom"], r["V_cam_ml"], r["h_cam"], r["h_cam_ID40"], r["g_vaso"], r["V_vaso_nec_ml"], r["vueltas"], r["t120"], r["t600"]))
    # verificacion cruzada: segundo metodo para m = 0,01 (volumen total por conteo directo)
    n = 5.10 / 0.01
    V2 = n * (math.pi / 6 * D ** 3) / EMP * 1.2
    print("\nVerificacion cruzada m=0,01: %.1f ml (formula directa) contra %.1f ml (tabla)" % (V2 / 1000, fila(0.01)["V_cam_ml"]))
    print("masa maxima que cabe en el vaso final = %.2f g con m=0,01" % fila(0.01)["g_vaso"])
