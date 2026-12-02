# Guía de programación y simulación: mezcladora RGB (mecánica v12)

Para: Camila (programación y simulación). De: Santiago, con apoyo de Claude.
Práctica 6, "Sistema de mezcla de pinturas", Digitales y Laboratorio, UMNG, 2026-II. Docente: Luisa Fernanda García Vargas.

## 0. Cómo leer este documento

Cada dato lleva una etiqueta:

- **[CAD]**: sale del modelo mecánico v12 (geometría verificada en CAD, no probada físicamente).
- **[GUÍA]**: sale del PDF de la guía de la práctica o de su rúbrica.
- **[PROPUESTA]**: lo propone este documento para que lo decidan ustedes; no está medido ni comprobado.
- **[POR CONFIRMAR]**: falta un dato real (medición, etiqueta del componente, respuesta de la docente).

Nada de lo que aparece aquí se ha probado con hardware. Los tiempos y umbrales son valores de arranque que se calibran con la máquina real. No presenten ningún número de este documento como medido.

Esta guía reemplaza, en lo que se refiere a la dosificación, las ideas anteriores de "pulsos de 0,25 ml" y de lanzadera con solenoide: ahora la unidad de dosis es **una pepita** (un alveolo de la rueda).

---

## 1. Qué hace la máquina (lógica mecánica)

### 1.1 Cadena de dosificación

Hay tres módulos idénticos, uno por color (R, G, B). Cada módulo es una rueda dosificadora vertical movida por un motor paso a paso 28BYJ-48:

1. La tolva del módulo guarda pepitas de un solo color y las deja caer a un alveolo de la rueda cuando este pasa por arriba.
2. La rueda gira de a un alveolo por paso de dosificación. Abajo, la pepita sale de la rueda, cruza el sensor **G_in** (IR, en un collar del conducto) y baja por una canaleta.
3. La canaleta entrega la pepita al embudo del puerto del mezclador. Allí cruza el sensor **G_out** (anillo con dos haces cruzados) y cae al vaso mezclador.
4. Cuando están dosificados los tres colores, un motor DC con paleta mezcla durante 5 s.
5. Un servo SG90 desplaza una placa-compuerta y las pepitas mezcladas salen al vaso final.

Los tres colores se dosifican en secuencia (R, luego G, luego B), nunca al mismo tiempo. Esto lo exige la guía y además simplifica todo (ver 3.3 y 3.4).

### 1.2 Datos mecánicos que condicionan el código

| Dato | Valor | Etiqueta |
|---|---|---|
| Pepita | Ø 4,05 mm (modelada Ø 4,01), 0,10 g | [POR CONFIRMAR] medir con calibrador |
| Alveolos por rueda | 25 | [CAD] |
| Paso entre alveolos | 14,4 grados | [CAD] |
| Alveolo en reposo | uno queda en la boca de la tolva (90 grados) y un tabique en la descarga (270 grados) | [CAD] |
| Momento de la salida | la pepita sale a mitad del paso (el alveolo cruza la ventana de descarga a 7,2 grados de avance) | [CAD] |
| Sensor Hall (KY-003) | fijo en la carcasa, a 180 grados; imán de neodimio de 12 mm y 1,5 a 2 mm de espesor pegado en la rueda a 3,6 grados | [CAD] |
| Entrehierro imán a Hall | 1,7 mm | [CAD], a calibrar |
| Compuerta SG90 | recorrido de la placa 10 mm; brazo de 9 mm; el brazo gira 67,5 grados entre cerrado y abierto | [CAD] (calculado) |
| Orificio de la compuerta | Ø 8 mm | [CAD] |
| Mezclador | paleta de dos aspas movida por un motor DC (el modelo lo dibuja como RB04M022) | [CAD] |
| Sensores de paso | G_in: 3 collares (uno por canal, dos haces cada uno). G_out: 3 anillos (uno por puerto, dos haces cruzados cada uno). En total 12 pares LED IR + fototransistor | [CAD] |
| Altura total de la máquina v12 | 278 mm | [CAD] |

### 1.3 Consecuencias directas para el firmware

- **Un paso de dosis = 14,4 grados de rueda = una pepita liberada**, siempre que el alveolo correspondiente esté cargado.
- La rueda gira siempre en el mismo sentido. No hay marcha atrás.
- **El arco de alveolos cargados** es el que va de la tolva (90 grados) a la descarga (270 grados), pasando por los 180 grados, es decir unos 12 alveolos. Al encender la máquina por primera vez ese arco puede estar vacío: los primeros pasos no sueltan pepita. Por eso la dosificación **no se puede hacer a lazo abierto "n pasos = n pepitas"**: se cuenta con G_in (ver 4.3).
- Los 25 alveolos no dan un número entero de pasos de motor (ver 4.1).
- El Hall **no** está en la posición de reposo: el imán llega al Hall cuando la rueda ha girado unos 176,4 grados (12,25 alveolos). Sirve como referencia absoluta para encontrar el reposo (ver 4.2).

