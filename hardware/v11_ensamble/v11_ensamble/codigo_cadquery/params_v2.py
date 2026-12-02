# -*- coding: utf-8 -*-
"""
mezcladora_pinturas_mini_v2 - TABLA UNICA DE PARAMETROS (mm, g, grados, salvo que se indique otra unidad).

Estado de cada dato (columna 'est'):
  M = medido por Santiago (calibrador/balanza). Ojo: son medidas puntuales o aproximadas.
  N = nominal de datasheet o de la orden de diseno (no verificado en la unidad real).
  P = provisional: valor de trabajo que NO es una medida; hay que sustituirlo.
  X = pendiente de medir (no se inventa; el valor numerico, si existe, es solo un marcador).
  D = derivado por formula de otros parametros.

Convencion de holguras (skill 'tolerancias'): DIAMETRALES, es decir se suman al diametro o a la dimension total del
alojamiento: dim_agujero = dim_nominal_de_la_pieza_que_entra + holgura.
"""
import math

# ----------------------------------------------------------------------------------------------------------------
# Cada entrada: nombre -> (valor, unidad, estado, nota)
T = {}


def par(nombre, valor, unidad, est, nota=""):
    T[nombre] = (valor, unidad, est, nota)
    return valor


# ---------------- Pepita (redonda, con agujero central) ----------------
par("pep_D_calibre", 4.01, "mm", "M", "una sola pepita con calibrador; no es maximo ni promedio")
par("pep_D_fila20", 4.25, "mm", "P", "fila de 20 = cerca de 85 mm (aprox.) / 20; incluye holgura de la fila, no es diametro")
par("pep_L_ensartada", 3.8, "mm", "P", "20 ensartadas = cerca de 76 mm (aprox.) / 20; longitud proyectada, no diametro")
par("pep_D_ext", 4.01, "mm", "N", "DIAMETRO EXTERIOR DE DISENO CONFIRMADO por Santiago (v8): igual para R, G y B")
par("pep_t", 4.01, "mm", "N", "pepita esferica: espesor = diametro de diseno (v8)")
par("pep_d_agujero", 0.5, "mm", "N", "agujero central: MAXIMO 0,5 mm (confirmado v8); no entra en ninguna cota de canal")
par("pep_masa_lectura", 0.1, "g", "N", "masa nominal 0,10 g por pepita, confirmada v8 (50 pepitas = 5 g)")
par("m_R", None, "g", "X", "masa media de la pepita roja: pendiente (pesar 100 y dividir)")
par("m_G", None, "g", "X", "masa media de la pepita verde: pendiente")
par("m_B", None, "g", "X", "masa media de la pepita azul: pendiente")
par("m_escenario", 0.1, "g", "P", "masa de trabajo SOLO para calcular capacidades; igual a la lectura puntual provisional, sin validar")
par("empaque_volumetrico", 0.60, "-", "P", "fraccion de volumen ocupada por pepitas sueltas (vertido); supuesto tipico de esferas")
par("masa_objetivo", 5.00, "g", "N", "lote neto")
par("masa_tol", 0.10, "g", "N", "+-0,10 g (2 %)")

# ---------------- Holguras de impresion (diametrales; misma impresora y PLA del carro) ----------------
par("hol_press", 0.075, "mm", "N", "ajuste a presion")
par("hol_movil", 0.25, "mm", "N", "movil / deslizante")
par("hol_servo", 0.175, "mm", "N", "alojamiento de servo y rodamiento")
par("d_M3_pasa", 3.4, "mm", "N", "agujero pasante M3")
par("d_M3_rosca", 2.85, "mm", "N", "rosca directa M3 en PLA")
par("material", "PLA, misma impresora/configuracion del carro", "", "N", "marca de la PLA no registrada")

