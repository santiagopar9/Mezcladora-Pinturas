# Verificación del layout v7 (estructura completa) - Mezcladora de pinturas, rev. 4

Estado: modelo CadQuery (OCC). NO verificado en Fusion. NO listo para impresión final.

## 1. Qué contiene la v7
- Base plana 280 x 280 x 6 mm (MDF o acrílico, esquinas R12), 4 patas impresas Ø26 x 17 con tuerca atrapada, cubierta inferior 3 mm y bahía de electrónica bajo la base.
- Por módulo (R, G, B, a 60/180/300 grados, radio 54 mm): poste de caja hueca (paredes 3 mm, placa superior 6 mm) con zapata atornillada a la base (4 M3 + tuerca), pie de la carcasa con espiga y 2 M3 verticales al poste, carcasa, tapa (4 M3), rueda, motor 28BYJ-48, KY-003, cubierta trasera desmontable (4 M3) y tapa de tolva.
- Mezclador: tambor atornillado a la base (3 M3), vaso, tapa con embudos, paleta, RB04M022 con 2 abrazaderas, cuna del SG90 (2 M3), compuerta corrediza y vaso final.
- 58 piezas en el ensamble (partes_step_v7/ y maquina_v7_ensamble.step).

## 2. Altura
- 282,1 mm sobre la cara superior de la base; 308,1 mm desde el suelo (base 6 + patas 17 + cubierta 3). Cumple el límite de 310 mm que indicaste.
- La referencia de 300,1 mm NO se cumple: la estructura real (poste + carcasa + tolva + canaleta a 45 grados) la supera en 8 mm. Si se exige 300,1, hay que bajar patas o acortar la tolva (menos capacidad).

## 3. Comprobado geométricamente en CAD (ejecutado)
- Interferencias estáticas entre todas las piezas: ninguna (excepto brazo-pasador de la compuerta, que es por diseño).
- Compuerta: 11 poses, sin interferencia; orificio Ø8 tapado al cerrar y libre al abrir (carrera 10 mm).
- Rueda 0 a 9 grados: sin interferencia; holgura 0,25 mm (carcasa) y 0,3 mm (tapa).
- Paleta 0 a 90 grados: sin interferencia; 0,5 mm al vaso, 12 mm a tapa/embudos.
- Acceso de herramienta (cilindro Ø8 x 35 mm sobre cada cabeza): 55 tornillos, ninguno bloqueado. Para lograrlo se subió el tornillo bajo del pie a z=3 y se movieron los pernos a x=54 (pie hasta x=58, zapata hasta x=72).
- Tuercas bajo la base contra la electrónica: sin choque (colocación automática).
- Distancias mínimas: entre carcasas 6,97 mm; entre cubiertas 14,6 mm; zapata-motor RB 15,6 mm; poste-SG90 3,07 mm (justo, vigilar al imprimir).

## 4. Estructura (cálculo; ver resultado_estructura_v7.json)
Supuestos (S), no medidos: relleno efectivo 40 % del PLA (1,24 g/cm3), MDF 0,75 g/cm3, motores y electrónica con masas típicas, 10 g de pepitas por tolva, E del PLA 1200 a 2500 MPa.
- Masa total estimada 1252 g (piezas impresas unos 385 g; base MDF 347 g y cubierta inferior 277 g dominan: unos 620 g entre las dos, lo que ayuda al vuelco). Centro de masa a 78,4 mm sobre el suelo, prácticamente en el eje (0,6 ; 0,4 mm).
- Vuelco: ángulo crítico 60,7 grados (eje) y 68,3 (diagonal). Fuerza horizontal para volcar en el tope: 5,6 N, con peso de 12,3 N; es una máquina ligera y alta, así que un golpe lateral fuerte la puede volcar aunque con 1 N no pasa nada. Mejora fácil: lastre (placa de acero o plomo) bajo la base.
- Flexión: modelando cada módulo como voladizo de 282 mm sobre la sección del poste (492 mm2, I 69 000 a 145 000 mm4), 5 N en el tope da 0,1 a 0,45 mm de flecha y menos de 1 MPa en la raíz. Es un modelo simple: ignora la holgura de los tornillos, la espiga y las capas impresas.
- Unión pie-poste: 5 N en el tope pide unos 176 N de tensión por tornillo M3 en el peor caso sin contar la espiga. El acero resiste, pero el límite lo pone el hilo en PLA o la tuerca atrapada, que NO está medido. Requiere prueba física.

## 5. Pendiente de prueba física o de dato (no declarado como resuelto)
- Módulo de una rueda con pepitas reales (modulo_prueba_1rueda/ es de la v6: hay que regenerarlo con carcasa7/poste7).
- Diámetro real de pepita (4,25 mm es provisional), orificios, holguras de impresión, masa de la pepita.
- Capacidad de la tolva: unas 74 pepitas (aprox. 1,5 dosis), no las 102 pedidas antes.
- Unión canaleta-puerto: estimación balística (la pepita sale a 0,6-0,8 m/s y cae a 5,3-5,5 mm del eje del puerto); el rebote o atasco hay que probarlo con una sonda.
- Ángulo mínimo real de la canaleta (hoy 45 grados).
- Dimensiones del SG90 (orejas, eje, brazo), del imán Ø6x3, de KY-003 (agujeros de sujeción provisionales), de los pares IR, ESP32, puente H, regulador y ULN2003 (envolventes típicas).
- G_out: un solo haz común es imposible con los puertos en triángulo; se usan 3 pares (un anillo por puerto). DECISIÓN TUYA: aceptar los 3 pares o alinear los puertos.
- Ruteo de cables: G_in y poste definidos; el G_out desde la tapa hacia abajo está solo parcialmente definido.
- Cubiertas: cierran, pero no se probó la sujeción real con tornillos y el desmontaje.
- Verificación en Fusion: el importador no se ha probado.

## 6. Archivos
- vistas/frente.png, lado.png, planta.png, isometrica.png, explotada.png
- bom_v7.csv (impresas, compradas, hojas y tornillos)
- resultado_v7.json (verificación) y resultado_estructura_v7.json (cálculo)
- modelo/ (código CadQuery), partes_step_v7/, maquina_v7_ensamble.step
