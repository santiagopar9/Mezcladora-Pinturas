## 1. Volumen por tres metodos y estanqueidad
| pieza | V exacto (mm3) | V STEP (mm3) | V malla STL (mm3) | dif. STL (%) | malla cerrada | cajas (mm) |
|---|---|---|---|---|---|---|
| cupon_A_carcasa | 35810.8 | 35810.8 | 35808.7 | -0.006 | si | 98.6 x 143.6 x 17.8 |
| cupon_A_tapa | 22405.7 | 22405.7 | 22404.1 | -0.007 | si | 98.6 x 143.6 x 3.0 |
| cupon_A_sector_w4.5 | 19764.6 | 19764.6 | 19763.3 | -0.007 | si | 56.0 x 70.0 x 16.5 |
| cupon_A_sector_w4.7 | 19690.9 | 19690.9 | 19689.5 | -0.007 | si | 56.0 x 70.0 x 16.5 |
| cupon_A_sector_w4.9 | 19615.2 | 19615.2 | 19613.8 | -0.007 | si | 56.0 x 70.0 x 16.5 |
| cupon_A_sector_w5.1 | 19537.6 | 19537.6 | 19536.3 | -0.007 | si | 56.0 x 70.0 x 16.5 |
| cupon_B_carcasa | 37274.2 | 37274.2 | 37271.9 | -0.006 | si | 101.2 x 146.2 x 17.8 |
| cupon_B_tapa | 23649.2 | 23649.2 | 23647.5 | -0.007 | si | 101.2 x 146.2 x 3.0 |
| cupon_B_sector_w4.9 | 20365.7 | 20365.7 | 20364.2 | -0.007 | si | 57.3 x 72.2 x 16.5 |
| cupon_B_sector_w5.1 | 20289.3 | 20289.3 | 20287.9 | -0.007 | si | 57.3 x 72.2 x 16.5 |
| acople_28byj | 11534.0 | 11534.0 | 11534.0 | +0.000 | si | 16.0 x 64.0 x 12.0 |
| alojamiento_sg90 | 25043.0 | 25043.0 | 25043.0 | -0.000 | si | 70.2 x 36.5 x 16.0 |
| banco_hall_base | 31739.4 | 31739.4 | 31739.4 | -0.000 | si | 100.0 x 64.0 x 19.0 |
| banco_hall_disco | 13785.5 | 13786.7 | 13784.6 | -0.006 | si | 56.0 x 56.0 x 6.0 |
| banco_hall_columna | 12045.4 | 12045.4 | 12045.4 | +0.000 | si | 22.0 x 28.0 x 65.0 |
| banco_hall_carro | 5760.9 | 5760.9 | 5760.9 | +0.000 | si | 39.0 x 28.0 x 30.0 |
| barrera_tubo6 | 6138.1 | 6138.1 | 6137.4 | -0.010 | si | 18.0 x 18.0 x 28.0 |
| barrera_tubo7 | 5868.8 | 5868.8 | 5868.2 | -0.010 | si | 18.0 x 18.0 x 28.0 |
| flujo_tolva_20grados | 17071.8 | 17071.8 | 17065.4 | -0.038 | si | 35.0 x 35.0 x 84.8 |
| flujo_tolva_35grados | 14286.9 | 14286.9 | 14283.9 | -0.020 | si | 35.0 x 35.0 x 69.1 |
| flujo_tolva_50grados | 13043.4 | 13043.4 | 13041.6 | -0.014 | si | 35.0 x 35.0 x 62.0 |
Mayor diferencia malla contra solido exacto: 0.038 %

