# Mezcladora de pinturas - ensamble v12 (sensor KY-003 con las medidas reales)

Estado: GEOMETRIA verificada en CAD (CadQuery/OpenCascade). Funcion fisica PENDIENTE de imprimir y probar. No es "listo para imprimir" sin las pruebas de la seccion 5.

## 1. Problema y causa
En v11 el sensor se modelo con 15 x 18,8 mm (imagen de la ficha). Tu placa real mide ~21 x 30 mm (40 mm con pines): no entraba en el alojamiento. Con ese tamano el alojamiento viejo chocaba con el collar del motor, y no habia sitio libre en ningun otro punto detras de la carcasa porque lo bloquean cuatro cosas a la vez: collar del motor, las dos orejas de tornillos del motor, los ojales de la tapa (a 45, 135, 225 y 315 grados) y los bosses de la cubierta. Por eso el cambio no es solo "agrandar el bolsillo".

## 2. Que cambio (v11 -> v12)
- Medidas del KY-003 usadas (de tu calibrador y tus fotos; TODAS por confirmar con calibrador): placa 21 x 30 x 1,6; chip TO-92 con el centro a 3,0 mm sobre el borde superior de la placa (cuerpo ~5 mm) y desplazado 1,8 mm del centro de la placa; patas planas hasta una fila de 3 pads a 9,5 mm del borde; un solo agujero con anillo a 21 mm del borde, centrado; cabezal de 3 pines con 5 mm de pin libre (largo total ~40 mm).
- Motor 28BYJ-48 girado 180 grados sobre su eje (cuerpo y conector hacia el centro de la maquina). El eje con dos planos es simetrico, asi que la rueda no cambia. Collar, ranuras de orejas, agujeros y tuercas de las orejas giran con el motor.
- Sensor en el lado libre (hacia afuera, +x radial): el chip queda sobre la pista del iman a 0 grados (antes 180) y la placa sale hacia afuera. El iman de la rueda se movio a 3,6 grados (misma relacion de 3,6 grados con el chip que en v11), sin otro cambio en la rueda.
- Bolsillo: cavidad 22 x 31 (+0,5 mm por lado), placa a 2,2 mm bajo la placa trasera, ventana del chip, dos pastillas de apoyo en las esquinas superiores, 1 boss M2 autorroscante (M2x5; tornillo corto para no atravesar), nicho para la base del cabezal y ranura de salida de los 3 pines. El techo del basamento queda a ras de la cara delantera (sin voladizo grande al imprimir) con una zanja de 1,3 mm para la herramienta del tornillo del pie.
- Cubierta trasera: abultamiento girado que aloja placa, pines y un enchufe Dupont de 3 vias montado en los pines (14 mm); salida de cable al extremo. La cubierta ahora sobresale hasta x = 65 mm (antes 49) en el lado exterior.
- 2 bosses de la cubierta cambiaron de lugar (de (-3,-25) a (6,-24) y de (26,18) a (14,20)): el primero chocaba con la oreja del motor girada, el segundo con la placa.
- Tornillo M2 del sensor: 1 por modulo (antes 2).

## 3. Resultados de verificacion (CAD, misma bateria que v11)
- Choques estaticos del ensamble (60 piezas): 0.
- Barrido de 360 grados de la rueda (240 poses de 1,5 grados): 0 interferencias; holguras minimas rueda-carcasa 0,25, rueda-tapa 0,30, iman-placa 0,5, iman-chip Hall 1,7 mm, rueda-sensor 1,5 mm.
- Insercion del motor: 0 mm3 de interseccion en todo el recorrido.
- Sensor: 0 mm3 contra carcasa, motor y cubierta; distancia placa-cubierta 2,35 mm. El enchufe Dupont de 3 vias queda dentro de la cubierta con el largo de abultamiento actual (se ajusto de 48 a 50 mm tras verlo chocar con la pared del extremo).
- Acceso a tornillos (herramienta Ø8 x 35): igual que v11: libres los de bosses (incluidos los nuevos), canaleta y 2 de 4 ojales de tapa por modulo; los otros 2 ojales rozan la cubierta del vecino (13 mm3): libres con herramienta Ø8 x 25 o vastago Ø6. Las orejas del motor se atornillan antes de poner la cubierta (como en v11).
- Altura 277,96 mm desde el suelo (limite 310). Masa total 812 g; impresa 250,8 g.
- No se repitio el barrido de pepitas: la canaleta, la tolva y la rueda no cambiaron (resultados v11 adjuntos en verificacion/).

## 4. Orden de montaje de un modulo (cambia el paso 2)
1. Tuercas en los hexagonos de la placa trasera (orejas del motor en la cara delantera; ojales en la cara trasera) y en las orejetas de la canaleta.
2. Sensor: la placa entra por detras en su bolsillo (cara de componentes hacia la rueda, chip por la ventana), 1 tornillo M2x5 al boss, y enchufar el Dupont ANTES de cerrar la cubierta.
3. Motor por detras (orejas por las ranuras), M3x6 con arandela.
4. Unir aro y placa; rueda con iman; tapa y 4 tornillos M3x14.
5. Cubierta trasera con 4 tornillos M3x30; canaleta como en v11.

## 5. Pendiente fisico (no verificado) - PRIMERO esto
1. Medir con calibrador sobre la placa real y compararlo con la seccion 2: largo y ancho de la placa, distancia del centro del chip al borde superior, desplazamiento lateral del chip, distancia del agujero al borde, diametro del agujero, y cuanto sobresalen los pines. El bolsillo tiene 0,5 mm de holgura por lado y 1,9 mm de reserva abajo; si algo difiere mas de 1 mm, hay que ajustar el parametro (KY_* en maquina_v5.py).
2. Imprimir solo la carcasa placa de un modulo y probar la placa del sensor y el enchufe antes de imprimir los 3 modulos.
3. Polaridad del Hall: el A3144 solo conmuta con un polo; si no responde, voltear el iman.
4. El sentido de giro del motor y la deteccion de origen en firmware no cambian, pero revisa que el cable del motor llegue al conector, que ahora mira hacia el centro de la maquina.
5. Lo ya pendiente de v11: ajuste del iman en el bolsillo, ajuste real del motor, tuercas cautivas, barras finas de PLA.

## 6. Contenido
- maquina_v12_ensamble_arbol.step (arbol de nombres) y maquina_v12_ensamble.step (compuesto plano); piezas_step/ (STEP por pieza en su posicion); fabricacion/ (STEP en marco local, STL orientados, piezas_impresas_v12.csv); bom_v12.csv; verificacion/; vistas/; corte_ky_v12.png (corte a z = -5,8 del modulo que muestra la placa en su bolsillo).
- fusion/mezcladora_v12_fusion: script de Fusion que importa las 60 piezas y las anima (ruedas, compuerta SG90, paleta). NO se ha ejecutado dentro de Fusion antes de entregarlo.
- codigo_cadquery/: fuente del modelo (parametros KY_ALPHA, KY_BETA, KY_W, KY_L, KY_TOP, KY_PINS, KY_VOFF, KY_HV, KY_HOLE_U, MOTOR_ROT en maquina_v5.py).