# ---------------- Rueda ----------------
par("N_alv", 25, "-", "N", "alveolos por rueda (v9: 25, pedido de Santiago 26/10/2026 para reducir tamano y costo)")
par("paso_ang", 360.0 / 40, "deg", "D", "9 grados por alveolo")
par("pared_min", 1.2, "mm", "N", "pared minima entre alveolos (imprimible)")
par("fondo_ciego", 1.2, "mm", "N", "fondo integrado de cada alveolo (cierra el escape axial)")
par("canales_cupon", [4.5, 4.7, 4.9, 5.1], "mm", "N", "anchos de canal a probar con pepitas reales")
par("radios_comparados", [36.0, 38.8, 40.2], "mm", "N", "R_C (radio del fondo del alveolo) a comparar")
par("ancho_rueda", 6.0, "mm", "P", "espesor axial del disco de la rueda; la pepita (t) debe caber con holgura")

# ---------------- Motor de dosificacion 28BYJ-48 (datasheet Kiatronics, dibujo) ----------------
par("byj_D_cuerpo", 28.0, "mm", "N", "")
par("byj_L_cuerpo", 19.0, "mm", "N", "cuerpo, sin eje")
par("byj_eje_D", 5.0, "mm", "N", "eje, tolerancia -0,1")
par("byj_eje_planos", 3.0, "mm", "N", "distancia entre planos del eje, tolerancia -0,1")
par("byj_eje_L", 10.0, "mm", "N", "largo del eje +-0,5 desde el resalte")
par("byj_planos_L", 6.0, "mm", "N", "largo de la parte con planos +-0,2")
par("byj_resalte_D", 9.0, "mm", "N", "resalte circular alrededor del eje")
par("byj_resalte_h", 1.5, "mm", "N", "")
par("byj_eje_desfase", 8.0, "mm", "N", "el eje esta 8 mm desplazado del centro del cuerpo, hacia el lado opuesto al conector")
par("byj_orejas_sep", 35.0, "mm", "N", "entre centros de los dos agujeros, +-0,2; los agujeros estan en la linea del centro del cuerpo")
par("byj_orejas_d", 4.2, "mm", "N", "agujero de oreja, +0,15")
par("byj_orejas_R", 3.5, "mm", "N", "radio exterior de cada oreja")
par("byj_conector_ancho", 14.6, "mm", "N", "caja del conector, +0,2")
par("byj_conector_dist", 17.0, "mm", "N", "del centro del cuerpo al extremo de la caja del conector")
par("byj_reduccion_nominal", 64.0, "-", "N", "1/64 (nominal); la reduccion real exacta NO figura en el datasheet")
par("byj_medios_pasos_vuelta_nom", 4096, "-", "N", "5,625/64 grados por paso completo; 8 fases por vuelta del rotor")
par("byj_par_nominal", 34.3, "mN*m", "N", "par de arranque a 120 Hz; el par con pepitas esta sin verificar")
par("byj_pasos_vuelta_medidos", None, "-", "X", "contar en la unidad real")

# ---------------- Servo SG90 UNICO: compuerta de salida del mezclador hacia el vaso desmontable (dimensiones SIN CONFIRMAR) ----------------
par("sg_cuerpo_w", 12.2, "mm", "N", "ancho del cuerpo: fichas aportadas dan 11,8 y 12,2; se usa el mayor")
par("sg_cuerpo_l", 23.1, "mm", "N", "largo del cuerpo: fichas dan 22,2 y 23,1; se usa el mayor")
par("sg_orejas_l", 32.5, "mm", "P", "largo con orejas: ficha dice 31 (cota ambigua); tipico 32,5; medir")
par("sg_altura_total", 29.0, "mm", "N", "altura con eje segun una de las fichas (1,14 in); la otra ficha da 31 sin aclarar eje")
par("sg_eje_desde_extremo", 6.0, "mm", "P", "distancia del eje de salida al extremo del cuerpo; no figura en las fichas")
par("sg_horn_sobre_cuerpo", 3.6, "mm", "P", "cara inferior del brazo sobre la cara superior del cuerpo; medir")
par("sg_pulso_us", "500-2400", "us", "N", "ancho de pulso de la ficha; recorrido 180 grados")
par("sg_par_kgcm", 1.8, "kgf*cm", "N", "par de bloqueo a 4,8 V")
par("sg_oreja_t", 2.5, "mm", "P", "espesor de las orejas")
par("sg_h_cuerpo", 22.7, "mm", "P", "altura del cuerpo sin eje (hasta la cara de las orejas es ~16)")
par("sg_orejas_d", 2.0, "mm", "P", "agujero de oreja")
par("sg_brazo_R", 10.0, "mm", "P", "radio de la bocina usada")
par("sg_carrera_salida", 10.0, "mm", "D", "carrera de la placa: hueco D8 + 2 mm; antes 7 mm no alcanzaba a destapar un orificio D8")
par("gate_orificio_D", 8.0, "mm", "P", "orificio de salida del vaso mezclador (2 pepitas de lado)")
par("gate_horn_R", 9.0, "mm", "P", "radio del pasador del brazo; phi = asin(carrera/2/R)")

