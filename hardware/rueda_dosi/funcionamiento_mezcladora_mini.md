# Mezcladora de pepitas (versión mini, 300 mm) - funcionamiento mecánico y resumen del trabajo

Práctica 6, "Sistema de mezcla de pinturas" (UMNG, Mecatrónica, 2026-II). Entrega: viernes 23/10/2026.

```
[ESTADO DEL PROYECTO]
CAD Fusion (versión grande):        terminado (sesión anterior)
CAD SolidWorks mini (300.1 mm):     terminado y corrido en SolidWorks 2025
Pendiente (tuyo):                   medir el vaso comercial real; probar la rueda impresa en PLA
No validado:                        física de pepitas, firmware de motores/servos, perfil real de dientes
```

---

## 1. Qué hace la máquina

Tiene tres tubos con pepitas (beads) de 4.05 mm, uno por color: rojo, verde y azul. Cada tubo alimenta una rueda dosificadora con alveolos. La máquina entrega la receta pedida (porcentajes R, G, B) en un total de 50 pepitas:

1. Se abre la compuerta (servo) del color que toca.
2. La rueda (NEMA 17) gira alveolo a alveolo: 1 pepita = 1 alveolo = 360/40 = 9 grados de rueda.
3. Se cierra la compuerta.
4. Las pepitas caen por la tolva, el embudo y el ducto al vaso de mezcla.
5. El mezclador (motor TT) gira 3 vueltas.
6. Una barra de salida (servo) se abre y las pepitas caen al vaso comercial; luego se cierra.

El reparto de 50 pepitas se hace por el método del mayor resto. Ejemplo: 50 % R, 30 % G, 20 % B da 25, 15 y 10 pepitas.

## 2. Arquitectura mecánica

| Subsistema | Componentes | Accionamiento |
|---|---|---|
| Tres módulos dosificadores a 90, 210 y 330 grados, radio 62 mm del eje central | tubo, tapa, tolva, carcasa, rueda, aspa, compuerta | NEMA 17 (rueda), servo SG90 (compuerta) |
| Transmisión rueda-aspa | rueda Z=80, aspa Z=27, módulo 0.8 | el aspa gira en sentido contrario |
| Mezcla | vaso de mezcla, mezclador | motor TT, giro libre en z |
| Salida | cubierta inferior, ducto, barra de salida, vaso comercial | servo SG90 con brazo J |
| Estructura | base, cubierta superior, 4 patas, 4 postes, embudo, sensor | fija |

Dimensiones clave del diseño (mm): alvéolos N=40, R rueda 36, R rueda dentada 38.25, distancia entre ejes rueda-aspa 42.8, centro de módulo a R_MOD 62, tapa del deck en z=159.6, eje de rueda en z=217.9, altura total 300.1 (servos arriba; tope del tubo en 296.1), altura del vaso comercial 60 (supuesta).

## 3. Leyes de movimiento

- Rueda: ángulo θ. Una pepita equivale a 9 grados.
- Aspa: ángulo = -(Z_G / Z_P) · θ = -(80/27) · θ.
- Compuerta (deslizante, accionada por servo con brazo de 10 mm):
  desplazamiento d = R_HORN_C · (sin φ + sin PHI_C), con φ de -PHI_C (cerrada) a +PHI_C (abierta). PHI_C = 26.74 grados, carrera 9 mm.
- Barra de salida:
  desplazamiento db = R_HORN4 · (sin θb - sin PHI_G) ≤ 0 (se abre hacia -x local). PHI_G = 20.49 grados, carrera 7 mm.
- Mezclador: giro libre alrededor de z.

## 4. Piezas (23, un script por pieza)

R-01 rueda, R-02 carcasa, R-03 tapa, R-04 aspa, R-05 tolva, R-06 compuerta, R-07 tubo, G-01 sensor, J-01 brazo, M-01 NEMA 17, M-02 SG90, M-03 motor TT, C-01 vaso de mezcla, D-01 mezclador, I-01 barra de salida, H-01 cubierta inferior, H-02 ducto, B-01 base, P-01 pata, P-02 poste, E-01 embudo, S-01 cubierta superior, V-01 vaso comercial.

Las piezas M-01, M-02, M-03 y V-01 son envolventes (solo ocupan el espacio), no el modelo del fabricante.

Volúmenes verificados por dos métodos (modelo de referencia contra malla, mm3) y masa en PLA a 1.24 g/cm3: ver `volumenes.txt`. Ejemplos: rueda 38134.6 (47.3 g), carcasa 50262.1 (62.3 g), base 119996.1 (148.8 g), cubierta superior 122602.7 (152.0 g).

## 5. Ensamble en SolidWorks: reglas

Total 53 componentes: 38 fijos y 15 móviles, cada uno con uniones nombradas.

