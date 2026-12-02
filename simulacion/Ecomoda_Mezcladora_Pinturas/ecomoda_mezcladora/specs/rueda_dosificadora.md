# Rueda dosificadora de pepitas (rueda de celdas)

Documento de especialización: diseño, funcionamiento y justificación de la rueda dosificadora como alternativa a la lanzadera de `cad.md`.

Estado: propuesta de diseño. Las dimensiones son de diseño y no están medidas. Antes de darlas por definitivas hay que cumplir la sección 9.

---

## 1. Qué es y para qué sirve

La rueda dosificadora es un disco que gira alrededor de un eje horizontal y tiene 32 celdas (cavidades) en su borde. Cada celda guarda un volumen fijo de pepitas.

Funciones:

1. **Medir un volumen fijo por pulso.** Cada celda siempre contiene 0.25 ml, sin importar cuántas pepitas haya en la tolva ni a qué altura están.
2. **Entregar ese volumen de forma discreta.** Un avance de la rueda descarga exactamente una celda. Así el conteo de pulsos de la FSM corresponde a un volumen real.
3. **Cortar el flujo entre pulsos.** La rueda separa la tolva del exterior: cuando no gira, no cae nada.

Por qué se necesita: en la lanzadera, el volumen depende de la carrera y de la geometría de la cavidad, pero el caudal que cae por la garganta depende de la altura de la tolva y de cuánto tiempo queda abierta la salida. Con la rueda el volumen por pulso queda fijado por la geometría de la celda, no por el tiempo.

---

## 2. Cómo funciona (ciclo de un pulso)

Vista lateral, sentido horario:

```
        tolva (llena)
     ___________________
    |  ░░░░░░░░░░░░░░░  |   <- ventana de llenado (arco superior)
    |  ( celdas llenas )|
    |   .-.   .-.   .-. |
    |  |   | |   | |   ||
  ->|  |___| |___| |___||-> celda en la boca de descarga
    |                   |   <- avance de 1 celda = 1 pulso
    |_________ ________ |
              v
        colector (chute)
```

Secuencia para un pulso:

1. La celda vacía está en la ventana de llenado: las pepitas caen por gravedad y la llenan a ras.
2. El motor avanza la rueda exactamente 1 celda (11.25 grados).
3. La celda llena llega a la boca de descarga y sus pepitas caen al colector. La celda siguiente queda en la ventana de llenado.
4. La rueda se detiene. Entre pulsos, la pared de la rueda sella la boca de la tolva.

Regla de diseño: la ventana de llenado y la boca de descarga deben estar separadas por al menos una pared de celda, para que nunca se descarguen dos celdas a la vez.

---

## 3. Geometría propuesta

| Parámetro | Símbolo | Valor propuesto | Comentario |
|---|---|---|---|
| Número de celdas | N | 32 | Permite 11.25 grados por celda |
| Radio exterior | R | 40 mm | Diámetro 80 mm, cabe en cama de 200 x 200 mm |
| Profundidad radial de la celda | h | 5 mm | De r = 35 mm a r = 40 mm |
| Ancho tangencial de la celda | a | 5 mm | Medido en el borde exterior |
| Espesor axial (ancho de la celda) | W | 10 mm | Espesor de la rueda |
| Volumen por celda | V | 250 mm3 = 0.25 ml | Igual al valor de `cad.md` |
| Holgura lateral y radial | c | 0.25 mm | Valor intermedio del rango 0.20 a 0.30 mm de `cad.md` |
| Diámetro de eje | d_eje | 5 mm | Para eje de acero o latón, con rodamiento |

Cálculos de geometría:

- Volumen: V = a x h x W = 5 x 5 x 10 = 250 mm3 = 0.25 ml.
- Paso angular: 360 / 32 = 11.25 grados por celda.
- Paso lineal en el borde exterior: 2 x pi x 40 / 32 = 7.85 mm.
- Pared entre celdas en el borde exterior: 7.85 - 5 = 2.85 mm.
- Paso lineal en el fondo de la celda (r = 35 mm): 2 x pi x 35 / 32 = 6.87 mm.
- Pared entre celdas en el fondo: 6.87 - 5 = 1.87 mm. Sigue siendo mayor que cero, así que la rueda no se rompe en el fondo.

Validación 1 (volumen): V = 5 x 5 x 10 = 250 mm3, y 20 pulsos dan 20 x 0.25 = 5.00 ml, que coincide con el lote de 5 ml de la práctica.

Validación 2 (paredes): las paredes son positivas en el fondo (1.87 mm) y en el borde (2.85 mm). El diseño es mecánicamente viable.

Validación 3 (cálculo por script): se recalcularon volumen, paso y paredes con Python y coinciden con los valores de arriba.

