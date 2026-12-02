# Probetas de impresion - mezcladora v2 (fase 1)

Todas las piezas estan en `stl/` (STL y STEP, ya orientadas para imprimir con la cara plana sobre la cama, z = 0). Ninguna es una pieza final de la
maquina. Material: PLA, misma impresora y configuracion del carro. Las holguras son DIAMETRALES (se suman al diametro del elemento que entra).

Ajustes de impresion sugeridos, a confirmar con tu perfil del carro: capa 0,2 mm, boquilla 0,4 mm, 3 perimetros (paredes de 1,2 mm), relleno 20 %,
sin soportes, con borde (brim) en las placas grandes (carcasas y tapas) para que no se levanten.

## Orden de impresion recomendado

| prioridad | probeta | piezas (cantidad) | masa PLA aprox. | que decide |
|---|---|---|---|---|
| 1 | Cupon de canales, carcasa A | `cupon_A_carcasa` (1), `cupon_A_tapa` (1), `cupon_A_sector_w4.5/4.7/4.9/5.1` (1 de cada) | 170 g | ancho de canal y radio de la rueda |
| 2 | Acople del 28BYJ-48 | `acople_28byj` (1) | 14 g | holgura del eje D y prisionero |
| 3 | Sensor de paso de barrera | `barrera_tubo6` (1), `barrera_tubo7` (1) | 15 g | si la barrera detecta tus pepitas |
| 4 | Flujo de la tolva | `flujo_tolva_20/35/50grados` (1 de cada) | 55 g | angulo del cono sin atascos |
| 5 | Banco del Hall KY-003 | `banco_hall_base/disco/columna/carro` (1 de cada) | 78 g | distancia imán-sensor y diametro del iman |
| 6 | Alojamiento SG90 | `alojamiento_sg90` (1) | 31 g | holgura del servo real |
| opcional | Cupon de canales, carcasa B | `cupon_B_*` | 126 g | solo si el canal necesario resulta 5,1 mm (rueda de R 40,2) |

Total de la tanda 1 a 6: unos 365 g de PLA. La carcasa B no se imprime hasta ver el resultado de la A.

## Que tornillos y herramientas necesitas
- 4 tornillos M3 x 12 para la tapa del cupon (se atornillan directo al plastico: agujero de 2,85 mm en las orejas).
- 1 tornillo M3 x 8 para cada prueba de prisionero del acople y 5 para los imanes del banco Hall (los mismos sirven).
- Calibrador, tus pepitas (20 de cada color como minimo), un 28BYJ-48 real, un SG90 real, un KY-003, el imán cuando lo tengas, un par de LED IR
  y fototransistores de 3 mm, y un microcontrolador o un multimetro para leer las salidas.

---

## P1. Cupon de canales (carcasa A + tapa + 4 sectores)

Montaje: sector sobre el poste de la carcasa (el agujero tiene 0,25 mm de holgura diametral), tapa encima con 4 tornillos M3 x 12; el mango del sector
sale por la abertura central de la tapa. Sosten la probeta VERTICAL (placa trasera contra una pared o en tu mano), tolva arriba y conducto abajo.

Datos del diseno: R_C = 38,8 mm; canal = 4,5 / 4,7 / 4,9 / 5,1 mm (un sector por canal); el canto de la rueda es fijo, asi que la profundidad del alveolo
cambia con el canal (4,50 / 4,60 / 4,70 / 4,80 mm); ventana de carga 6,9 mm; ventana de descarga 6,5 mm; fondo ciego de 1,2 mm.

Procedimiento por sector (con cada color, 20 pepitas por prueba):
1. Llena la tolva con 30 pepitas. Gira el mango a mano despacio. Cuenta cuantas veces un alveolo alineado con la ventana de carga se llena con exactamente una pepita.
2. Con la probeta vertical, gira 180 grados con las pepitas dentro del tramo cerrado y comprueba que no cae ninguna.
3. Cuenta cuantas veces el alveolo que llega a la ventana de descarga suelta su pepita.
4. Detén el giro con una pared del sector centrada bajo cada ventana (posicion de aparcamiento) y golpea la probeta con suavidad durante 30 s: no debe caer ninguna.
5. Repite 20 vueltas del sector buscando atascos (pepita trabada entre el sector y el aro).

Criterio de aprobacion de un canal: carga con una sola pepita en al menos 19 de 20 intentos; descarga en al menos 19 de 20; cero pepitas dobles;
cero caidas en transporte; cero caidas en aparcamiento; cero atascos. Se elige el canal MAS ESTRECHO que pase todo. Anota tambien si la pared de
0,995 mm del sector de 5,1 mm se imprimio entera (es menor que los 1,2 mm que se pidio como minimo).

Prediccion geometrica 2D (para comparar con lo que veas): con pepita de 4,25 mm los canales de 4,5 a 5,1 mm caben; con una pepita de 4,5 mm solo caben los de
4,9 y 5,1 mm. Cuanto mas estrecho el canal, mas corta es la ventana donde una pepita puede entrar o salir (de unos +-2,0 grados a +-2,5 grados).

## P2. Acople del 28BYJ-48

Cuatro huecos en D (circulo de 5 mm + holgura, planos de 3 mm + holgura) con holguras diametrales de 0,05 / 0,075 / 0,125 / 0,175 mm, identificados por 1, 2, 3 y 4 ranuras en la cara
lateral (la cara -X). Cada hueco tiene un agujero para prisionero M3 (2,85 mm, se rosca directo) que empuja el plano +X del eje.
Procedimiento: prueba cada hueco con el eje real. Aprobado el MAS AJUSTADO que entre con la presion de los dedos, sin martillar y sin que el bloque quede inclinado; luego aprieta el prisionero sobre el plano
y comprueba que no gira al hacer fuerza con los dedos. Juego angular calculado por lado (sin prisionero): 0,72 / 1,08 / 1,81 / 2,55 grados. El margen del aparcamiento es de 2,0 grados, por eso se recomienda la holgura de 0,075 mm con prisionero.