---

## 2. Inventario y plan de actuadores y sensores

| Elemento | Cantidad | Estado | Observación |
|---|---|---|---|
| ESP-32 (guía lo exige) | 1 | [POR CONFIRMAR] | Confirmar modelo: DevKit de 30 o 38 pines, WROOM o WROVER |
| Motor 28BYJ-48 con ULN2003 | 3 | Tiene 1 en casa; faltan 2 | Versión de 5 V (confirmar que no sea la de 12 V) |
| Servo SG90 | 1 | [POR CONFIRMAR] | Compuerta de salida |
| Sensor Hall KY-003 | 3 | [POR CONFIRMAR] | Uno por rueda |
| Imán de neodimio 12 x 1,5 a 2 mm | 3 | [POR CONFIRMAR] | Uno por rueda |
| Pares LED IR + fototransistor | 12 | [POR CONFIRMAR] | Dimensiones y referencia pendientes |
| Motor DC de mezcla | 1 | Tiene un motor amarillo | Santiago lo recuerda como de 12 V; el listado del CAD lo anota como RB04M022 de 6 V. **Confirmar en la etiqueta**: cambia la fuente y el driver. Tiene además otro motor DC "normal, mediano" cuyas medidas no se han dado |
| Driver del motor DC | 1 | [PROPUESTA] | Optoacoplador PC817 + MOSFET de nivel lógico (candidato IRLZ44N) + diodo 1N4007 en antiparalelo + condensador de 470 uF, como en el diseño de potencia que ya tenían |
| Registros 74HC595 | 2 | [PROPUESTA] | Para ahorrar pines de los 3 motores (ver 3.2) |
| LED de alarma + resistencia | 1 | [PROPUESTA] | Se mantiene encendido hasta RESET (guía) |
| Entradas de usuario | 4 interruptores de código, START, RESET, PARO | [PROPUESTA] | |
| Fuente | 1 | [POR CONFIRMAR] | Ver 3.1 |

---

## 3. Arquitectura eléctrica propuesta

### 3.1 Alimentación [PROPUESTA]

| Riel | Alimenta | Notas |
|---|---|---|
| 5 V | ESP-32, 3 x ULN2003 con 28BYJ-48, SG90 | Un solo motor 28BYJ-48 se mueve a la vez, así que la corriente es la de uno (orden de 0,2 a 0,3 A, dato de hoja de datos genérica, [POR CONFIRMAR]). El SG90 puede dar picos de varios cientos de mA: usar condensador de 470 uF cerca del servo y, si el ESP-32 se reinicia, separar su riel |
| Riel del motor DC | Motor de la paleta | Según la etiqueta: 6 V o 12 V. Corriente de rotor bloqueado desconocida: medirla |
| Tierras | GND lógica y GND potencia | Se unen en un solo punto (estrella), cerca de la fuente |

### 3.2 Pines del ESP-32 [PROPUESTA, sin verificar contra la placa real]

Se asume un DevKit de 38 pines. Evita los pines de flash (6 a 11), los de arranque (0, 12, 15) y usa los GPIO 34, 35, 36, 39 solo como entradas (no tienen resistencia pull-up interna: poner 10 kOhm externos a 3,3 V). Si la placa es WROVER, los GPIO 16 y 17 chocan con la memoria: moverlos.

| Función | GPIO | Dirección | Nota |
|---|---|---|---|
| 74HC595 DATA | 23 | Salida | Los dos registros en cadena dan 16 salidas; se usan 12 (4 por motor) |
| 74HC595 CLK | 18 | Salida | |
| 74HC595 LATCH | 19 | Salida | |
| SG90 (señal) | 13 | Salida PWM (LEDC, 50 Hz) | |
| Motor DC PWM | 14 | Salida PWM | 1 kHz de arranque (el PC817 es lento: no subir de unos pocos kHz) |
| Motor DC DIR | 27 | Salida | Solo si el driver es un puente H; con un solo MOSFET no se usa |
| LED de alarma | 2 | Salida | Coincide con el LED de la placa |
| START | 21 | Entrada, pull-up interna | Pulsador a GND |
| RESET | 17 | Entrada, pull-up interna | Pulsador a GND |
| PARO | 16 | Entrada, pull-up interna | Pulsador a GND (ver 5.5) |
| CÓDIGO bit 0 a 3 | 4, 32, 33, 25 | Entradas, pull-up interna | Interruptor DIP, activo en bajo |
| Hall R, G, B | 34, 35, 36 | Entradas | KY-003 alimentado a 3,3 V; pull-up de 10 kOhm externa |
| G_in (los 3 canales unidos con OR) | 39 | Entrada | Ver 3.4 |
| G_out (los 3 anillos unidos con OR) | 26 | Entrada | Ver 3.4 |
| Libres | 22, 5, 12, 15 | | 22 sirve para un zumbador opcional |