Advertencia sobre el volumen: la celda real tiene fondo y paredes en un arco, no un prisma perfecto. El volumen real puede desviarse algunos porcientos del nominal. La cifra de 0.25 ml es nominal: hay que confirmarla con el modelo CAD (volumen de la celda en el CAD) y con la prueba de pesaje de la sección 9.

---

## 4. Motor y control

Hay dos opciones. La recomendación es la A.

### Opción A (recomendada): NEMA 17 con micropasos 1/16

- Motor paso a paso de 1.8 grados por paso completo, 200 pasos por vuelta.
- Con micropasos 1/16: 3200 micropasos por vuelta, sin reducción.
- Micropasos por celda: 3200 / 32 = **100 micropasos exactos**. Es entero, así que no se acumula error.
- Driver tipo DRV8825 o A4988, uno por motor.

Ventaja: el conteo es exacto. Un pulso siempre mueve exactamente 100 micropasos, y no hace falta corregir la posición entre lotes.

Desventaja: el motor es grande (42 mm de brida) y son tres motores.

### Opción B: 28BYJ-48 (económico, con reducción)

- Motor de 5 V con reductor de 1:63.68 (valor real del fabricante, no el nominal 1:64).
- Pasos por vuelta de salida (medio paso): 4096 nominal, pero con la reducción real son 4075.77.
- Medios pasos por celda: 4075.77 / 32 = **127.37**, no entero. Con nominal serían 128.

Validación 4 (error de la opción B): diferencia por celda = 128 - 127.37 = 0.63 medios pasos. En 20 celdas se acumulan 12.6 medios pasos, o sea cerca del 10 % de una celda. Por eso la opción B exige **reposicionar la rueda con el sensor de origen al inicio de cada lote**. Es viable, pero es más frágil.

### Origen (homing)

En ambas opciones hace falta un sensor de origen, por ejemplo un fotointerruptor que detecte una muesca en la rueda. Sirve para:

- Arrancar siempre desde la misma celda.
- Corregir la posición después de un PARO (ver 5.3).

### Relación con la FSM

Con la rueda, un **pulso** deja de ser "abrir la compuerta un tiempo" y pasa a ser "avanzar una celda". Esto cambia el significado de los parámetros de `fsm_core.h`:

| Parámetro actual | Con la rueda |
|---|---|
| T_ON (tiempo abierto de la compuerta) | t_mov: tiempo de avance de una celda |
| T_OFF (tiempo de cierre entre canales) | t_asiento: espera a que la rueda se detenga |
| Número de pulsos por color | Número de celdas por color (sin cambio) |

Tiempo estimado de un avance con la opción A, a 1600 micropasos por segundo (0.5 vueltas por segundo) y rampa de aceleración: 100 micropasos a velocidad constante son 0.0625 s; con rampas, unos 0.15 s. Este número es una estimación, no una medición.

Validación 5 (tiempo de un lote): 20 celdas x 0.15 s = 3 s por lote de un color, sin contar el t_asiento. Es más rápido que los 6 s de la lanzadera. Hay que medirlo.

---

## 5. Consideraciones de flujo de pepitas

### 5.1 Holguras y atascos

Regla propuesta: la holgura entre la rueda y la carcasa debe ser menor que la mitad del diámetro mínimo de la pepita.

- Pepita de 2.0 mm (valor supuesto en `cad.md`): límite 1.0 mm.
- Holgura de diseño: 0.25 mm. Cumple con margen.

Esta regla es un criterio de diseño propio, no una norma. Hay que confirmarla con el tamaño real de la pepita.

### 5.2 Llenado de la celda

- La tolva debe tener paredes con ángulo mayor que el ángulo de reposo de la pepita, para evitar puentes. Propuesta: 60 grados o más, a confirmar con el ángulo real de reposo.
- La ventana de llenado debe cubrir al menos 3 celdas, para que siempre haya una celda llena lista.
- La altura de la tolva debe mantener la celda llena por gravedad. Si la celda se llena "a ras", el volumen es repetible.

### 5.3 PARO y reinicio

Si se pulsa PARO a mitad de un avance, la rueda puede quedar entre dos celdas. Antes de retomar:

1. Buscar el origen con el sensor.
2. Recontar las celdas que faltan para el lote.

Esto queda como requisito para Mario y Nicolás (actualizar la FSM).

### 5.4 Densidad y masa por celda (supuesto)

Si la pepita tiene densidad aparente de 0.6 g/ml (supuesto, sin medir), una celda de 0.25 ml pesa unos 0.15 g. Con ese valor, el par de fricción es muy pequeño frente al par del motor: menos de 5 mN m, muy por debajo de 0.4 N m del NEMA 17. Este número es una estimación con un supuesto no verificado.

---

## 6. Ventajas y desventajas frente a la lanzadera

