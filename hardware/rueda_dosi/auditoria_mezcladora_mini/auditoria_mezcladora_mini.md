# Auditoría de diseño: mezcladora mini de pepitas (versión SolidWorks, 300 mm)

Revisión crítica antes de imprimir. Fecha: 25/10/2026. Revisor: Claude (rol de revisor mecánico y mecatrónico).

```
[ESTADO DEL PROYECTO]
Veredicto de impresión:  NO LISTO para imprimir el ensamble completo.
                         Sí conviene imprimir ya las probetas de la sección 11 (etapas 0 y 1).
Bloqueos críticos:       4 geométricos (B1 a B4), comprobados con cálculo sobre la geometría real.
Motor 28BYJ-48:          el cuerpo cabe; el acople a la rueda actual NO sirve (B4).
TCRT5000:                no está modelado; no hay referencia de origen en ninguna rueda.
5 g:                     el diseño cuenta pepitas (50 fijas); no mide masa ni volumen.
```

---

## 1. Alcance, fuentes y método

### 1.1 Fuentes revisadas

| Fuente | Qué aporta | Estado |
|---|---|---|
| `solidworks_mini\piezas\*.SLDPRT` (23) | Geometría de cada pieza | Sin cambios desde su generación (23/10, 05:04 a 05:06) |
| `solidworks_mini\piezas\Mezcladora.SLDASM` y copia en la raíz | Ensamble | Se volvió a guardar el 23/10 a las 12:15, después de la última verificación. No lo abrí (ver 1.3) |
| `mini_def.py` (generador de los scripts `pieza_*.py`) | Cotas y parámetros de cada pieza | Es la fuente de verdad de los .SLDPRT |
| `ensamble_datos.json`, `log_ensamble.txt` | Poses y uniones del ensamble | El log del 23/10 registra 53/53 componentes colocados y 15/15 móviles con uniones calibradas |
| `volumenes.txt` | Volumen de cada pieza por dos métodos | Coincidencia entre el modelo de referencia y SolidWorks |
| `funcionamiento_mezcladora_mini.md` | Descripción del diseño | Idéntico al que generé el 23/10 (comparado byte a byte) |
| `28BYJ-48.PDF` (Kiatronics) y `28byj-48-motor.jpg` | Cotas y par del motor | Las cotas salen del PDF; la foto no se usó para medir |
| Guía "6. SISTEMA DE MEZCLA DE PINTURAS 2026-II" | Requisitos de la práctica | Pide 5 ml por lote (no 5 g), 10 colores, dosificación secuencial y motor DC |
| `traspaso-mezcladora.md` | Firmware y decisiones previas | El firmware descrito (FSM con `T_MEZCLA_MS = 5000`) es del diseño de lanzadera, no de la rueda |

Faltan estas fuentes. Todo lo que dependa de ellas queda como pendiente:

- datasheet del motor DC de 12 V del mezclador;
- datasheet o medidas reales del SG90;
- datasheet del TCRT5000 (usé el de Vishay publicado en la web, ver Fuentes);
- diámetro, masa y material reales de las pepitas;
- medidas del vaso comercial;
- firmware para la versión de rueda.

### 1.2 Método

- No modifiqué ninguno de tus archivos. Todo se calculó sobre una copia.
- Medí la geometría con el gemelo en CadQuery, que se genera de la misma definición (`mini_def.py`) que los scripts de SolidWorks. Sus volúmenes coinciden con los de SolidWorks (`volumenes.txt`) y sus poses son las mismas verificadas en SolidWorks (`log_ensamble.txt`: "colocación verificada 53 de 53").
- Los pasos de las pepitas se comprobaron con búsquedas en anchura sobre una rejilla. Para cada posición del centro de la pepita se verifica si una esfera de 4.01 mm y otra de 4.05 mm cabe sin tocar ninguna pieza, y se busca si existe un camino continuo entre dos zonas. Rejilla de 0.08 a 0.1 mm.
- Los barridos de movimiento (rueda, aspa, compuerta, brazo J, barra, mezclador) se hicieron con intersección de sólidos.
- Los scripts y sus salidas van en la carpeta `auditoria` del zip (sección 13).

### 1.3 Límite importante

No abrí el `.SLDASM` guardado a las 12:15. Si moviste componentes después del 23/10 a las 06:13, las cotas de ensamble de este informe pueden no coincidir. En la sección 12 están los pasos para confirmar las cotas críticas en SolidWorks.

---

## 2. Veredicto de impresión: NO LISTO

Justificación, solo con hallazgos comprobados:

1. **B1. Las pepitas no pueden entrar al vaso de mezcla.** Entre el fondo del pico del embudo y el tope del mezclador hay un hueco vertical de 1.50 mm. La búsqueda de caminos confirma que ninguna pepita de 4.01 o 4.05 mm baja del pico.
2. **B2. Las pepitas quedan atrapadas a la salida de cada sensor.** La cara inferior del sensor G-01 queda 3.02 mm sobre el cono del embudo en su eje. La pepita choca con el borde del agujero del sensor y no puede rodar hacia el centro.
3. **B3. Las pepitas pueden salirse de los alvéolos hacia atrás.** Los alvéolos atraviesan la rueda, y detrás de la rueda hay una cavidad anular abierta: radio 32.8 a 38.75 mm, profundidad axial 9 mm. Una pepita se desliza sin obstáculo desde el alvéolo hasta esa cavidad y se pierde para la dosis.
4. **B4. El acople para el 28BYJ-48 no existe.** El agujero de la rueda es en D simple, para el NEMA 17. El eje del 28BYJ-48 tiene dos planos a 3 mm. Con el agujero actual el eje gira unos 18 grados libres, el doble de un alvéolo (9 grados).

Además hay hallazgos altos que no impiden imprimir piezas sueltas, pero sí operar la máquina:

- la compuerta de cada color está a la entrada y no a la salida, y se cierra sobre la columna de pepitas;
- el fondo del vaso es plano con la salida descentrada;
- no hay referencia de origen;
- falta definir la cantidad en masa o volumen;
- cada depósito tiene poca capacidad.

Lo que sí está demostrado:

- los 23 SLDPRT existen;
- el ensamble se arma sin interferencias en la posición inicial;
- los mecanismos se mueven sin chocar entre sí en los barridos que hice.

Que las pepitas fluyan no está demostrado. La animación de SolidWorks solo mueve piezas.

---

## 3. Hallazgos clasificados

### 3.1 Verificado en CAD o documentación

| # | Hallazgo | Evidencia |
|---|---|---|
| V1 | La rueda tiene 40 alvéolos; cada pepita equivale a 360/40 = 9 grados de rueda | `mini_def.py`: `N_ALV=40`, `PASO_ALV=9.0` |
| V2 | Cada alvéolo admite una sola pepita: la pepita asentada llega a r = 38.025 mm y el aro empieza en r = 38.75, así que sobran 0.725 mm, menos que una pepita | `audit_geo.txt` |
| V3 | Un alvéolo descarga sobre el agujero D6.8 solo cuando su centro está a 1.60 mm (2.40 grados) o menos del eje de salida. Entre dos alvéolos hay 9 grados, así que no pueden descargar dos a la vez | Cálculo en 5.3 (aproximación plana en el canto) |
| V4 | No hay interferencias en estos barridos: rueda, aspa, carcasa, tapa y tolva en 12 ángulos; compuerta en 0, 4.5 y 9 mm; mezclador contra vaso, embudo, cubierta inferior y barra; barra en 0, 3.5 y 7 mm | `mov_cq.txt`, `mov2_cq.txt` |
| V5 | El mecanismo de yugo servo-compuerta sigue la ranura sin chocar en 5 posiciones, si el servo gira en el sentido correcto. Si gira al revés choca a mitad de carrera (24 mm3) | `audit_mov4.txt` |
| V6 | La envolvente del 28BYJ-48 (cotas del PDF) cabe en lugar del NEMA 17 en las 4 orientaciones probadas, sin tocar ninguna otra pieza del ensamble | `audit_28byj.txt` (la única interferencia es eje redondo contra agujero en D, ver B4) |
| V7 | `receta()` reparte siempre exactamente 50 pepitas, también con porcentajes que no dan enteros | Sección 9.3 |
| V8 | El orden R, G, B, mezcla y salida existe, pero solo en la animación de SolidWorks (`mezclar()`) | `ensamble_mezcladora.py` |

### 3.2 Incompatible o incorrecto

| # | Hallazgo | Gravedad |
|---|---|---|
| I1 | Hueco de 1.50 mm entre el pico del embudo y el tope del mezclador: la pepita no entra al vaso (B1) | Crítica |
| I2 | Sensor G-01 a 3.02 mm del cono del embudo: la pepita queda atrapada (B2) | Crítica |
| I3 | Fuga axial de pepitas a la cavidad detrás de la rueda (B3) | Crítica |
| I4 | Agujero en D simple (plano a 2.05 mm del eje) frente al eje del 28BYJ-48 con dos planos de 3 mm entre caras: juego angular de unos 18 grados (B4) | Crítica si se usa el 28BYJ-48 |
| I5 | La compuerta de cada color está a la entrada (entre tolva y rueda), no a la salida como describes. Al cerrarse corta una columna de pepitas | Alta |
| I6 | Fondo del vaso plano con la salida D6 descentrada (r = 15.5): por gravedad solo salen las pepitas que queden sobre el agujero | Alta |
| I7 | La guía pide 5 ml por lote; el pedido dice 5 g; el código reparte 50 pepitas. Ninguna de las tres cosas está relacionada con las otras | Alta |
| I8 | La mezcla de la animación son 3 vueltas, no 5 s; sin velocidad del motor no son equivalentes | Media |

### 3.3 No verificable con los archivos

- Diámetro real, dispersión, masa y material de las pepitas: el diseño usa 4.05 mm y el pedido dice 4.01 mm.
- Reducción real del 28BYJ-48: el PDF dice 1/64; muchas unidades miden cerca de 1/63.68. Tampoco se sabe el juego de la reductora ni la holgura radial del eje.
- Medidas, tensión, velocidad y par del motor DC de 12 V. El CAD tiene una envolvente de motor TT de 65 x 18.5 x 22.5 mm.
- Medidas reales del SG90 y de sus tornillos.
- Vaso comercial: altura de 60 mm supuesta.
- Contraste infrarrojo de cualquier marca sobre la rueda.
- Si el `.SLDASM` cambió después del 23/10 a las 06:13.
- Firmware de la versión de rueda: no existe en la carpeta conectada.

### 3.4 Requiere prueba física

- Llenado de alvéolos bajo el agujero D7 (puenteo o arco de pepitas).
- Pellizco en el borde de la ventana.
- Rodadura en el cono de 22 grados impreso.
- Cierre de la compuerta sobre la columna.
- Vaciado del vaso.
- Pellizco aspa-pared y barra-vaso.
- Par real del 28BYJ-48 con la rueda.
- Repetibilidad del origen.
- Tiempo de mezcla.
- Masa por lote.

---

## 4. Tabla de motores y servos