Mapa del 74HC595 [PROPUESTA]: nibble bajo = motor R (IN1 a IN4 de su ULN2003), nibble siguiente = motor G, siguiente = motor B, el último nibble queda libre. Los ULN2003 suelen funcionar con lógica de 3,3 V; comprobarlo en el banco.

### 3.3 Por qué un solo motor se mueve a la vez

Porque la dosificación es secuencial (guía), un solo motor paso a paso consume corriente en cualquier instante. Las bobinas de los otros dos se dejan **apagadas** (se escribe 0000 en su nibble) para que no se calienten ni se muevan.

### 3.4 Sensores de paso: OR por hardware [PROPUESTA]

Como solo un color se dosifica a la vez, las tres señales G_in se pueden unir en una (puerta OR o fototransistores en serie) y lo mismo las tres G_out. El firmware sabe qué color está activo, así que no pierde información. Cada sensor tiene dos haces: también se unen en OR (se detecta la pepita si cualquiera de los dos se interrumpe).

Circuito de cada par, valores de arranque [PROPUESTA]: LED IR de 940 nm con resistencia de unos 330 Ohm a 3,3 V (alrededor de 5 mA) y fototransistor con pull-up de 10 kOhm. Conviene un comparador (LM393 o equivalente) con ajuste de umbral, o un buffer Schmitt (74HC14), para no depender de la luz ambiente. Una pepita de Ø 4 mm que cae a uno o dos m/s interrumpe el haz de 1 a 4 ms aproximadamente (estimación, no medida): la lectura debe hacerse por **interrupción** (flanco), no por sondeo lento.

---

## 4. Algoritmos clave

### 4.1 Pasos del motor 28BYJ-48 y 25 alveolos

- En medio paso hay nominalmente 4096 pasos por vuelta de rueda (2048 en paso completo). La relación real del 28BYJ-48 es 63,684:1 (no exactamente 64:1), lo que da unos 4076 medios pasos por vuelta. **Mídanlo**: cuenten los pasos entre dos flancos consecutivos del Hall y guarden el resultado como `SPR_REAL`.
- 25 alveolos dan 163,84 medios pasos por alveolo (con 4096). No es entero: si siempre se avanzan 164 pasos se acumula error de 0,16 pasos por alveolo.
- **Solución [PROPUESTA]**: llevar un contador entero de alveolos `k` y calcular la posición objetivo `pos(k) = round(k * SPR / 25)`. Cada avance mueve `pos(k+1) - pos(k)` pasos (alternando 163 y 164). Así no hay deriva acumulada y cada 25 alveolos se vuelve exactamente a la misma posición.
- Secuencia de medio paso para las 4 bobinas (IN1, IN2, IN3, IN4 del ULN2003): `1000, 1100, 0100, 0110, 0010, 0011, 0001, 1001`. Si el motor vibra pero no gira, el orden de cables está cruzado.
- Velocidad de arranque [PROPUESTA]: 3 ms por medio paso (unos 0,5 s por alveolo, 25 s para 50 pepitas). Bajar a 2 ms si el motor lo soporta sin perder pasos. No usar menos de 1,5 ms sin rampa. Los tiempos de ciclo del visor 3D son ilustrativos, no los tomen como medidos.

### 4.2 Búsqueda de origen con el Hall (HOME)

Al encender y después de cada RESET (o de un fallo) hay que sincronizar la rueda:

1. Girar la rueda hacia adelante (solo en el sentido de dosificación) hasta detectar el flanco del KY-003 de ese módulo. Poner un límite de pasos igual a una vuelta más un margen (por ejemplo 1,2 x `SPR_REAL`); si no aparece, FALLO_HALL.
2. Desde ese flanco, avanzar `OFFSET_HOME` pasos para llegar a la posición de reposo (un alveolo en la boca de la tolva y un tabique en la descarga). **Valor nominal [PROPUESTA, calcular]**: el imán queda alineado con el Hall cuando la rueda ha girado 176,4 grados desde el reposo, es decir `4096 * 176,4 / 360 = 2007` medios pasos. Para volver al reposo hay que seguir hasta completar la vuelta: `SPR - 2007 = 2089` medios pasos desde el centro de la señal del Hall. Como el KY-003 tiene una ventana de activación de ancho desconocido, **midan** el inicio y el final de la señal y usen el centro. Verifiquen mirando la rueda: en reposo debe haber un alveolo centrado bajo la tolva.
3. Poner `k = 0`. A partir de aquí se cuenta por alveolos.
4. Cada 25 alveolos (una vuelta) volver a mirar el flanco del Hall. Si aparece fuera de ±5 pasos de lo esperado, ajustar la posición; si se repite varias veces, FALLO_PASOS (el motor pierde pasos).

Para el visor 3D y la animación se tomó el Hall como "indicador de vuelta completa"; en el CAD real el Hall actúa a unos 12 alveolos del reposo, como se explicó arriba. Sigan lo del CAD.

### 4.3 Dosificación de un color en lazo cerrado con G_in

Objetivo: entregar exactamente `n` pepitas del color `c` (n sale de la tabla de recetas, sección 6).

```
contar_G_in = 0
para cada alveolo (máximo n + 13 + margen intentos):
    si PARO: abortar
    avanzar un alveolo del motor c (algoritmo de 4.1)
    esperar hasta T_VENTANA_GIN para ver un pulso en G_in
    si hubo pulso: contar_G_in += 1
    si contar_G_in == n: terminar de girar
esperar hasta T_DRENAJE a que G_out cuente n pepitas
comparar con G_in
```

Por qué así:

- **Se detiene con G_in y no con G_out**: G_in está justo debajo de la rueda, así que el pulso llega pocos milisegundos después de la liberación. G_out está al final de la canaleta, con un retardo de décimas de segundo: si se parara con G_out, la rueda ya habría soltado pepitas de más.
- Un alveolo vacío (arco sin cargar) simplemente no produce pulso; el lazo sigue girando. El máximo de intentos evita girar para siempre si la tolva se agotó: FALLO_TOLVA_VACÍA.
- **G_out verifica**: si después de `T_DRENAJE` G_out contó menos que G_in, una pepita se atascó en la canaleta o el embudo: FALLO_ATASCO. Si contó más, hubo doble paso o ruido: registrarlo y decidir si es fallo.
- Para cada color con `n = 0` en la receta se omite el estado entero.

### 4.4 Compuerta SG90

- El brazo del servo gira 67,5 grados entre cerrado y abierto [CAD]. Con la regla habitual del SG90 (en torno a 10 us por grado, **depende del servo**) son unos 700 a 750 us de diferencia de pulso. Definan `GATE_CERRADO_US` y `GATE_ABIERTO_US = GATE_CERRADO_US + ~715` y calíbrenlos moviendo la placa a mano hasta que el orificio de Ø 8 mm quede abierto o cerrado. El sentido (suma o resta) lo da el montaje.
- Arrancar siempre con la compuerta **cerrada** antes de dosificar. El SG90 solo mantiene su posición mientras recibe pulsos.
- Tiempo de descarga [PROPUESTA]: `T_DESCARGA_MS = 3000` de arranque; el correcto se calibra viendo cuánto tarda en vaciarse el vaso.

### 4.5 Motor DC de mezcla

- Arranque suave: rampa de PWM de 0 a 100 % en unos 0,5 s, marcha 5 s (tiempo de mezcla propuesto por el equipo), parada. Esto sirve para el ítem 9 de la rúbrica (arranque, operación y parada coherentes con la secuencia).
- Mientras el motor gira, no se mueve ninguna rueda ni la compuerta.
- Medir la corriente real de arranque y de rotor bloqueado antes de elegir el MOSFET.

---

## 5. Máquina de estados (control Moore)

### 5.1 Estados [PROPUESTA]

| Estado | Salidas (Moore) | Se sale cuando |
|---|---|---|
| S_INIT | Compuerta cerrada, motores sin energía, LED apagado | Termina HOME de las 3 ruedas |
| S0_REPOSO | Todo apagado, compuerta cerrada | START con código válido (1 a 10) |
| S1_DOSIS_R | Motor R activo, G y B sin energía | G_in contó n_R y G_out confirmó (o se omite si n_R = 0) |
| S2_DOSIS_G | Motor G activo | Igual con n_G |
| S3_DOSIS_B | Motor B activo | Igual con n_B |
| S4_MEZCLA | Motor DC con PWM, ruedas quietas | Pasan 5 s |
| S5_DESCARGA | Compuerta abierta durante `T_DESCARGA` y luego cierra | Compuerta cerrada |
| S6_FIN | LED de alarma encendido | RESET (la guía pide que dure hasta el RESET) |
| S7_FALLO | Todo apagado excepto un patrón de LED que identifique el fallo | RESET |

