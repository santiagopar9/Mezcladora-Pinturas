| Parametro | Valor | Unidad | Estado | Nota |
|---|---|---|---|---|
| pep_D_calibre | 4.01 | mm | M | una sola pepita con calibrador; no es maximo ni promedio |
| pep_D_fila20 | 4.25 | mm | P | fila de 20 = cerca de 85 mm (aprox.) / 20; incluye holgura de la fila, no es diametro |
| pep_L_ensartada | 3.8 | mm | P | 20 ensartadas = cerca de 76 mm (aprox.) / 20; longitud proyectada, no diametro |
| pep_D_ext | 4.25 | mm | P | DIAMETRO EXTERIOR DE DISENO: el mayor de los valores disponibles. Sustituir por el MAXIMO medido |
| pep_t | 3.8 | mm | P | espesor de la pepita (a lo largo del agujero); sustituir por medida |
| pep_d_agujero | 1.5 | mm | X | diametro del agujero central: SIN MEDIR; el valor es solo marcador y no entra en ninguna cota de canal |
| pep_masa_lectura | 0.01 | g | M | una pepita; resolucion de la balanza no declarada: el valor real puede estar entre 0,005 y 0,015 g |
| m_R | pendiente | g | X | masa media de la pepita roja: pendiente (pesar 100 y dividir) |
| m_G | pendiente | g | X | masa media de la pepita verde: pendiente |
| m_B | pendiente | g | X | masa media de la pepita azul: pendiente |
| m_escenario | 0.01 | g | P | masa de trabajo SOLO para calcular capacidades; igual a la lectura puntual, sin validar |
| empaque_volumetrico | 0.6 | - | P | fraccion de volumen ocupada por pepitas sueltas (vertido); supuesto tipico de esferas |
| masa_objetivo | 5.0 | g | N | lote neto |
| masa_tol | 0.1 | g | N | +-0,10 g (2 %) |
| hol_press | 0.075 | mm | N | ajuste a presion |
| hol_movil | 0.25 | mm | N | movil / deslizante |
| hol_servo | 0.175 | mm | N | alojamiento de servo y rodamiento |
| d_M3_pasa | 3.2 | mm | N | agujero pasante M3 |
| d_M3_rosca | 2.85 | mm | N | rosca directa M3 en PLA |
| material | PLA, misma impresora/configuracion del carro |  | N | marca de la PLA no registrada |
| N_alv | 40 | - | N | alveolos por rueda |
| paso_ang | 9.0 | deg | D | 9 grados por alveolo |
| pared_min | 1.2 | mm | N | pared minima entre alveolos (imprimible) |
| fondo_ciego | 1.2 | mm | N | fondo integrado de cada alveolo (cierra el escape axial) |
| canales_cupon | [4.5, 4.7, 4.9, 5.1] | mm | N | anchos de canal a probar con pepitas reales |
| radios_comparados | [36.0, 38.8, 40.2] | mm | N | R_C (radio del fondo del alveolo) a comparar |
| ancho_rueda | 6.0 | mm | P | espesor axial del disco de la rueda; la pepita (t) debe caber con holgura |
| byj_D_cuerpo | 28.0 | mm | N |  |
| byj_L_cuerpo | 19.0 | mm | N | cuerpo, sin eje |
| byj_eje_D | 5.0 | mm | N | eje, tolerancia -0,1 |
| byj_eje_planos | 3.0 | mm | N | distancia entre planos del eje, tolerancia -0,1 |
| byj_eje_L | 10.0 | mm | N | largo del eje +-0,5 desde el resalte |
| byj_planos_L | 6.0 | mm | N | largo de la parte con planos +-0,2 |
| byj_resalte_D | 9.0 | mm | N | resalte circular alrededor del eje |
| byj_resalte_h | 1.5 | mm | N |  |
| byj_eje_desfase | 8.0 | mm | N | el eje esta 8 mm desplazado del centro del cuerpo, hacia el lado opuesto al conector |
| byj_orejas_sep | 35.0 | mm | N | entre centros de los dos agujeros, +-0,2; los agujeros estan en la linea del centro del cuerpo |
| byj_orejas_d | 4.2 | mm | N | agujero de oreja, +0,15 |
| byj_orejas_R | 3.5 | mm | N | radio exterior de cada oreja |
| byj_conector_ancho | 14.6 | mm | N | caja del conector, +0,2 |
| byj_conector_dist | 17.0 | mm | N | del centro del cuerpo al extremo de la caja del conector |
| byj_reduccion_nominal | 64.0 | - | N | 1/64 (nominal); la reduccion real exacta NO figura en el datasheet |
| byj_medios_pasos_vuelta_nom | 4096 | - | N | 5,625/64 grados por paso completo; 8 fases por vuelta del rotor |
| byj_par_nominal | 34.3 | mN*m | N | par de arranque a 120 Hz; el par con pepitas esta sin verificar |
| byj_pasos_vuelta_medidos | pendiente | - | X | contar en la unidad real |
| sg_cuerpo_w | 12.2 | mm | P | ancho del cuerpo (nominal tipico); medir con calibrador |
| sg_cuerpo_l | 22.5 | mm | P | largo del cuerpo sin orejas |
| sg_orejas_l | 32.5 | mm | P | largo total con orejas |
| sg_oreja_t | 2.5 | mm | P | espesor de las orejas |
| sg_h_cuerpo | 22.7 | mm | P | altura del cuerpo sin eje (hasta la cara de las orejas es ~16) |
| sg_orejas_d | 2.0 | mm | P | agujero de oreja |
| sg_brazo_R | 10.0 | mm | P | radio de la bocina usada |
| sg_carrera_compuerta | 9.0 | mm | N | carrera de la compuerta de color |
| sg_carrera_salida | 7.0 | mm | N | carrera de la compuerta de salida |
| ky003_w | 18.5 | mm | N | placa KY-003 (orden de diseno) |
| ky003_l | 15.0 | mm | N |  |
| ky003_t | 1.6 | mm | P | espesor de la placa; medir |
| ky003_chip_h | 5.0 | mm | P | altura del Hall 3144UA sobre la placa; medir |
| ky003_chip_w | 4.1 | mm | P | ancho del encapsulado; medir |
| ky003_pines_alto | 8.0 | mm | P | pines + conector; medir |
| iman_D | 6.0 | mm | X | imanes sin comprar; marcador |
| iman_t | 3.0 | mm | X | marcador |
| ir_led_D | 3.0 | mm | P | emisor/receptor IR de 3 mm para la barrera (5 mm como alternativa) |
| barrera_tubo_ID | 6.0 | mm | P | tubo de caida en el sensor de paso; > pepita + holgura |
| rb_L | 70.5 | mm | N | RB04M022 envolvente |
| rb_W | 27.0 | mm | N |  |
| rb_H | 23.0 | mm | N |  |
| rb_V | 6.0 | V | N | no alimentar a 12 V |
| rb_rpm_sin_carga | 240 | rpm | N | ficha aportada; torque con unidades ambiguas: sin verificar |
| mez_rpm | 36 | rpm | N | objetivo en el eje de salida (15 % de la velocidad sin carga) |
| mez_t | 5.0 | s | N |  |
| luz_embudo_mezclador | 8.0 | mm | N | paso libre minimo entre pico del embudo y parte alta del mezclador |
| vaso_ID | 30.0 | mm | N | vaso final |
| vaso_prof | 20.0 | mm | N |  |
| vaso_pared | 1.5 | mm | N |  |
| vaso_fondo | 2.0 | mm | N |  |
| H_objetivo | 300.1 | mm | N | altura total maxima de referencia; si no cabe se presenta alternativa mas alta |
| margen_camara | 0.2 | - | N | capacidad volumetrica extra sobre el maximo conteo |
| camara_ID | 28.0 | mm | P | diametro interior de la camara cilindrica; se ajusta al espacio del modulo |
| camara_salida_D | 12.0 | mm | P | orificio de salida de la camara (aprox. 3 diametros de pepita) |
| deposito_dosis | 2.0 | - | P | dosis de color puro que guarda la tolva sobre la rueda; no definido en la orden |