| Componente | Cant. en CAD | Ubicación | Función | Compatibilidad con el CAD | Evidencia |
|---|---|---|---|---|---|
| NEMA 17 (M-01, envolvente 42.3 x 42.3 x 40, eje D5 con un plano a 2.0) | 3 | Detrás de cada carcasa (placa y = -16 a -12), eje sobre el eje de la rueda | Gira la rueda directamente (sin reductora) | Es el motor que está modelado; no es el que quieres usar | `comprado_nema()`, `pieza_carcasa()` (patrón de 31 mm, alojamiento D22.5) |
| 28BYJ-48 (5 V, PDF Kiatronics) | 0 (no modelado) | Propuesto en el centro de cada rueda | Girar la rueda | El cuerpo cabe (V6). No sirven ni el agujero de la rueda (B4), ni los agujeros de la placa (patrón NEMA de 31 mm; el 28BYJ necesita 2 agujeros D4.2 a 35 mm entre centros, desplazados 8 mm del eje de salida), ni el apoyo de la rueda | `audit_28byj.txt`, PDF |
| SG90 (M-02, envolvente) | 3 | Colgado de la ménsula de cada tolva, eje hacia abajo | Mueve la compuerta de entrada (yugo con pasador D3 en un brazo J de radio 10, carrera 9 mm, ±26.74 grados) | Cabe: recorte de 12.4 x 22.8 para el cuerpo y agujeros D1.8 a 27.7 mm. Sin datasheet: medir el servo real | `pieza_tolva()`, `audit_mov4.txt` |
| SG90 (M-02) | 1 | Bajo la cubierta inferior | Mueve la barra de salida (carrera 7 mm, ±20.49 grados) | Barrido sin interferencias en 3 posiciones | `audit_mov3` (barra), `mov2_cq.txt` |
| Motor TT amarillo (M-03, envolvente 65 x 18.5 x 22.5, eje D5.4 con planos a 3.7) | 1 | Acostado sobre la base, eje vertical | Gira el mezclador | Es una envolvente, no un motor elegido. Sin datos del motor de 12 V no se puede declarar compatible. Holguras con sus vecinos: 1.35 a 2.3 mm (sección 8) | `comprado_tt()`, `audit_tt.txt` |
| TCRT5000 | 0 | No hay | Origen de la rueda | No modelado (sección 7) | No hay ninguna pieza |
| Sensor G-01 (tubo D5 con agujeros D3.2 para LED IR y fototransistor enfrentados) | 3 | Bajo la boquilla de cada carcasa | Detectar el paso de pepitas (barrera, no reflexión) | Causa el atasco B2. El LED y el fototransistor no están modelados | `pieza_sensor()`, `audit_sensor.txt` |

Tu descripción menciona 3 servos de tope y 1 de salida, y en el CAD hay exactamente 3 + 1. La diferencia está en la función, no en la cantidad. En el CAD, la compuerta de color corta la alimentación desde el tubo hacia la rueda. La salida de la rueda hacia el embudo está siempre abierta: lo que fija la dosis es el giro de la rueda, no el servo. No existe ningún tope que libere las pepitas hacia el embudo.

---

## 5. Ruedas dosificadoras y motor

### 5.1 Geometría real de la rueda (R-01)

| Elemento | Medida en CAD | Fuente |
|---|---|---|
| Número de alvéolos | 40, a 9 grados | `N_ALV`, `PASO_ALV` |
| Alvéolo | Canal radial de 4.5 mm de ancho, fondo semicircular centrado en r = 36.0, fondo a r = 33.75, abierto en el canto (r = 38.25) | `pocket_pts()`, `A_ALV`, `R_C`, `R_W` |
| Profundidad radial | 4.5 mm (pepita de 4.05: queda 0.225 mm bajo el canto) | `R_W = R_C + D_PEP/2 + 0.225` |
| Extensión axial | Atraviesa todo el disco (espesor 6, y = -3 a +3): el alvéolo no tiene fondo trasero | corte `cut("y", ..., -E_W, E_W)` |
| Pared mínima entre alvéolos | 1.149 mm en r = 36, 1.306 en r = 37 y 1.502 en el canto | `audit_geo.txt` |
| Holgura canto-aro | 0.5 mm radial (aro interior r = 38.75) | `R_ARO_I = R_W + 0.5` |
| Holgura disco-tapa | 0.5 mm axial (cara de la rueda en y = 3, tapa desde y = 3.5) | `Y_TAPA0` |
| Engrane trasero | Módulo 0.8, Z = 80 (punta r = 32.8), y = -7.5 a -3; mueve el aspa (Z = 27) | `pieza_rueda()` |
| Cubo y eje | Cubo D16 (y = -11.5 a -7.5). Agujero en D: D5.1 con un plano a 2.05 del eje, para el eje D del NEMA. Agujero radial D2.5 para un prisionero en y = -9.5 | `pieza_rueda()` |

La alineación con la tolva y la carcasa es correcta a nivel de cotas:

- La ventana de llenado mide 9 x 7 mm (x ±4.5, y ±3.5) y está centrada sobre el eje del alvéolo superior.
- El agujero D7 de la tolva está centrado sobre la ventana.
- La salida D6.8 queda diametralmente opuesta.

Como N es par, cuando un alvéolo está centrado bajo la ventana, otro lo está sobre la salida.

### 5.2 Entrada, retención y salida de una pepita

| Paso | Cotas | Diagnóstico |
|---|---|---|
| Entra al alvéolo | Ancho 4.5 frente a la pepita de 4.01 o 4.05: holgura diametral de 0.49 o 0.45 mm. Ventana de 9 mm, agujero D7 | Geométricamente posible. Que el alvéolo se llene en cada paso requiere prueba (D7/d = 1.73: riesgo de arco) |
| Retención | Pepita asentada a r = 38.025; aro en 38.75 | Una sola pepita por alvéolo (V2). Radialmente queda retenida; axialmente NO (B3) |
| Doble alimentación | Bajo el aro no cabe una segunda pepita. En la ventana, una segunda pepita apoyada sobre la primera sobresale unos 3.6 mm sobre el canto | No hay doble descarga, pero esa pepita es la que se pellizca en el borde de salida de la ventana (x = +4.5) |
| Salida | Alvéolo de 4.5 sobre agujero D6.8. Descarga con el centro a 2.40 grados o menos (pepita de 4.05) | Una pepita por alvéolo. Si la rueda se detiene a medio paso, el margen antes de una descarga extra es de 2.10 grados |
| Fuga axial | Detrás de la rueda, de r = 32.8 (punta del engrane) a r = 38.75 (aro) y de y = -12 a -3, no hay nada | **B3**. La sonda con la pepita de 4.01 está libre en y = 0, -1.5, -3, -4.5, -6, -8 y -10 |

### 5.3 Motor que mueve la rueda hoy

Hoy la rueda la mueve un NEMA 17 en acople directo: el eje en D entra en el cubo y se fija con prisionero. No hay correa, reductora ni rodamiento propio. La rueda queda en voladizo sobre el eje del motor; el eje del NEMA (largo 24) llega hasta y = +8 y atraviesa el agujero D10 de la tapa sin apoyarse en ella.