# ---------------- Sensores ----------------
par("ky003_w", 15.0, "mm", "N", "ancho de la placa KY-003 (ficha/imagen aportada: 15 mm)")
par("ky003_l", 18.8, "mm", "N", "largo de la placa KY-003 segun imagen aportada (la orden decia 18,5)")
par("ky003_chip_ref", "A3141 (texto ficha Joy-IT) / 3144 (foto)", "", "X", "confirmar referencia del Hall en la unidad real; no cambia la geometria")
par("ky003_agujeros_d", 3.0, "mm", "P", "dos agujeros de montaje en la esquina del lado del chip (leido de la imagen, sin cota)")
par("ky003_t", 1.6, "mm", "P", "espesor de la placa; medir")
par("ky003_chip_h", 5.0, "mm", "P", "altura del Hall 3144UA sobre la placa; medir")
par("ky003_chip_w", 4.1, "mm", "P", "ancho del encapsulado; medir")
par("ky003_pines_alto", 8.0, "mm", "P", "pines + conector; medir")
par("iman_D", 12.0, "mm", "N", "iman de neodimio de 12 mm (Santiago, v10); bolsillo directo en la rueda")
par("iman_t", 2.0, "mm", "N", "espesor del iman entre 1,5 y 2 mm (Santiago, v10): se disena para 2,0 (bolsillo a ras); con 1,5 queda 0,5 mm hundido y el entrehierro al Hall sube de 1,5 a 2,0 mm")
par("ir_led_D", 3.0, "mm", "P", "emisor/receptor IR de 3 mm para la barrera (5 mm como alternativa)")
par("barrera_tubo_ID", 6.0, "mm", "P", "tubo de caida en el sensor de paso; > pepita + holgura")

# ---------------- Mezclador y vaso ----------------
par("rb_L", 70.5, "mm", "N", "RB04M022 envolvente (texto de la ficha); dibujo: 69,99")
par("rb_L_dib", 69.99, "mm", "N", "largo total segun dibujo acotado")
par("rb_ancho_dib", 22.35, "mm", "N", "ancho del cuerpo (vista lateral del dibujo)")
par("rb_espesor_dib", 20.96, "mm", "N", "espesor del cuerpo del dibujo")
par("rb_reductora_L", 31.17, "mm", "N", "longitud de la caja reductora desde el extremo con eje")
par("rb_eje_D", 6.99, "mm", "N", "diametro del cubo del eje de salida (dibujo, Ø6,99)")
par("rb_eje_sobresale", 4.83, "mm", "N", "proyeccion del eje de salida por un lado; el otro lado ~5,83 segun dibujo (lectura a confirmar)")
par("rb_agujero_montaje", 2.64, "mm", "N", "2 agujeros pasantes Ø2,64 en la caja")
par("rb_torque_6V", "5500 mg*cm (= 0,54 N*cm)", "", "N", "ficha: 3200 mg*cm a 3 V; solo es dato de ficha, sin verificar bajo carga")
par("rb_W", 27.0, "mm", "N", "")
par("rb_H", 23.0, "mm", "N", "")
par("rb_V", 6.0, "V", "N", "no alimentar a 12 V")
par("rb_rpm_sin_carga", 240, "rpm", "N", "ficha aportada; torque con unidades ambiguas: sin verificar")
par("mez_rpm", 36, "rpm", "N", "objetivo en el eje de salida (15 % de la velocidad sin carga)")
par("mez_t", 5.0, "s", "N", "")
par("luz_embudo_mezclador", 8.0, "mm", "N", "paso libre minimo entre pico del embudo y parte alta del mezclador")
par("vaso_ID", 30.0, "mm", "N", "vaso final")
par("vaso_prof", 20.0, "mm", "N", "")
par("vaso_pared", 1.5, "mm", "N", "")
par("vaso_fondo", 2.0, "mm", "N", "")
par("H_objetivo", 300.1, "mm", "N", "altura total maxima de referencia; si no cabe se presenta alternativa mas alta")

