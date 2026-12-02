# Verificacion v6 (soportes, compuerta, sensores de paso, union) - verificar_v6.py + barridos_v6.py

Estado: CAD en CadQuery (NO se ha abierto ni verificado en Fusion). Envolventes de comprados. Sin STL de maquina final.

## Verificado geometricamente en CAD (estatico y poses muestreadas)

- Alto total modelado: 270.1 mm (objetivo 300,1). Ahora incluye soportes (postes), el vaso elevado 4 mm y los embudos.
- Interferencias estaticas (>0,5 mm3), pose base: ninguna (se ignora pasador-brazo: el pasador atraviesa el orificio del brazo por diseno)
- Compuerta: 11 poses de u = 0..10 mm con el brazo acoplado (u = R(sin phi + sin PHI), R = 9.0, PHI = 33.75 grados): interferencias en todas: ninguna; pasador dentro de la ranura en todas las poses
- Orificio D8 del vaso mezclador: placa cerrada tapa 60.3 mm3 (todo el orificio, 60.3 mm3); abierta: 0.000 mm3 de placa dentro del orificio (libre)
- Rueda girada 0..9 grados (periodo de los alveolos) dentro de carcasa y tapa: sin interferencia; holgura minima rueda-carcasa 0.25 mm, rueda-tapa 0.30 mm
- Paleta girada 0..90 grados (simetria de 4): sin interferencia con vaso ni tapa; holgura minima paleta-vaso 0.50 mm; luz paleta-tapa/embudos 18.0 mm (>= 8 pedidos)
- Volumen por dos metodos (OCC vs malla): diferencia maxima 0.054 %

## Calculado/estimado (no probado fisicamente)

- Trayectoria balistica 2D de una pepita al salir de la canaleta (friccion supuesta 0,3/0,4/0,6; sale con 0,81/0,75/0,61 m/s): llega a 5,3-5,5 mm del eje del puerto al caer los 6 mm al plano del tubo. El embudo mide 3,25 mm de radio interior en el tubo y 8,0 en el borde: la pepita golpea la pared interior del embudo y debe deslizar al tubo. Rebote, atasco y salida fuera del embudo: PENDIENTE de probeta (union_mezclador).

## NO verificado

- Verificacion en Fusion: no hecha. El importador no se ha ejecutado.
- Los barridos son poses discretas, no un estudio de movimiento continuo; no hay dinamica ni par.
- Cotas del SG90 distintas de cuerpo L/W (orejas, posicion del eje, brazo, altura del cubo) siguen provisionales: las fichas no las dan.
- Sensores de paso: solo alojamientos (agujeros de 3,2 mm, dos haces por canal y dos cruzados por puerto). No se probo que un haz de 3 mm detecte pepitas de colores ni el LED/fototransistor concreto (no hay ficha).
- G_out: la v5 asumia UN haz comun para tres puertos. Con los puertos en triangulo no es posible un solo haz recto: aqui hay un anillo por puerto (3 pares). DECISION PENDIENTE del usuario.
- Fijaciones: el poste se une al pie de la carcasa con espiga y un M3 transversal (tuerca sin alojamiento); la zapata a la base con M3 (agujeros no modelados). Estabilidad al vuelco: sin calcular.
- Anillos G_out y collar G_in: sin retencion definida mas alla del ajuste.

## Piezas
| pieza | vol OCC mm3 | vol malla mm3 | dif % | malla cerrada |
|---|---|---|---|---|
| carcasa_R | 43906.3 | 43898.0 | 0.019 | si |
| tapa_R | 22498.7 | 22492.2 | 0.029 | si |
| rueda_R | 30080.4 | 30078.7 | 0.006 | si |
| motor28byj_R | 11970.1 | 11966.2 | 0.032 | NO |
| ky003_R | 451.2 | 451.2 | 0.000 | si |
| iman_R | 84.8 | 84.8 | 0.041 | si |
| canaleta_R | 3512.5 | 3512.5 | 0.000 | si |
| poste_R | 34205.1 | 34205.1 | 0.000 | si |
| carcasa_G | 43906.3 | 43898.0 | 0.019 | si |
| tapa_G | 22498.7 | 22492.2 | 0.029 | si |
| rueda_G | 30080.4 | 30078.7 | 0.006 | si |
| motor28byj_G | 11970.1 | 11966.2 | 0.032 | NO |
| ky003_G | 451.2 | 451.2 | 0.000 | si |
| iman_G | 84.8 | 84.8 | 0.041 | si |
| canaleta_G | 3512.5 | 3512.5 | 0.000 | si |
| poste_G | 34205.1 | 34205.1 | 0.000 | si |
| carcasa_B | 43906.3 | 43898.0 | 0.019 | si |
| tapa_B | 22498.7 | 22492.2 | 0.029 | si |
| rueda_B | 30080.4 | 30078.7 | 0.006 | si |
| motor28byj_B | 11970.1 | 11966.2 | 0.032 | NO |
| ky003_B | 451.2 | 451.2 | 0.000 | si |
| iman_B | 84.8 | 84.8 | 0.041 | si |
| canaleta_B | 3512.5 | 3512.5 | 0.000 | si |
| poste_B | 34205.1 | 34205.1 | 0.000 | si |
| base | 364183.2 | 364183.2 | 0.000 | si |
| vaso_mezclador | 15826.3 | 15818.9 | 0.047 | NO |
| tapa_mezclador | 7896.1 | 7891.8 | 0.054 | si |
| paleta | 3154.0 | 3153.9 | 0.003 | si |
| motor_RB04M022 | 32787.2 | 32787.2 | 0.000 | si |
| vaso_final | 4679.4 | 4677.5 | 0.041 | si |
| compuerta_placa | 738.4 | 738.5 | 0.004 | si |
| sg90_cuerpo | 6684.0 | 6684.0 | 0.000 | si |
| sg90_brazo | 194.7 | 194.6 | 0.026 | si |
| pasador | 9.1 | 9.1 | 0.041 | si |
| sg90_cuna | 5778.8 | 5778.8 | 0.000 | si |
| anillo_Gout_R | 1714.7 | 1714.1 | 0.031 | si |
| anillo_Gout_G | 1714.9 | 1714.1 | 0.045 | si |
| anillo_Gout_B | 1714.8 | 1714.1 | 0.039 | si |