### 5.4 Evaluación del 28BYJ-48 con las cotas del PDF (Kiatronics)

Cotas del plano del PDF:

- cuerpo D28, 19 mm de fondo;
- resalte D9 de 1.5 mm;
- eje D5 (0/-0.1), con dos planos a 3 mm entre caras (0/-0.1), tramo con planos de 6 ±0.2, salida total de 10 ±0.5 desde la cara de montaje;
- eje desplazado 8 mm del centro del cuerpo;
- 2 orejas con agujero D4.2 ±0.15 a 35 ±0.2 entre centros, radio de oreja 3.5;
- cubierta de cables de 14.6 de ancho, hasta 17 mm del centro del cuerpo;
- cable de 250 ±10 mm con conector JST XHP-5.

El PDF no acota el espesor de las orejas: supuse 1 mm.

| Aspecto | Resultado | Estado |
|---|---|---|
| Espacio para el cuerpo | Montado contra la cara trasera de la placa (y = -16) ocupa y = -35 a -16 (el NEMA ocupaba hasta -56). Sin interferencias en las 4 orientaciones del cuerpo (abajo, arriba, afuera, al centro) | Verificado con envolvente (V6) |
| Agujeros de la placa | No existen: hay que añadir 2 agujeros para las orejas (D4.2 del motor, para tornillo M3 o M4) en una línea que pasa a 8 mm del eje de la rueda | Cambio obligatorio en R-02 |
| Acople eje-rueda | El agujero en D simple (plano a 2.05) frente a los dos planos de 1.5 mm del eje deja que el eje gire 18.2 grados en cada sentido antes de apretar contra el plano (calculado con las secciones). Con el agujero propuesto (dos planos a 1.55 por lado y D5.1) quedan 1.45 grados por sentido: el prisionero debe eliminar ese juego, o hay que usar ajuste a presión | **B4: incompatible** |
| Enganche | La punta del eje llega a y = -6: entran 5.5 mm en el cubo, todos dentro del tramo con planos (y = -12 a -6). El prisionero en y = -9.5 cae sobre un plano | Suficiente en longitud. Con el agujero corregido, verificable |
| Apoyo de la rueda | Con el 28BYJ-48 la rueda queda en voladizo sobre 5.5 mm de eje, apoyado en el buje del motor. El canto y la cara solo tienen 0.5 mm de holgura | Riesgo: requiere prueba de cabeceo. Recomiendo un apoyo delantero (pivote en la tapa) |
| Cables y montaje | Cable de 250 mm por la cubierta azul; no hay canal ni salida modelados | Pendiente: añadir paso de cables en el CAD |

### 5.5 Giro y pasos por pepita

| Supuesto | Pasos por vuelta de rueda | Pasos por pepita (9 grados) |
|---|---|---|
| PDF: reducción 1/64, medio paso (8 fases), 5.625 grados/64 | 4096 | 102.400 |
| PDF: 1/64, paso completo | 2048 | 51.200 |
| Reducción 63.684:1 (valor que reportan muchas unidades; NO está en el PDF), medio paso | 4075.77 | 101.894 |
| 63.684:1, paso completo | 2037.89 | 50.947 |

En ningún caso los pasos por pepita son enteros. Hay que mandar posiciones absolutas: `objetivo_k = round(k * PASOS_VUELTA / 40)` y avanzar `objetivo_k - objetivo_(k-1)` pasos. Así el error de redondeo no se acumula (queda en ±0.5 pasos).

Si el firmware usa 4096 y la reducción real es 63.684, el error es de 1.79 grados por vuelta de rueda, el 19.9 % de un alvéolo. El margen de parada calculado es de 2.10 grados, así que basta algo más de una vuelta sin volver al origen para que aparezca una pepita de más o de menos. Un color puro de 50 pepitas son 1.25 vueltas.

Hay que medir los pasos por vuelta de tu motor (prueba en 11.1) y volver al origen antes de cada color.

Sobre el juego de la reductora: el PDF no lo da. Girar siempre en el mismo sentido y llegar al origen siempre en ese sentido evita que el juego entre en el conteo, pero no elimina el error de posición en reposo. No se puede afirmar que el motor da ángulos exactos sin medir el motor montado.

### 5.6 Par y velocidad

Datos del PDF:

- par de arrastre mayor que 34.3 mN·m a 120 Hz;
- par de arranque ("pull in torque") de 300 gf·cm, es decir 29.4 mN·m;
- par de rozamiento de 600 a 1200 gf·cm (la reductora no se deja mover a mano);
- frecuencia nominal de 100 Hz; frecuencia de arranque en vacío mayor que 600 Hz.

Estimación de carga, solo para la gravedad: hasta unas 20 pepitas cargadas en el lado que baja, a r = 36 mm. El par de desequilibrio es aproximadamente m·g·r·12.7. Con una pepita hipotética de 0.1 g resultan unos 0.45 mN·m, cerca del 1.5 % de 29.4 mN·m.

Lo que no se puede calcular con los archivos:

- el rozamiento de la rueda contra la tapa y el aro;
- el engrane m0.8 impreso con el aspa;
- sobre todo, el par de una pepita pellizcada.

Con 29.4 mN·m, la fuerza máxima en el canto (r = 38.25) es de unos 0.77 N. Si una pepita se pellizca, el motor perderá pasos sin que nadie lo detecte. Por eso la referencia de origen (sección 7) no es opcional.

Velocidad con medio paso y 4075.8 pasos por vuelta:

| Frecuencia | Tiempo por pepita | Velocidad de la rueda |
|---|---|---|
| 100 Hz | 1.02 s | 1.5 rpm |
| 120 Hz | 0.85 s | 1.8 rpm |
| 300 Hz | 0.34 s | 4.4 rpm |
| 600 Hz | 0.17 s | 8.8 rpm |

El PDF no da el par por encima de 120 Hz: hay que medirlo. Mediciones necesarias: pasos perdidos tras 10 vueltas con carga, y par de arranque de la rueda montada (con dinamómetro de resorte o con pesas en un hilo enrollado en el cubo).

---

## 6. Recorrido de la pepita, atascos e interferencias