# ---------------- Arquitectura (rev. 4): cada rueda descarga DIRECTO al mezclador por su canaleta ----------------
par("n_motores_paso", 3, "-", "N", "un 28BYJ-48 por color (R, G, B), uno activo a la vez en el orden R, G, B")
par("n_motor_mezcla", 1, "-", "N", "motor DC del mezclador (RB04M022); apagado durante la dosificacion")
par("n_servo", 1, "-", "N", "un solo SG90: compuerta de salida del mezclador al vaso desmontable")
par("t_mezcla", 5.0, "s", "N", "el motor de mezcla se enciende 5 s cuando terminan los tres colores")
par("orden_colores", "R, G, B", "", "N", "una sola rueda activa a la vez")
par("n_hall", 3, "-", "N", "un KY-003 + iman por rueda, SOLO origen (no cuenta pepitas)")
par("n_barrera_rueda", 3, "-", "P", "un sensor de paso (barrera) por canaleta, justo bajo la ventana de descarga: controla la parada")
par("n_barrera_comun", 1, "-", "P", "un sensor de paso comun en la entrada del mezclador: verifica llegada y detecta fugas/atascos")
par("canaleta_seccion", 6.0, "mm", "P", "lado interior del conducto cuadrado de la canaleta (pepita 4,25 + holgura); a validar con la probeta")
par("canaleta_largo", 100.0, "mm", "P", "recorrido de la canaleta entre el sensor de rueda y el mezclador (marcador)")
par("canaleta_angulo", 45.0, "deg", "P", "inclinacion sobre la horizontal; minimo a determinar con la probeta (no atascos)")
par("canaleta_mu_pep_pla", 0.4, "-", "P", "friccion pepita-PLA SUPUESTA (0,3 a 0,6); solo para estimar el tiempo de transito")
par("espera_drenaje", 0.3, "s", "P", "haz libre minimo tras el ultimo conteo antes de dar por vaciada la canaleta")
par("tiempo_max_drenaje", 2.0, "s", "P", "si G_out no iguala a G_in en este tiempo: falla de atasco")
par("bajada_sensor_rueda", 16.8, "mm", "D", "caida libre desde el asiento del alveolo hasta el sensor de rueda (cupon A)")
par("pasos_vuelta_medidos", None, "-", "X", "contar pasos reales por vuelta de salida del 28BYJ: la reduccion real (~63,68) difiere 0,5 % de 64")
par("deposito_dosis", 2.0, "-", "P", "dosis de color puro que guarda la tolva sobre la rueda")

# ---------------- Recetas (proporciones por CANTIDAD de pepitas R/G/B) ----------------
RECETAS = [
    ("Rojo", (1, 0, 0)), ("Verde", (0, 1, 0)), ("Azul", (0, 0, 1)),
    ("Amarillo", (1, 1, 0)), ("Cian", (0, 1, 1)), ("Magenta", (1, 0, 1)),
    ("Naranja", (3, 1, 0)), ("Morado", (1, 0, 3)), ("Verde claro", (1, 3, 0)),
    ("Gris", (1, 1, 1)),
]


def v(nombre):
    return T[nombre][0]


# ----------------------------------------------------------------------------------------------------------------
# Funciones de calculo
def pared(R_C, w, N=None):
    """Pared minima entre alveolos (en el fondo, donde el paso es menor): 2*pi*R_C/N - w."""
    N = N or v("N_alv")
    return 2 * math.pi * R_C / N - w


def R_C_para_pared(w, pared_obj=None, N=None):
    """Radio R_C minimo para tener la pared objetivo con canal de ancho w."""
    N = N or v("N_alv")
    pared_obj = v("pared_min") if pared_obj is None else pared_obj
    return N * (w + pared_obj) / (2 * math.pi)