## P3. Alojamiento del SG90

Cuatro cajeras de 12,2 x 22,5 mm mas 0,10 / 0,175 / 0,25 / 0,35 mm (1, 2, 3 y 4 ranuras en la cara frontal), profundidad 14 mm. Las medidas del SG90 (12,2 x 22,5 x orejas 32,5) son tipicas y NO estan confirmadas.
Antes de imprimir mide tu servo (ancho, largo, largo con orejas, espesor de oreja, altura bajo las orejas) con calibrador y dime los valores.
Aprobado: la cajera mas ajustada en la que el servo entra a mano, sin balanceo y con las orejas apoyadas en el plano superior.

## P4. Banco del Hall KY-003 y del iman

Disco con 5 bolsillos para iman de 4, 5, 6, 8 y 10 mm (+0,075 de holgura, 3,4 mm de profundidad) y un prisionero M3 radial en cada uno. El disco se monta sobre el poste de la base y gira a mano.
El carro del KY-003 sostiene la placa con el chip hacia abajo y se ajusta en altura +-5 mm (ranuras verticales); la columna se mueve +-9 mm en sentido radial (ranuras de la base). Distancia nominal chip-iman: 6 mm.
Procedimiento: coloca el iman en el bolsillo que le quede, fijalo con el prisionero, conecta el KY-003 (5 V, señal a un LED o a una entrada) y gira el disco 50 veces.
Aprobado: el sensor conmuta en las 50 vueltas con la distancia nominal Y con 2 mm mas de separacion; sin disparos falsos cuando el 28BYJ-48 esta energizado a 20 mm. Registra la polaridad que activa el sensor (el 3144 es de un solo polo) y la distancia maxima de deteccion; el 0 grados se define en el flanco elegido.
La altura del chip (5 mm), el espesor de la placa (1,6 mm) y la posicion del chip en la placa son provisionales: mide el KY-003 real.

## P5. Sensor de paso de barrera

Un tubo de caida (diametro interior 6,0 o 7,0 mm) con dos haces cruzados a 10 mm de distancia entre si (agujeros de 3,2 mm para LED IR de 3 mm y fototransistor enfrentados; el haz 1 va por X, el haz 2 por Y).
Procedimiento: deja caer 200 pepitas de cada color desde 30 mm por el tubo y cuenta con un microcontrolador cuantas pulsaciones produce cada haz; haz tambien una prueba con 2 pepitas casi juntas.
Aprobado: al menos 199 de 200 detectadas por color en cada haz; con una frecuencia de muestreo de al menos 5 kHz (la pepita cruza el haz en unos 10 ms). Atencion: si las pepitas son translucidas o el agujero central queda alineado con el haz, puede no haber atenuacion suficiente; por eso hay dos haces cruzados.
Prueba tambien con luz de dia y con la luz de la habitacion (el filtro de luz diurna del TCRT5000 no aplica a un LED simple; puede hacer falta modular el LED).

## P6. Flujo de la tolva

Cilindro de 30 mm de diametro interior, cono (semiangulo 20, 35 y 50 grados desde la vertical) y cuello rectangular de 6,1 x 6,6 mm (la ventana de carga por el espesor axial).
Procedimiento: voltea la probeta (el cuello abajo), vierte 100 pepitas y mide el tiempo hasta que salgan todas. Aprobado: sale todo sin golpear en 10 de 10 intentos (sin arcos de pepitas). Se elige el cono mas bajo que pase.

---

## Tabla de interfaces (holguras de la skill de tolerancias, diametrales)

| interfaz | nominal | holgura aplicada | dimension final | donde |
|---|---|---|---|---|
| agujero del sector sobre el poste | poste 6,00 | 0,25 (deslizante) | 6,25 | P1 |
| rueda - aro (radial) | R canto | 0,25 por lado (0,5 diametral) | R_I = R_W + 0,25 | P1 |
| juego axial de la rueda | 6,5 mm | 0,3 por lado | altura del aro 7,1 | P1 |
| mango contra la abertura de la tapa | 30,0 | libre (4,0) | 34,0 | P1 |
| tornillo M3 en las orejas: tapa / carcasa | M3 | pasante 3,2 / rosca directa 2,85 | 3,2 / 2,85 | P1 |
| eje D del 28BYJ | 5,0 / planos 3,0 | 0,05 / 0,075 / 0,125 / 0,175 | 5,05...5,175 / 3,05...3,175 | P2 |
| prisionero M3 | M3 | rosca directa 2,85 | 2,85 | P2, P4 |
| cajera SG90 | 12,2 x 22,5 | 0,10 / 0,175 / 0,25 / 0,35 | 12,3...12,55 x 22,6...22,85 | P3 |
| bolsillo del iman | 4, 5, 6, 8, 10 | 0,075 (a presion) | 4,075...10,075 | P4 |
| placa del KY-003 | 18,5 x 15 | 0,175 (como alojamiento de servo, a confirmar) | 18,675 x 15,175 | P4 |
| LED IR de 3 mm | 3,0 | 0,2 | 3,2 | P5 |
| canal de pepitas | pepita 4,25 (provisional) | 0,25 / 0,45 / 0,65 / 0,85 | 4,5 / 4,7 / 4,9 / 5,1 | P1 |