Recorrido completo, de arriba hacia abajo (cotas de `mini_def.py`; pepita de diseño 4.05, también comprobado con 4.01):

| # | Tramo | Cota de paso | Frente a la pepita | Riesgo | Corrección en CAD |
|---|---|---|---|---|---|
| 1 | Tubo R-07 | ID12, 24 mm de largo | 3 veces el diámetro | Bajo | Ninguna (ver capacidad en 9.4) |
| 2 | Cono de la tolva D12 a D7 | Pared a unos 67 grados de la horizontal, 6 mm de alto | Estrechamiento | Medio: arco de pepitas en el D7 (D/d = 1.73) | Si la probeta se atasca: abrir el D7 a una ranura de 9 x 7 igual a la ventana, o vibrar |
| 3 | Agujero D7 y ventana del aro | D7, luego ventana de 9 x 7 en un aro de 4 mm | Una pepita a la vez a lo ancho | **Pellizco** en el borde de salida de la ventana (x = +4.5): la pepita que entra a medias en un alvéolo queda entre la pared del alvéolo y el borde del aro | Biselar o redondear ese borde, o hacer un alivio inclinado en el sentido de giro. Validar con probeta |
| 4 | Compuerta R-06 | Placa de 1.5 en z = 39.0 a 40.5, a 0.75 mm sobre el canto; ranura de 1.8 | Corta la columna de pepitas | **Alto (B5)**: cierra sobre las pepitas que estén en la ventana a esa altura. La pepita asentada queda 0.975 mm por debajo y no la toca | Ver B5 |
| 5 | Alvéolo | Ver 5.2 | — | **Crítico (B3)**: fuga axial | Ver B3 |
| 6 | Aspa R-04 | Punta a 0.3 mm del canto, en 70 grados, fuera de la ventana (que termina en unos 83 grados) | No toca la pepita asentada (queda a 0.525 mm) | No tiene función demostrada (no alcanza la ventana ni la columna); añade carga y un punto de pellizco con una pepita mal asentada | Si no tiene función, eliminar el aspa, el engrane y los lóbulos (simplifica R-01, R-02, R-03 y R-05) |
| 7 | Salida D6.8 de la carcasa | D6.8 en el aro | Holgura de 2.75 | Bajo | — |
| 8 | Vástago del sensor | Reducción de D6.8 a D5 con un escalón plano de 0.9 mm | El centro de la pepita siempre cae dentro de D5, así que entra | Bajo | — |
| 9 | Sensor G-01 | D5, 14 mm de largo, haz de D3.2 | Holgura de 0.95 | Bajo dentro del tubo | — |
| 10 | Sensor a cono del embudo | 3.02 mm bajo el eje del sensor; 4.03 en el borde interior del agujero | Menor que la pepita | **Crítico (B2)** | Acortar el sensor 3 mm o más (calculado: con 1 mm ya sale, sin margen; con 3 mm queda un hueco de 6.02). O inclinar su cara inferior paralela al cono. Revisar después la holgura sensor-cono |
| 11 | Cono del embudo E-01 | 22 grados sobre la horizontal, unos 60 mm de recorrido | — | Medio: rodadura sin probar sobre escalones de capa. El diseño anterior pedía 35 grados | Probar con una probeta de rampa a 22, 30 y 35 grados |
| 12 | Pico del embudo a vaso | Pico ID12; fondo a 1.50 mm del tope del mezclador | — | **Crítico (B1)** | Bajar el tope del mezclador (cubo y aspas): calculado, con el tope a 14 mm sobre el fondo exterior del vaso (hueco de 8 mm) la pepita llega al fondo. O subir el embudo; revisar la altura total |
| 13 | Vaso C-01 | ID38, fondo plano, salida D6 en r = 15.5 | — | **Alto (B6)**: vaciado incompleto | Fondo inclinado hacia la salida, aspas que barran sobre el agujero y hacer girar el mezclador durante la descarga |
| 14 | Aspa del mezclador contra la pared | Punta a 1.5 mm de la pared; aspas a 1.5 mm del fondo | Menor que la pepita | Medio: posible acuñamiento entre punta y pared | Holgura de 0.5 mm o menos, o de 5 mm o más (valores iniciales, a probar) |
| 15 | Barra I-01 | Agujero D6, carrera 7, 0.5 mm bajo el vaso; la pepita en el agujero del vaso sobresale 0.55 mm del fondo | — | Medio: guillotina al cerrar si una pepita va a medio caer | Cerrar despacio y con retardo después de abrir; chaflán en el borde del agujero de la barra |
| 16 | Cubierta inferior a ducto H-02 | D9.8 y luego ID6 | El centro siempre cae dentro de D6 | Bajo | — |
| 17 | Ducto al vaso comercial | Sale a 18 mm bajo el borde de un vaso supuesto de 60 mm | — | Pendiente de medir el vaso | Medir el vaso y ajustar `H_CUP` |

### Interferencias entre piezas

- **Posición inicial del ensamble**: sin interferencias en el gemelo (`ens_cq.py`). La última corrida de SolidWorks colocó las 53 piezas en esas mismas poses.
- **Barridos**: ver V4 y V5.
- **Falsas interferencias de los barridos**:
  - "rueda contra NEMA, 12.35 mm3" y "mezclador contra TT, hasta 15.06 mm3" ocurren porque el barrido gira la pieza sin girar el eje del motor; en la realidad giran juntos.
  - El cruce J-compuerta solo aparece si el servo gira al revés. Es un requisito para el firmware: definir y comprobar el sentido de apertura antes de conectar el brazo.
- **Holguras pequeñas medidas**:

| Par de piezas | Holgura |
|---|---|
| Sensor - embudo | 0.74 mm |
| Barra - vaso | 0.50 mm |
| Mezclador - vaso | 1.00 mm (cubo con agujero) |
| TT - ducto | 1.35 mm |
| TT - cubierta inferior | 2.05 mm |
| Eje del TT - vaso | 2.30 mm |

---

## 7. Sensor de origen (TCRT5000) y referencia