| Criterio | Lanzadera (cad.md) | Rueda dosificadora |
|---|---|---|
| Actuador por color | 1 solenoide con retorno por resorte | 1 motor paso a paso con driver |
| Piezas móviles | Lanzadera, resorte, guía | Rueda, eje, rodamiento |
| Volumen por pulso | Depende de la cavidad y del llenado | Fijado por la geometría de la celda |
| Sensibilidad a la altura de la tolva | Baja, si la cavidad se llena | Baja, si la celda se llena |
| Riesgo principal | Atasco en la garganta | Atasco entre rueda y carcasa |
| Electrónica | Solenoides con protección (flyback, optoacoplador) | Drivers, origen con sensor, control de pasos |
| Complejidad de la lógica de control | Simple: abrir y cerrar | Media: contar pasos y tener origen |
| Costo y tamaño | Bajo | Mayor (motores NEMA 17) |

Conclusión honesta: la rueda simplifica la mecánica (menos piezas que se mueven de forma compleja) pero agrega complejidad en la electrónica y en el control. Lo que Santiago siente como "lógica compleja" de la rueda es real: la lógica de conteo de pasos y el origen son nuevos. Si la rueda se elige, el trabajo de control se simplifica si se usa la opción A.

---

## 7. Impresión y montaje

- Material: PLA (valor típico de FDM, a confirmar con la impresora).
- Orientación: eje horizontal, la rueda plana sobre la cama para que las celdas queden sin soportes internos.
- Ajustes: holgura de 0.25 mm en el diámetro interior de la carcasa y en las caras laterales.
- Partes: 1 rueda, 1 carcasa con ventana de llenado y boca de descarga, 1 soporte de motor, 1 tapa con rodamiento.
- Pieza de prueba: imprimir primero una rueda de prueba con 8 celdas para validar el llenado antes de la rueda completa.

---

## 8. Para el viernes (propuesta mínima)

Algo montado y comprobable:

1. Una rueda impresa con su carcasa y su tolva.
2. El motor sobre su soporte, con el driver conectado.
3. Una prueba de llenado y descarga de 20 celdas, pesada en balanza.

Resultado esperado de la prueba: masa de 20 celdas = 20 x masa por celda. Con la masa por celda medida (sección 9), el error del lote se calcula frente a 5.00 ml.

---

## 9. Pendientes y mediciones

| Pendiente | Por qué importa | Cómo resolverlo |
|---|---|---|
| Diámetro real de la pepita | Define la holgura y el límite de atasco | Medir 30 pepitas con calibrador |
| Densidad aparente de la pepita | Convierte volumen en masa | Llenar 10 ml y pesar |
| Ángulo de reposo | Define el ángulo de la tolva | Inclinar una capa de pepitas hasta que deslice |
| Volumen real de la celda | Confirma los 0.25 ml nominales | Pesaje de 10 celdas, error frente a 2.50 ml |
| Tiempo real de avance | Confirma la estimación de 0.15 s | Cronometrar 20 avances con video |
| Motor y driver disponibles | Decide opción A o B | Confirmar con Mario |

Validación 6 (criterio de prueba de volumen): error por celda = (masa medida / densidad aparente - 0.25 ml) / 0.25 ml x 100. Se acepta si el error está dentro de 10 %, criterio propuesto y por acordar con el equipo.

---

## 10. Coordinación con el equipo

- **Armando (cad.md):** la rueda reemplaza las tres lanzaderas. Hay que actualizar la sección de dosificación, la lista de materiales y las pruebas T1 a T7.
- **Mario (fsm_core.h, firmware):** cambia el significado de T_ON y T_OFF, y agrega el origen y el conteo de pasos. Si se elige la opción B, también la corrección por lote.
- **Nicolás (fsm.md, tiempos.md):** actualizar la tabla de tiempos y el método de calibración, que ahora calibra t_mov en vez de T_ON.
- **Freddy (protocolo):** agregar la prueba de volumen por celda y la prueba de origen.

Cifras de `cad.md` usadas en este documento (tomadas del resumen de la sesión, verificar contra el archivo): cavidad de 10 x 5 x 5 mm, 0.25 ml por pulso, tolva de 47.3 ml geométricos, 160 pulsos, colector a 35 grados, pepita máxima de 2.0 mm, holguras de 0.20 a 0.30 mm.

---

## 11. Verificaciones realizadas

1. Volumen de la celda: 5 x 5 x 10 = 250 mm3 = 0.25 ml, y 20 celdas = 5.00 ml.
2. Paredes positivas en el fondo (1.87 mm) y en el borde (2.85 mm).
3. Recalculo con script de Python: paso angular, pasos por celda (100 en opción A, 127.37 en opción B) y acumulación de error en la opción B (12.6 medios pasos en 20 celdas).

Lo que no está verificado: volumen real de la celda, tiempo de avance, densidad y tamaño de la pepita, comportamiento del llenado y todo lo medido. Son supuestos o estimaciones.