El código se lee **una sola vez** al aceptar START (se guarda en un registro): así un cambio accidental del interruptor durante el ciclo no altera la mezcla.

### 5.2 Transiciones principales

```
S_INIT --HOME ok--> S0_REPOSO
S0 --START y 1<=código<=10--> S1_DOSIS_R   (saltar a la siguiente si n = 0)
S1 --objetivo cumplido--> S2 --> S3 --> S4_MEZCLA --5 s--> S5_DESCARGA --> S6_FIN
S6 --RESET--> S_INIT (o S0 si el HOME ya es válido)
Cualquier estado --PARO--> S7_FALLO (sin dejar motores energizados)
S1/S2/S3 --lazo agotado, sin Hall, G_in o G_out incoherentes--> S7_FALLO
```

### 5.3 Reglas que deben cumplirse siempre

- **Nunca dos motores de rueda activos a la vez** (no solapamiento). Verifíquenlo en simulación con un chequeo explícito (aserción).
- La compuerta no se abre antes de terminar la mezcla.
- El LED de fin no se enciende hasta que termina la descarga.
- Todas las salidas se deciden desde el estado (Moore), no desde las entradas.

### 5.4 Qué entrega esta FSM a la rúbrica

Ítem 5 (diagrama de estados completo con reposo, dosificación por color, mezcla y finalización), ítem 6 (diagramas de tiempo), ítem 7 (secuencia sin solapamientos), ítem 8 (temporización) e ítem 9 (motor DC). Los estados S_INIT y S7_FALLO son un valor agregado frente al mínimo de la guía; si el diagrama les parece demasiado grande para la sustentación, pueden presentar S_INIT y S7 como un solo bloque "gestión de fallos y origen".

### 5.5 PARO

El PARO en software detiene las salidas, pero un PARO "real" debería cortar también la energía de los motores por hardware (un contacto normalmente cerrado en el riel). Decídanlo con Santiago; mientras tanto, el firmware debe tratar PARO como prioridad máxima y dejar los 3 nibbles del 74HC595 en cero.

---

## 6. Recetas (10 colores)

La guía pide 5 ml por lote. La convención del equipo es 50 pepitas por lote (0,10 g cada una, 5 g): **[POR CONFIRMAR con la docente]**, porque 5 ml de volumen y 5 g de masa no son lo mismo para pepitas de bisutería.

| Código | Color | Proporción de la guía | R | G | B | Total | Masa |
|---|---|---|---|---|---|---|---|
| 1 | Rojo | 100 % R | 50 | 0 | 0 | 50 | 5,0 g |
| 2 | Verde | 100 % G | 0 | 50 | 0 | 50 | 5,0 g |
| 3 | Azul | 100 % B | 0 | 0 | 50 | 50 | 5,0 g |
| 4 | Amarillo | 50 % R, 50 % G | 25 | 25 | 0 | 50 | 5,0 g |
| 5 | Cian | 50 % G, 50 % B | 0 | 25 | 25 | 50 | 5,0 g |
| 6 | Magenta | 50 % R, 50 % B | 25 | 0 | 25 | 50 | 5,0 g |
| 7 | Naranja | 75 % R, 25 % G | 36 | 12 | 0 | 48 | 4,8 g |
| 8 | Morado | 75 % B, 25 % R | 12 | 0 | 36 | 48 | 4,8 g |
| 9 | Verde claro | 75 % G, 25 % R | 12 | 36 | 0 | 48 | 4,8 g |
| 10 | Gris | 33 % cada uno | 17 | 17 | 17 | 51 | 5,1 g |

Notas:

- Con 50 pepitas, 75:25 no es exacto (37,5 y 12,5). Las opciones son: **36:12** (proporción exacta, 4,8 g en total), **37:12** (4,9 g, el "conteo ajustado" del visor 3D, 75,5:24,5) o **38:12** (50 pepitas, 76:24). Elijan una según qué evalúe la docente (proporción o total) y déjenla en la tabla como constante fácil de cambiar.
- El gris a 17:17:17 da 51 pepitas (5,1 g, +2 %). La alternativa 17:17:16 da 50 pepitas pero rompe la igualdad entre colores.
- La tabla se guarda en el firmware como constante (arreglo de 10 filas); el cálculo de cuántas pepitas aporta cada color debe estar documentado en el informe (ítem 4 de la guía: "cálculo de volúmenes para cada color").