| Pregunta | Respuesta |
|---|---|
| ¿Está el TCRT5000 en el CAD? | **No.** El único sensor modelado es G-01, una barrera (LED y fototransistor enfrentados) bajo la salida, que no ve la rueda |
| ¿Hay línea de visión hacia la rueda? | No hay ninguna ventana ni soporte para ver la rueda: el aro (4 mm) y la tapa (4 mm, PETG o acrílico) la encierran |
| Rango (Vishay) | Distancia de máxima señal 2.5 mm; rango de 0.2 a 15 mm (corriente relativa mayor que 20 %); emisor de 950 nm con filtro de luz diurna; cuerpo de 10.2 x 5.8 x 7 mm. La placa de módulo con potenciómetro es más grande: mídela |
| ¿Dónde podría ir? | Frente a la cara de la rueda, en una ventana pasante de la tapa (unos 10.6 x 6.2) a un radio dentro del disco macizo (menor que 33 mm). La cara de la rueda queda a 0.5 mm del interior de la tapa y a 4.5 del exterior; con el sensor embutido en la tapa se logran unos 2.5 mm. No se debe medir a través del PETG o acrílico: el reflejo de su superficie cambia la línea base |
| ¿Hace falta marca? | Sí. Recomiendo un agujero pasante D4 en la rueda (sin reflector detrás) frente a la cara de PLA; o cinta de aluminio sobre PLA negro mate. El contraste en el infrarrojo NO se puede asegurar por el color visible: hay que medirlo |
| ¿Uno para todas? | No. Las tres ruedas giran independientes: hace falta un sensor por rueda (3) |
| ¿Cuenta pepitas? | El TCRT5000 mirando la cara de la rueda no ve las pepitas. Contarlas solo sería posible con el G-01 (barrera) a la salida, una vez corregido B2, y no está demostrado |
| Alternativas | **Imán y sensor Hall** (imán de 3 x 1.5 en la cara de la rueda, Hall en un bolsillo de la tapa): no depende del color ni del polvo y cabe en la tapa de 4 mm; es la que recomiendo. **Final de carrera**: necesita una leva y espacio dentro del aro (0.5 mm de holgura), añade fuerza al 28BYJ y se desgasta; no lo recomiendo aquí. Ninguna de las dos está instalada |
| Conclusión | **Requiere cambios en el CAD** (R-03 tapa y R-01 rueda) **y una prueba física**: 20 búsquedas de origen y medición de la dispersión del ángulo |

---

## 8. Motor DC del mezclador

| Pregunta | Respuesta |
|---|---|
| Motor en el CAD | Envolvente de un motor TT amarillo acostado: 65 x 18.5 x 22.5 mm, eje D5.4 con planos a 3.7, 8.5 mm de largo, eje a 11 mm de un extremo (`comprado_tt()`) |
| Motor de 12 V | No hay datos. Los motores TT amarillos más comunes son de baja tensión. Si el tuyo es de 12 V puede ser otro modelo con otras cotas: no hay que suponerlo equivalente |
| Espacio | El TT del CAD tiene 1.35 mm al ducto, 2.05 a la cubierta inferior y 2.3 al vaso. Un motor más grande en cualquier eje no cabe sin rediseñar la base, el ducto o la cubierta inferior |
| Montaje | Solo 4 topes laterales de 2 mm sobre la base. **No hay tornillos ni nada que lo sujete hacia arriba.** Es un cambio obligatorio: abrazadera o 2 tornillos con los agujeros del motor real |
| Acople | Agujero en D de 5.6 / 3.9 (0.2 de holgura sobre el eje del CAD). No tiene prisionero: hoy el mezclador no se sale porque el pico del embudo está a 1.5 mm. Al corregir B1 hay que fijarlo (prisionero o ajuste a presión, a probar) |
| Eje doble | Muchos TT tienen eje por los dos lados. Si el tuyo lo tiene, el eje inferior choca con la base: hace falta un agujero |
| Mantenimiento | Para sacar el motor hay que retirar los 3 módulos (los sensores quedan a 0.74 mm sobre el cono), el embudo, el mezclador y el vaso |
| Cables | Sin canal modelado |
| Par y velocidad | No calculables sin datasheet |
| Datos que debes medir o conseguir | Tensión nominal; velocidad sin carga; corriente y par de rotor bloqueado; largo, ancho y alto; diámetro, planos y largo del eje (y si es doble); posición y diámetro de los agujeros; posición de los terminales |
| ¿5 s verificados? | **No.** La animación da 3 vueltas, no tiempo. Hace falta medir las rpm con la carga real |

---

## 9. Secuencia, mezcla y resultado

### 9.1 Implementación actual

La única implementación es `mezclar()` en `ensamble_mezcladora.py`, una animación de SolidWorks. No hay firmware para la rueda. Para cada color en orden R (módulo 0), G (1) y B (2), con cantidad mayor que cero:

1. abre la compuerta en 13 poses;
2. gira la rueda n x 9 grados;
3. cierra la compuerta.

Después hace 3 vueltas del mezclador y abre y cierra la barra. El orden es estrictamente secuencial, pero:

- No hay cebado. Entre la ventana (90 grados) y la salida (270 grados) hay 20 posiciones. Con la rueda vacía, las primeras 20 posiciones no sueltan nada; con la rueda cebada, cada paso suelta una pepita que se cargó antes. El firmware debe cebar cada rueda una vez (y después de vaciarla) y mantenerla cebada.
- No hay espera de tránsito. La última pepita tarda en recorrer el sensor, unos 60 mm de cono y el pico antes de llegar al vaso. Hay que esperar un tiempo medido, o contarla con G-01, antes de mezclar.
- No hay retroalimentación. Si un alvéolo sale vacío (tubo agotado o arco), la dosis queda corta sin aviso.
- No hay LED de fin, que pide la guía.
- El firmware anterior (`T_MEZCLA_MS = 5000`, válvulas por tiempo) es del diseño de lanzadera. Según `traspaso-mezcladora.md` hay que adaptarlo a pasos y sensores de origen.

### 9.2 Mezcla de 5 s frente a 3 vueltas