def volumen_pepita_envolvente(D=None):
    D = D or v("pep_D_ext")
    return math.pi / 6.0 * D ** 3


def volumen_a_granel_por_pepita(D=None, empaque=None):
    empaque = empaque or v("empaque_volumetrico")
    return volumen_pepita_envolvente(D) / empaque


def pepitas_para_masa(m, masa=None):
    masa = v("masa_objetivo") if masa is None else masa
    return masa / m


def cantidades(m, receta, masa=None, tol=None, dev_max=1):
    """
    Cantidades enteras (nR,nG,nB) de una receta dada por proporciones de cantidad.
    m = (m_R, m_G, m_B) masas medias por color (g). Busca el total que cae en la ventana de masa con la
    proporcion EXACTA; si no existe, acepta desviaciones de hasta 'dev_max' pepitas por color respecto al ideal y lo declara.
    Devuelve dict con conteos, masa, error de masa, desviacion de proporcion y estado.
    """
    masa = v("masa_objetivo") if masa is None else masa
    tol = v("masa_tol") if tol is None else tol
    nom, prop = receta
    s = float(sum(prop))
    mejores = []
    # total aproximado
    m_medio = sum(mi * pi for mi, pi in zip(m, prop)) / s           # masa media por pepita de la mezcla
    N0 = int(round(masa / m_medio))
    for N in range(max(1, N0 - 30), N0 + 31):
        ideal = [N * pi / s for pi in prop]
        # candidatos enteros cerca del ideal
        rng = []
        for i in range(3):
            if prop[i] == 0:
                rng.append([0])
            else:
                f = int(math.floor(ideal[i]))
                rng.append(sorted(set(x for x in range(f - dev_max, f + dev_max + 2) if x >= 0)))
        for nR in rng[0]:
            for nG in rng[1]:
                for nB in rng[2]:
                    n = (nR, nG, nB)
                    if sum(n) == 0:
                        continue
                    ms = sum(ni * mi for ni, mi in zip(n, m))
                    # desviacion de proporcion respecto a la receta, en pepitas (sobre el total real)
                    Nt = sum(n)
                    ide = [Nt * pi / s for pi in prop]
                    dev = max(abs(ni - ii) for ni, ii in zip(n, ide))
                    mejores.append((abs(ms - masa), dev, n, ms))
    # criterio: 1) dentro de la ventana de masa; 2) proporcion mas exacta; 3) menor error de masa; 4) desempate sin sesgo
    ok = [x for x in mejores if x[0] <= tol + 1e-12]
    if ok:
        ok.sort(key=lambda x: (round(x[1], 6), round(x[0], 6)))
        emp = [x for x in ok if abs(x[1] - ok[0][1]) < 1e-6 and abs(x[0] - ok[0][0]) < 1e-6]
        # desempate rotativo por nombre de receta (no favorece siempre al rojo)
        k = sum(ord(c) for c in nom) % len(emp)
        e, dev, n, ms = emp[k]
        estado = "exacta" if dev < 1e-6 else "aprox (desvio %.2f pepitas)" % dev
        return dict(receta=nom, n=n, total=sum(n), masa=ms, err=ms - masa, dev=dev, estado=estado, cumple_masa=True)
    mejores.sort(key=lambda x: (x[0], x[1]))
    e, dev, n, ms = mejores[0]
    return dict(receta=nom, n=n, total=sum(n), masa=ms, err=ms - masa, dev=dev,
                estado="NO CUMPLE: no hay conteo en la ventana de masa con desvio <= %d pepita(s)" % dev_max, cumple_masa=False)


def tabla_md():
    filas = ["| Parametro | Valor | Unidad | Estado | Nota |", "|---|---|---|---|---|"]
    for k, (val, u, est, nota) in T.items():
        filas.append("| %s | %s | %s | %s | %s |" % (k, "pendiente" if val is None else val, u, est, nota))
    return "\n".join(filas)


if __name__ == "__main__":
    import json
    print(tabla_md())
    with open("parametros_v2.json", "w", encoding="utf-8") as f:
        json.dump({k: dict(valor=a, unidad=b, estado=c, nota=d) for k, (a, b, c, d) in T.items()}, f, ensure_ascii=False, indent=1)