---

## 7. Parámetros calibrables

Todos van en un bloque de constantes al inicio del firmware, con comentario y unidad.

| Constante | Valor de arranque | Origen | Cómo calibrarla |
|---|---|---|---|
| `SPR_REAL` (medios pasos por vuelta) | 4096 | Nominal | Contar pasos entre dos flancos del Hall |
| `T_PASO_US` | 3000 | [PROPUESTA] | Bajar hasta que el motor empiece a perder pasos y subir 30 % |
| `OFFSET_HOME` | 2089 | Cálculo de 4.2 | Medir la ventana del Hall y verificar a ojo |
| `T_VENTANA_GIN_MS` | 150 | [PROPUESTA] | Medir con osciloscopio el retardo liberación a G_in |
| `T_DRENAJE_MS` | 1000 | [PROPUESTA] | Medir el retardo G_in a G_out de la canaleta |
| `MAX_INTENTOS` | n + 15 | 12 alveolos del arco + margen | Ajustar tras ver llenado real |
| `T_MEZCLA_MS` | 5000 | [PROPUESTA] del equipo | |
| `PWM_MEZCLA` | 100 % tras rampa | [PROPUESTA] | Según el motor real |
| `GATE_CERRADO_US` / `GATE_ABIERTO_US` | 1000 / ~1715 (sentido por definir) | [PROPUESTA] | A mano con la compuerta |
| `T_DESCARGA_MS` | 3000 | [PROPUESTA] | Ver cuánto tarda en vaciarse el vaso |
| Antirrebote de botones | 20 ms | [PROPUESTA] | |
| Anchura mínima de pulso de G_in/G_out | 0,5 ms | [PROPUESTA] | Según la pepita real |

---

## 8. Esqueleto de código (Arduino-ESP32, C++), solo para arrancar

Este fragmento ilustra el acumulador de pasos, la interrupción de los sensores y el lazo de dosificación. No está compilado ni probado en una placa. Los nombres y el cableado se adaptan a lo que ustedes decidan.

```cpp
// ---------- Constantes (ver sección 7) ----------
const int      N_ALVEOLOS   = 25;      // alveolos por rueda [CAD]
int            SPR_REAL     = 4096;    // medios pasos por vuelta (medir)
const uint32_t T_PASO_US    = 3000;    // tiempo entre medios pasos
const uint32_t T_VENTANA_GIN_MS = 150; // espera del pulso de G_in tras cada alveolo

// Secuencia de medio paso para IN1..IN4 (bit0 = IN1)
const uint8_t SEQ[8] = {0b0001, 0b0011, 0b0010, 0b0110, 0b0100, 0b1100, 0b1000, 0b1001};

// ---------- Estado de las ruedas ----------
int  fase[3]  = {0, 0, 0};   // índice 0..7 dentro de la secuencia, por motor
int  k[3]     = {0, 0, 0};   // alveolos avanzados desde el reposo, por motor (módulo 25)

// ---------- Contadores de sensores (se actualizan en interrupción) ----------
volatile uint32_t cuentaGin  = 0;
volatile uint32_t cuentaGout = 0;
volatile uint32_t tUltGin = 0, tUltGout = 0;
const uint32_t ANTIRREBOTE_US = 500;      // pulsos más cercanos se descartan

void IRAM_ATTR isrGin()  { uint32_t t = micros(); if (t - tUltGin  > ANTIRREBOTE_US) { cuentaGin++;  tUltGin  = t; } }
void IRAM_ATTR isrGout() { uint32_t t = micros(); if (t - tUltGout > ANTIRREBOTE_US) { cuentaGout++; tUltGout = t; } }

// ---------- Salida a los 74HC595 (12 bobinas: 3 motores x 4) ----------
uint8_t bobinas[3] = {0, 0, 0};            // 4 bits por motor; 0 = sin energía
void escribirBobinas() {
  uint16_t palabra = (bobinas[2] << 8) | (bobinas[1] << 4) | bobinas[0];
  digitalWrite(PIN_LATCH, LOW);
  shiftOut(PIN_DATA, PIN_CLK, MSBFIRST, palabra >> 8);    // chip lejano (ajustar al cableado)
  shiftOut(PIN_DATA, PIN_CLK, MSBFIRST, palabra & 0xFF);
  digitalWrite(PIN_LATCH, HIGH);
}

// Posición objetivo (en medios pasos) del alveolo número j desde el reposo
int posObjetivo(int j) { return (int)(((long)j * SPR_REAL + N_ALVEOLOS / 2) / N_ALVEOLOS); }

// Avanza UN alveolo del motor m. Devuelve false si se pulsó PARO.
bool avanzarUnAlveolo(int m) {
  int pasos = posObjetivo(k[m] + 1) - posObjetivo(k[m]);  // alterna 163 y 164 (con 4096)
  for (int i = 0; i < pasos; i++) {
    if (paroPulsado()) { bobinas[m] = 0; escribirBobinas(); return false; }
    fase[m] = (fase[m] + 1) & 7;                          // siempre en el mismo sentido
    bobinas[m] = SEQ[fase[m]];
    escribirBobinas();
    delayMicroseconds(T_PASO_US);
  }
  k[m] = (k[m] + 1) % N_ALVEOLOS;
  return true;
}

// Dosifica 'n' pepitas del color m. Devuelve un código de resultado.
enum Res { OK, FALLO_PARO, FALLO_TOLVA_VACIA, FALLO_ATASCO };
Res dosificar(int m, int n) {
  if (n == 0) return OK;                                  // este color no entra en la receta
  cuentaGin = 0; cuentaGout = 0;
  int intentos = 0;
  while (cuentaGin < (uint32_t)n && intentos < n + 15) {  // 15 = arco de 12 alveolos + margen
    if (!avanzarUnAlveolo(m)) return FALLO_PARO;
    intentos++;
    uint32_t t0 = millis();                               // esperar el pulso de G_in de este alveolo
    uint32_t antes = cuentaGin;
    while (cuentaGin == antes && millis() - t0 < T_VENTANA_GIN_MS) { /* espera */ }
  }
  bobinas[m] = 0; escribirBobinas();                      // dejar el motor sin energía
  if (cuentaGin < (uint32_t)n) return FALLO_TOLVA_VACIA;
  uint32_t t0 = millis();                                 // verificación con G_out
  while (cuentaGout < (uint32_t)n && millis() - t0 < 1000) { /* espera T_DRENAJE */ }
  return (cuentaGout >= (uint32_t)n) ? OK : FALLO_ATASCO;
}
```