No son equivalentes sin las rpm del motor con carga. Hay que definir la mezcla por tiempo (5 s, como la guía y el firmware anterior) y medir cuántas vueltas resultan. Así se comprueba que no salen pepitas despedidas: el pico entra 1 mm en el vaso, que tiene 20 mm de alto.

### 9.3 Reparto por color (`receta`, mayor resto, 50 pepitas)

| Color | R, G, B | Suma |
|---|---|---|
| Rojo / Verde / Azul | 50 / 50 / 50 | 50 |
| Amarillo, Cian, Magenta | 25-25 | 50 |
| Naranja (75 R, 25 G) | 38, 12, 0 | 50 |
| Morado (25 R, 75 B) | 13, 0, 37 | 50 |
| Verde claro (25 R, 75 G) | 13, 37, 0 | 50 |
| Gris (33/33/33) | 17, 17, 16 | 50 |

La suma siempre da 50. Pero en los empates (por ejemplo 37.5 y 12.5) gana el color de menor índice (R, luego G). Por eso el Morado sale 13/37 y no 12/38. Es un sesgo hacia el rojo.

Recomiendo una tabla fija de 10 recetas en el firmware, con el redondeo decidido a mano, como en la tabla de pulsos del traspaso.

### 9.4 ¿Mide 5 g?

**No.** No hay balanza, celda de carga ni sensor de nivel: el sistema solo cuenta pasos de la rueda, y G-01 podría contar pepitas, sin demostrar. Además la guía pide 5 ml, no 5 g.

Para cumplir hay que medir:

1. La masa media de las pepitas: pesar 100 de cada color en una balanza de 0.01 g, 3 veces. Con eso, `N = round(5 g / m_media)` y el error de masa es aproximadamente la dispersión de las masas dividida por la raíz de N.
2. Si el objetivo es en volumen (5 ml): medir en una probeta cuántas pepitas ocupan 5 ml a granel.

Capacidad de cada depósito (tubo, cono y D7, unos 3510 mm3): entre 45 y 62 pepitas, con una fracción de empaquetamiento supuesta de 0.45 a 0.60 (mídela llenando el tubo), más unas 20 en la rueda. Si N resulta mayor de unas 60, un color puro no se completa con un solo llenado. Hay que alargar el tubo o usar una tolva más grande, revisando el límite de 300 mm.

---

## 10. Bloqueos antes de imprimir (orden por gravedad) y cambios recomendados

| Prioridad | Bloqueo | Piezas | Cambio recomendado en CAD | Cómo comprobarlo |
|---|---|---|---|---|
| 1 | **B1.** El pico del embudo queda 1.5 mm sobre el mezclador | D-01, E-01 | Bajar el tope del cubo y de las aspas a 14 mm o menos sobre el fondo exterior del vaso (hueco de 8 mm o más), o subir el embudo. Fijar el mezclador al eje | Sección en SolidWorks; prueba con 50 pepitas por el pico |
| 2 | **B2.** Pepita atrapada a la salida del sensor | G-01 (y E-01) | Acortar el sensor 3 mm o más (valor inicial) o hacer su cara inferior paralela al cono de 22 grados | Sección por el eje del módulo; probeta de rampa |
| 3 | **B3.** Fuga axial detrás de la rueda | R-01, R-02 (R-04 si queda) | Ceja trasera en la rueda hasta r = 38.25 (alvéolos ciegos por detrás) o labio en la carcasa con 0.5 mm de holgura. Exige retrasar el engrane 1.5 mm o más, o quitar el aspa y el engrane | Detección de interferencias y sección; probeta de alvéolos |
| 4 | **B4.** Acople al 28BYJ-48 | R-01, R-02, R-03 | Agujero con dos planos: D5 con planos a 3.0. Holgura inicial de +0.1 a +0.2, a probar con probeta; con +0.1 quedan unos 1.45 grados de juego, que debe eliminar el prisionero. 2 agujeros de oreja en la placa a 35 mm, desplazados 8 mm. Paso de cables. Apoyo delantero en la tapa. Modelar la envolvente del 28BYJ-48 y volver a revisar interferencias | Probeta de cubo sobre el eje real; juego menor de 0.5 grados con el prisionero apretado |
| 5 | **B5.** La compuerta corta la columna y su función no coincide con tu descripción | R-06, R-05, SG90 | Decidir: (a) quitar la compuerta, porque la rueda ya cierra el paso cuando está quieta; o (b) mantenerla solo como corte de alimentación, cerrando con la rueda en posición fija y probando el cierre sobre columna llena. No existe en el CAD un tope que libere hacia el embudo; si lo quieres, es un mecanismo nuevo bajo la salida | Probar 50 cierres con la columna llena: sin atascos, sin pepitas dañadas, sin servo bloqueado |
| 6 | **B6.** Vaciado del vaso | C-01, D-01, I-01 | Fondo inclinado hacia la salida y mezclador girando durante la descarga | Contar las pepitas que quedan en el vaso tras 10 descargas |
| 7 | **B7.** No hay origen; motor en lazo abierto | R-01, R-03, firmware | Sensor por rueda (Hall recomendado o TCRT5000 con ventana). Posiciones absolutas y origen antes de cada color | 20 búsquedas de origen |
| 8 | **B8.** Cantidad sin definir (5 g o 5 ml) y capacidad del depósito | Firmware, R-07 | Medir la masa por pepita y fijar N. Alargar el depósito si N es mayor de unas 60 | Pesar 10 lotes |
| 9 | Montaje del motor del mezclador | B-01 | Sujeción con tornillos o abrazadera según el motor real; agujero si tiene eje doble | Comprobar en el CAD con el modelo real del motor |
| 10 | Pellizco en la ventana, arco en el D7, aspa sin función | R-02, R-05, R-04 | Biselar el borde de salida de la ventana; evaluar quitar el aspa | Probeta de alvéolos |
| 11 | Holguras mezclador-pared y barra-vaso | D-01, I-01 | Ver tramos 14 y 15 de la sección 6 | Etapa 5 |
| 12 | Rodadura en el cono de 22 grados | E-01 | Probeta de rampa; subir el ángulo si falla (afecta la altura) | Etapa 4 |
| 13 | Tolerancias de impresión | Todas | Pared de 1.15 mm entre alvéolos, ranura de la compuerta 0.15 por lado, recorte del SG90 0.2 por lado: confirmar con probetas | Etapa 0 |
| 14 | Vaso comercial supuesto | V-01, H-02 | Medir el vaso real | Calibrador |