| Móvil | Uniones | Dimensión que lo mueve |
|---|---|---|
| rueda (x3) | eje coincidente + plano axial coincidente + ángulo | Ang_rueda_i |
| aspa (x3) | eje coincidente con EJE_ASPA de la carcasa + plano axial + ángulo | Ang_aspa_i |
| compuerta (x3) | dos planos coincidentes + distancia | Dist_compuerta_i |
| brazo J del servo (x3) | eje + plano axial a 18.5 mm + ángulo | Ang_J_i |
| mezclador | eje + axial a 23 mm + ángulo | Ang_mezclador |
| barra de salida | dos planos + distancia | Dist_barra |
| brazo J de la barra | eje + axial a 18.5 mm + ángulo | Ang_J_barra |

Resultado de la corrida: 15 de 15 móviles con uniones reales, cada una calibrada contra la ley de movimiento (mueve 6 grados o 1.5 mm y se compara la pose medida con la esperada).

## 6. Hallazgos técnicos de SolidWorks (útiles para futuros scripts)

- SolidWorks guarda la rotación de cada componente transpuesta (convención de vector fila). Hay que escribir en `ArrayData` la transpuesta de la rotación esperada.
- Una unión de ángulo o de distancia no admite valores negativos: toma el valor absoluto. Para invertir el sentido, se usa el ángulo 360 - θ como valor base.
- Una unión eje-eje deja libres el giro y el desplazamiento axial; el plano axial y el ángulo fijan el resto. Verificar la pose al final del grupo de uniones, no una por una.
- Un corte tangente a una cara existente hace que `FeatureCut4` devuelva `None`; hay que evitar tangencias (de ahí el diámetro 6.8 mm de boquilla y sensor).
- Con enlace tardío (pywin32): los argumentos de callout van con `nulo()`, los parámetros de salida con `VARIANT(VT_BYREF|VT_I4, 0)` y algunas llamadas sin argumentos llegan como propiedades (se leen con `obtener`).
- `AddComponent5` necesita la pieza abierta y el nombre de configuración ("Predeterminado").

## 7. Cómo correrlo

1. Abre SolidWorks en la pantalla de inicio.
2. Corre cada `pieza_*.py` en el orden de `orden_piezas.txt` (guarda `piezas\*.SLDPRT`).
3. Corre `ensamble_mezcladora.py` (unos 6 minutos). Guarda `piezas\Mezcladora.SLDASM` y escribe `log_ensamble.txt`.
4. Para mezclar por color: `mezclar(R, G, B)` con porcentajes, por ejemplo `mezclar(50, 30, 20)`.

Los scripts están en `C:\Users\Santiago\Downloads\rueda_dosi\solidworks_mini\`.

## 8. Historial resumido del chat

1. Se terminó la versión de Fusion con lógica y movimiento.
2. Pediste modelar lo mismo en SolidWorks, pieza por pieza, con un script de ensamble funcional y con las reglas, y rediseñado a unos 30 cm de alto (pepitas de 4.05 mm).
3. Rediseño: altura 300.1 mm, 0 interferencias entre piezas, 40 alveolos, módulo 0.8.
4. Las 23 piezas se corrieron en SolidWorks con volúmenes coincidentes.
5. Ensamble: se depuraron la transposición de la rotación, la unión eje-eje del aspa, la calibración de signos y la animación.
6. Se entregó el zip `mezcladora_solidworks_mini.zip` con scripts, piezas, ensamble, datos, log, `LEEME.txt` y vista isométrica.

## 9. Lo que se probó y lo que no

Probado en SolidWorks 2025:
- las 23 piezas se generan sin error;
- los 53 componentes quedan en su sitio;
- los 15 móviles tienen uniones reales y su movimiento coincide con la ley de diseño;
- `mezclar(50, 30, 20)` corre completo y da 25 R, 15 G y 10 B.

Sin validar:
- física de pepitas: caída, atascos y rebotes;
- firmware de los NEMA 17 y de los servos;
- perfil real de los dientes (el usado es aproximado);
- altura del vaso comercial (60 mm supuesta);
- modelos reales de motores, servos y vaso (son envolventes).

## 10. Recomendaciones para PLA (a verificar, no medidas sobre las piezas)

- Holgura de agujeros de +0.1 a +0.2 mm.
- Paredes de 1.2 mm o más.
- Imprimir rueda y carcasa con la cara plana sobre la cama.
- Antes de imprimir todo, imprimir solo la rueda y comprobar que una pepita de 4.05 mm entra y sale del alveolo sin trabarse.

```
[ESTADO DEL PROYECTO]
Entregado el 23/10/2026. Faltan: medir el vaso real y la prueba de impresión de la rueda.
```