## 2a. Cupon A: giro del sector dentro de la carcasa (cortes de las mallas STL)
sector w=4.5 | area maxima de interferencia en el giro completo: 0.0000 mm2 | luz minima: 0.125 mm | pared a R_C: medida 1.594 mm, formula 1.595 mm
sector w=4.7 | area maxima de interferencia en el giro completo: 0.0000 mm2 | luz minima: 0.125 mm | pared a R_C: medida 1.394 mm, formula 1.395 mm
sector w=4.9 | area maxima de interferencia en el giro completo: 0.0000 mm2 | luz minima: 0.125 mm | pared a R_C: medida 1.194 mm, formula 1.195 mm
sector w=5.1 | area maxima de interferencia en el giro completo: 0.0000 mm2 | luz minima: 0.125 mm | pared a R_C: medida 0.994 mm, formula 0.995 mm

## 2b. Cupon B: giro del sector dentro de la carcasa (cortes de las mallas STL)
sector w=4.9 | area maxima de interferencia en el giro completo: 0.0000 mm2 | luz minima: 0.125 mm | pared a R_C: medida 1.414 mm, formula 1.415 mm
sector w=5.1 | area maxima de interferencia en el giro completo: 0.0000 mm2 | luz minima: 0.125 mm | pared a R_C: medida 1.214 mm, formula 1.215 mm

## 3. Acople del 28BYJ-48: juego angular libre del eje D dentro del hueco (a cada lado)
| holgura diametral (mm) | juego angular a cada lado (grados) | equivalente en medios pasos del motor (4096/vuelta de SALIDA) |
|---|---|---|
| 0.050 | 0.72 | 8.2 |
| 0.075 | 1.08 | 12.3 |
| 0.125 | 1.81 | 20.6 |
| 0.175 | 2.55 | 29.0 |
Con el eje en el extremo bajo de su tolerancia (-0,1 mm en planos y diametro) y holgura 0,175: 4.05 grados

## 4. Banco de ensayo del Hall: interferencias estaticas y distancia chip-iman
interferencias entre piezas del banco (en su posicion nominal): ninguna
distancia nominal chip-iman: 6.0 mm; con las ranuras verticales del carro (+-5 mm): de 1.0 a 11.0 mm
holgura chip-disco en el extremo bajo del recorrido: 1.0 mm
la altura del chip (5.0 mm) y la posicion del chip en la placa son PROVISIONALES: medir con el KY-003 real

## 5. Sensor de paso de barrera: haces y tubo
tubo ID 6.0 | haz a z=9 (eje X): material en la trayectoria del haz = 0.000 mm3 (debe ser 0)
tubo ID 6.0 | haz a z=19 (eje Y): material en la trayectoria del haz = 0.000 mm3 (debe ser 0)
tubo ID 6.0: huelgo diametral con la pepita de 4.25 mm = 1.75 mm; con la mayor posible (4,5) = 1.50 mm
tubo ID 7.0 | haz a z=9 (eje X): material en la trayectoria del haz = 0.000 mm3 (debe ser 0)
tubo ID 7.0 | haz a z=19 (eje Y): material en la trayectoria del haz = 0.000 mm3 (debe ser 0)
tubo ID 7.0: huelgo diametral con la pepita de 4.25 mm = 2.75 mm; con la mayor posible (4,5) = 2.50 mm
separacion vertical entre haces: 10 mm (una pepita de 4,25 mm no puede interrumpir ambos a la vez)

## 6. Tolva de flujo: geometria del cono y del cuello
semiangulo 20 grados desde la vertical (70 grados sobre la horizontal): altura del cono 32.8 mm; alto total 84.8 mm; cuello libre 6,1 x 6,6 mm (ventana de carga x espesor axial)
semiangulo 35 grados desde la vertical (55 grados sobre la horizontal): altura del cono 17.1 mm; alto total 69.1 mm; cuello libre 6,1 x 6,6 mm (ventana de carga x espesor axial)
semiangulo 50 grados desde la vertical (40 grados sobre la horizontal): altura del cono 10.0 mm; alto total 62.0 mm; cuello libre 6,1 x 6,6 mm (ventana de carga x espesor axial)
pared del cilindro y del cono: 2,5 mm; el cuello es rectangular (ventana de una sola pepita)