---

## 11. Plan de validación por etapas

Imprime solo probetas hasta aprobar cada etapa. Los criterios son propuestas iniciales; ajústalos con tu docente.

### 11.0 Medidas previas (sin imprimir)

- Diámetro de 20 pepitas por color con calibrador: mínimo, máximo y media.
- Masa de 100 pepitas por color, 3 veces.
- Cotas reales del 28BYJ-48 (eje, planos, orejas) y del motor DC.
- Pasos por vuelta del 28BYJ-48: marca en el eje, mandar 4096 medios pasos 10 veces y medir el desfase final.

### 11.1 Etapa 1: alvéolo y rueda

Imprimir:

- un sector de rueda con 6 alvéolos (con la ceja trasera de B3);
- un sector de aro con la ventana, el agujero D7 y la salida D6.8;
- una pieza de prueba de agujero en D o con dos planos sobre el eje real.

Aprobación:

- 5 series de 40 pasos a mano sin atascos ni pellizcos;
- ninguna pepita fuera de su alvéolo;
- ningún alvéolo con dos pepitas;
- todos los alvéolos llenos con la columna llena;
- juego del acople menor de 0.5 grados con el prisionero apretado.

### 11.2 Etapa 2: rueda completa con motor

Carcasa, rueda, tapa y 28BYJ-48 con su controlador. Aprobación:

- 20 búsquedas de origen con dispersión menor de ±1 grado;
- 10 dosis de 10, 25 y 50 pepitas con conteo exacto;
- sin pasos perdidos tras 10 vueltas, comprobado con la marca.

### 11.3 Etapa 3: compuerta, si se mantiene

50 cierres con la columna llena. Aprobación: sin atascos, sin servo bloqueado (medir la corriente) y sin pepitas dañadas.

### 11.4 Etapa 4: salida, sensor y embudo

Sensor corregido y un sector del cono del embudo. Aprobación:

- 100 pepitas sin ninguna retenida;
- el conteo de G-01 igual al conteo manual;
- la rampa hace rodar desde el reposo en 20 de 20 intentos.

### 11.5 Etapa 5: vaso, mezclador, barra y ducto

50 pepitas, 5 s de mezcla y descarga. Aprobación en 10 corridas:

- 0 pepitas residuales;
- sin pellizcos;
- todas llegan al vaso final.

### 11.6 Etapa 6: ruta completa

Los 10 colores, 3 veces cada uno. Aprobación:

- el conteo por color igual a la tabla;
- la masa (o el volumen) del lote dentro de la tolerancia acordada (el traspaso propone ±10 %);
- sin intervención manual.

---

## 12. Cómo medirlo tú en SolidWorks

1. **B1.** Evaluar > Medir: selecciona la arista inferior del pico de E-01 y la cara superior de D-01. Debe dar 1.50 mm de distancia normal. Una vista de sección por el plano vertical del eje de la máquina lo muestra.
2. **B2.** Vista de sección por el eje de un módulo (plano radial que pase por el eje del sensor). Mide de la cara inferior de G-01 al cono de E-01 justo bajo el eje del sensor: debe dar unos 3.0 mm. Evaluar > Verificación de holguras entre G-01 y E-01, con holgura mínima de 4.05 mm, marca la zona.
3. **B3.** Vista de sección por el eje de la rueda: se ve la cavidad entre el engrane (punta r = 32.8) y el aro (r = 38.75), de y = -12 a -3. Para comprobarlo: inserta una esfera de 4.05 mm en un alvéolo y desplázala por el eje con Mover componente y Detección de colisiones activada. No debe chocar con nada.
4. **Compuerta y servo.** Mover componente con Detección de colisiones (detener al chocar), girando el brazo J en ambos sentidos.
5. **Interferencias estáticas.** Evaluar > Detección de interferencias en todo el ensamble. Ignora el eje del motor con su agujero en D.
6. **Si moviste algo después del 23/10.** Compara las poses con `ensamble_datos.json` o vuelve a correr `ensamble_mezcladora.py`.

---

## 13. Evidencia entregada

Carpeta `auditoria` (en el zip); solo lectura, no toca tus archivos:

| Script | Qué revisa |
|---|---|
| `audit_geo.py` | Cotas de la rueda, paredes y fuga axial |
| `audit_pico.py` | B1 |
| `audit_sensor.py` | B2 |
| `audit_fix.py` | Efecto de acortar el sensor y bajar el mezclador |
| `audit_mov4.py` | Yugo de la compuerta |
| `audit_mov3.py` | Barra |
| `audit_tt.py` | Holguras |
| `audit_28byj.py` | Envolvente del 28BYJ-48 |
| `mov_cq.py`, `mov2_cq.py` | Barridos de movimiento |
| `ens_cq.py` | Ensamble estático: altura total 300.1 mm y 0 interferencias entre las 53 piezas. La distancia 0.00 entre el servo de la barra y la cubierta inferior en `audit_tt.txt` es el apoyo de las orejas, no un cruce |

Cada script tiene su salida en un `.txt` con el mismo nombre. Se ejecutan con `mini_def.py`, `build_cq.py` y `ens_cq.py` (incluidos) y CadQuery.

## Fuentes

- `28BYJ-48.PDF`, Kiatronics (en tu carpeta `rueda_dosi`).
- [Vishay TCRT5000, datasheet (copia de EPFL Robopoly)](https://www.epfl.ch/campus/associations/robopoly/wp-content/uploads/2018/09/TCRT5000.pdf).
- Guía "6. SISTEMA DE MEZCLA DE PINTURAS 2026-II" (UMNG) y `traspaso-mezcladora.md` (proyecto).

```
[ESTADO DEL PROYECTO]
Siguiente paso: etapa 0 (medir pepitas y motor) y corregir B1 a B4 en el CAD antes de imprimir piezas definitivas.
```