Para la FSM completa, usen una variable `estado` con `switch` y una función `salidas(estado)` que asigne las salidas solo desde el estado (Moore), manteniendo aparte las funciones largas como `dosificar()`.

---

## 9. Simulación

Esto pesa 3,0 puntos (ítem 10 de la rúbrica: simulación completa, coherente con el diagrama de bloques y el esquemático, con evidencias del funcionamiento). Se propone trabajar en tres capas:

### 9.1 Capa 1: lógica en computador

La FSM (estados, recetas, no solapamiento) se prueba en C++ en el computador con pruebas automáticas (por ejemplo, un archivo de pruebas con `assert`). Casos mínimos:

- Para cada una de las 10 recetas, el número de alveolos entregados por color coincide con la tabla de la sección 6.
- Nunca hay dos motores activos al mismo tiempo (revisar en todos los pasos de todas las recetas).
- PARO apaga todo desde cada estado.
- Código inválido (0, 11 a 15) no inicia el ciclo.
- Alveolo vacío al comienzo (arco sin cargar): el lazo gira hasta recibir n pulsos de G_in.
- Falla simulada de G_out (menos pulsos que G_in): termina en FALLO_ATASCO.

### 9.2 Capa 2: circuito en Proteus (ítem 10)

[POR CONFIRMAR] Si Proteus (Santiago tiene la versión 9) incluye el ESP-32 en su biblioteca. Plan en orden de preferencia:

1. Si existe un modelo de ESP-32 simulable y se puede cargar el firmware, usarlo con el esquemático real.
2. Si no, usar un microcontrolador equivalente que sí exista (por ejemplo un modelo tipo Arduino) corriendo la misma lógica, y **declararlo por escrito** en el informe como sustituto por falta de modelo del ESP-32.
3. Avisar a la docente de la discrepancia entre la guía (exige ESP-32) y el ítem 4 de la rúbrica (habla de diseño sin microcontroladores): hay una pregunta pendiente a la docente sobre esto.

Qué mostrar en Proteus para que sea evidencia:

- Motores paso a paso (el modelo genérico de Proteus basta) que giren solo cuando toca, uno a la vez.
- Instrumento lógico o analizador de estados para las salidas por estado: de ahí salen los diagramas de tiempo medidos (ítem 6 y Análisis 2 de la guía).
- Los sensores **no se pueden simular físicamente**: emúlenlos con generadores de pulsos o con un bloque de comportamiento que genere un pulso en G_in unos 100 ms después de cada alveolo y otro en G_out unos 300 ms después. Indiquen claramente en el informe que esos retardos son supuestos.
- Un interruptor en lugar del Hall: el flanco del KY-003 se emula con un pulsador o con un generador sincronizado al avance de la rueda.
- La carga del motor DC: motor genérico con driver MOSFET y diodo de rueda libre, con osciloscopio virtual para ver el PWM y la rampa.

### 9.3 Capa 3: comparar con el modelo 3D

El visor 3D de la máquina (artefacto aparte, versión v15 compacta; la mecánica v12 que se va a imprimir usa la misma lógica de rueda de 25 alveolos y dosificación por pepitas) sirve para ilustrar la secuencia en la sustentación, pero sus tiempos son ilustrativos y no deben citarse como datos.

---

## 10. Pruebas mínimas

| # | Prueba | Criterio de aceptación [PROPUESTA] |
|---|---|---|
| P1 | Giro de una rueda sin pepitas: 25 alveolos y vuelta al reposo | El Hall aparece una vez por vuelta y el reposo se repite |
| P2 | Medición de `SPR_REAL` (5 vueltas) | Dispersión menor que 2 pasos |
| P3 | Rueda con pepitas, una vuelta | 25 pulsos en G_in (cuando el arco está cargado) |
| P4 | Dosis de 50 pepitas de un color, 5 repeticiones | G_in igual a 50 en todas; G_out igual a G_in; registrar tiempos |
| P5 | Las 10 recetas completas | Conteo por color igual a la tabla; masa total registrada con balanza |
| P6 | PARO en cada estado | Nada energizado, LED de fallo |
| P7 | Compuerta: abrir, vaciar, cerrar, repetir | Vaciado completo, sin pepitas atrapadas |
| P8 | Motor DC: arranque, 5 s, parada; corriente medida | Corriente pico menor que la capacidad del MOSFET con margen |
| P9 | Ciclo completo continuo, 3 repeticiones por receta | Sin intervención manual |

Registren siempre en tablas: valor medido, valor esperado, error porcentual por canal (Análisis 1 de la guía) y el error total respecto al lote nominal. Solo datos reales; lo que sea supuesto se rotula como tal.

---

## 11. Riesgos y preguntas abiertas

Para Santiago:

1. ¿Qué placa ESP-32 es (pines, WROOM o WROVER)?
2. ¿El motor DC es el amarillo de 12 V o el RB04M022 de 6 V? Confirmar en la etiqueta. ¿Y el otro motor DC "mediano" se usaría en su lugar?
3. ¿Cuántos 28BYJ-48 y KY-003 tienen realmente y cuáles faltan por comprar?
4. ¿Qué fuente tienen (tensión y corriente)?

Para la docente:

1. ¿La equivalencia "5 ml = 50 pepitas de 0,10 g" es aceptable?
2. Para los colores 75:25, ¿importa más la proporción exacta o el total de 50?
3. ¿Se acepta simular con un modelo equivalente si Proteus no tiene el ESP-32? ¿Cómo se concilia con el ítem 4 de la rúbrica?

Riesgos técnicos que pueden cambiar el firmware:

- Los alveolos podrían no cargarse bien desde la tolva (atascos o pepitas en arco): el lazo cerrado por G_in lo toleraría, pero un atasco permanente causa FALLO_TOLVA_VACÍA.
- La ventana del Hall con imán de 12 mm podría ser demasiado ancha para ubicar con precisión el reposo: en ese caso conviene tomar el flanco de subida y el de bajada y usar su punto medio.
- La pepita podría rebotar y producir dos pulsos en G_out: el antirrebote y la comparación con G_in lo detectan.
- Los sensores IR dependen de la luz ambiente: probar con luz de sala y con luz directa.
- Los números de esta guía (tiempos, pines, corrientes, valores del servo) son de arranque y hay que medirlos.

---

## 12. Orden de trabajo sugerido

1. Definir pines definitivos y alimentación con Santiago (secciones 2 y 3).
2. Escribir la FSM y las pruebas en computador (capa 1).
3. Armar el esquemático y la simulación (capa 2) usando la misma tabla de recetas.
4. Con la rueda impresa y un motor 28BYJ-48 reales: P1, P2 y P3 (valores para las constantes de la sección 7).
5. Cuando haya más módulos: P4 y siguientes.
6. Mantener el informe IEEE actualizado con datos reales en cada paso.
