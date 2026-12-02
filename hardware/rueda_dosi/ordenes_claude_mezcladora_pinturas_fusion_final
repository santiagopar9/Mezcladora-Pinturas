# Orden de diseño para Claude — mezcladora mini de pinturas en Fusion 360

## Objetivo

Diseña una nueva versión maestra y paramétrica de la mezcladora mini en Autodesk Fusion 360. Usa la skill `mecanica` de Fusion y los datos adjuntos del proyecto anterior como referencias. El ensamble SolidWorks y la auditoría sirven para aprovechar cotas comprobadas, pero no copies mecanismos que la auditoría encontró incompatibles.

El propósito es dosificar pepitas rojas, verdes y azules en la proporción correspondiente a uno de diez colores. Cada rueda descarga su dosis a una cámara de retención independiente; los tres servos de color liberan las dosis al mezclador en secuencia. Después de mezclar durante 5 segundos, un cuarto servo descarga el lote a un vaso desmontable para pesarlo en la balanza de la profesora.

No detengas el trabajo después del plan ni pidas aprobación por cada pieza: el usuario autoriza completar el diseño y el ensamble. Si una cota real necesaria no aparece en los archivos ni en esta orden, parametrízala y márcala como pendiente; no inventes una medida de un componente comercial ni afirmes que una tolerancia o un mecanismo quedó verificado físicamente.

## Archivos de referencia

Adjunta estos archivos a la conversación de Claude para que pueda leerlos; las rutas locales de Windows no garantizan que Claude tenga acceso a ellos. Si falta alguno, identifica exactamente cuál no está disponible, continúa con la información ya incluida aquí y marca cualquier dato dependiente como pendiente.

- Modelo anterior: `C:\Users\Santiago\Downloads\rueda_dosi\solidworks_mini\`.
- Auditoría: `C:\Users\Santiago\Downloads\auditoria_mezcladora_mini\auditoria_mezcladora_mini.md` y los scripts/resultados contenidos en esa carpeta.
- Definición de geometría y parámetros auditados: `mini_def.py` de la carpeta de auditoría.
- Datasheet y foto del motor 28BYJ-48.
- Datasheet del motor mezclador RB04M022 y del motor 130, solo como comparación. El elegido para el CAD es RB04M022.
- Skills de referencia: `mecanica.skill` y `renata-mecanica-ackermann/SKILL.md`. Usa el flujo de Fusion y el registro explícito de tolerancias; las dimensiones del carro Ackermann no aplican a esta máquina.

Crea el proyecto como `mezcladora_pinturas_mini_v2` en una carpeta nueva. No sobrescribas los proyectos anteriores. El objetivo de envolvente es conservar una altura total máxima de 300,1 mm; si los depósitos de retención o el motor impiden cumplirla, informa el conflicto y presenta la alternativa antes de aumentar la altura.

## Decisiones fijadas

### Plataforma y fabricación

- CAD maestro: **Fusion 360**.
- Impresión: **la misma impresora y PLA usados para el carro**.
- Reutiliza como valores iniciales las holguras que la skill ya tiene probadas en ese proceso y registra su convención exacta (por lado o diametral) en una tabla de interfaces: press-fit 0,075 mm; deslizamiento 0,25 mm; servo/rodamiento 0,175 mm; agujero pasante M3 de 3,2 mm; rosca directa M3 de 2,85 mm.
- No uses una sola tolerancia para todas las uniones. Separa ajustes de motor, cubo, tapa, tubo, servo, tornillos y compuertas. Incluye probetas de impresión para el acople del motor, el canal de pepitas, el alojamiento del servo y el tubo.
- Si no conoces el nombre comercial de la PLA, registra «PLA, misma impresora/configuración del carro»; no sustituyas ese dato por una marca supuesta.

### Pepitas y dosificación por masa

- Las medidas de 20 pepitas en fila dan un diámetro promedio provisional de **4,25 mm** (85 mm/20). La medida de 3,8 mm ensartadas es una longitud proyectada en una disposición apretada, no el diámetro de una pepita.
- No se conoce el diámetro máximo, dispersión ni masa por pepita de cada color. Usa `D_pep_nominal = 4,25 mm` como parámetro inicial, conserva los ajustes para editarlo y no declares que el canal final quedó validado con ese promedio solamente.
- Objetivo de lote: **5,00 g netos, tolerancia ±0,10 g** (±2 %). La balanza de la profesora es externa; no se incluye celda de carga en la máquina. El vaso final debe poder retirarse sin desmontar la máquina para pesarlo.
- No hardcodees 50 pepitas. La máquina cuenta pepitas; crea parámetros para la masa media medida de cada color (`m_R`, `m_G`, `m_B`) y genera una tabla de cantidades por receta. El número total puede diferir entre recetas si las masas medias por color son diferentes.
- Incluye un procedimiento para pesar un lote representativo de cada color en la balanza de la profesora, calcular `m_R`, `m_G`, `m_B`, derivar cantidades enteras que conserven lo mejor posible la proporción por conteo y verificar que la masa calculada quede entre 4,90 y 5,10 g. Si la resolución de la balanza no permite verificar ±0,10 g, indícalo; no prometas esa precisión con conteo sin calibración.

### Recetas por conteo

Usa las diez recetas existentes en el diseño anterior, expresadas como proporciones de cantidad de pepitas R/G/B:

| Color solicitado | Proporción R/G/B |
|---|---:|
| Rojo | 100/0/0 |
| Verde | 0/100/0 |
| Azul | 0/0/100 |
| Amarillo | 50/50/0 |
| Cian | 0/50/50 |
| Magenta | 50/0/50 |
| Naranja | 75/25/0 |
| Morado | 25/0/75 |
| Verde claro | 25/75/0 |
| Gris | 1/3, 1/3, 1/3 |

Calcula las cuentas enteras por color de forma que respeten la proporción de pepitas y, usando las masas medias medidas, se aproximen a 5,00 g. Expón el redondeo y el error de masa de cada receta. No sesgues los empates siempre hacia rojo.

### Motores y movimiento

- Dosificación: **3 motores 28BYJ-48**, uno por rueda, con sus conectores, cables y espacio de montaje. Usa el datasheet Kiatronics adjunto como cota nominal; deja editable la geometría crítica para comprobar la unidad real.
- El eje del 28BYJ-48 es de doble plano y su eje de salida está descentrado respecto al cuerpo. Diseña el patrón de las dos orejas y el cubo para ese motor, no para el NEMA 17 del modelo viejo. Incluye soporte para el cable. El acople debe tener sujeción mecánica y una probeta; no dependas de un ajuste a presión sin validarlo.
- Mantén **40 alvéolos** por rueda como configuración inicial: 360°/40 = **9° por pepita**. Usa posiciones acumuladas calculadas a partir de los pasos por vuelta medidos, no 102 pasos fijos por pepita. Documenta la incertidumbre de la reductora y el juego mecánico.
- Mezclador: **RB04M022 de 6 V**, reductora 48:1, envolvente nominal 70,5 × 27 × 23 mm, 240 rpm sin carga según la ficha aportada. No lo alimentes a 12 V. Deja espacio para el controlador y el cableado.
- La ficha del RB04M022 expresa el torque con unidades ambiguas. Modela su tamaño y montaje, pero marca el torque como no verificado y exige una prueba física bajo carga antes de afirmar que sirve.
- Velocidad inicial objetivo del mezclador: **36 rpm en el eje de salida durante 5 segundos** (3 vueltas). Usa control regulable para ajustar PWM; verifica que mantenga el movimiento con las pepitas. Si a 36 rpm el motor se detiene o no mezcla, reporta la necesidad de otra relación o motor.

### Servos y retención de cada color

- Usa exactamente **cuatro SG90** en la arquitectura base: tres compuertas de color, una después de la salida de cada rueda, y un cuarto servo en la descarga final. El usuario tiene los servos; como no ha confirmado la variante dimensional exacta, mantén el modelo paramétrico y no inventes cotas comerciales. Reserva espacio para cuerpo, orejas, tornillos, brazo, arco completo de movimiento, cable y desmontaje.
- Cada servo de color debe quedar visible en el ensamble y en las vistas explotadas. Su brazo acciona una compuerta articulada en la salida de su propia rueda, antes de la canaleta que llega al mezclador. No lo pongas entre tolva y rueda: su función es retener y liberar la dosis ya contada. La compuerta no debe cerrar sobre una pepita ni dejar un borde donde pueda acuñarse.
- Entre cada rueda y su compuerta diseña una cámara de retención independiente para guardar la dosis completa de ese color mientras se dosifica. Dimensiona cada cámara para el máximo conteo que resulte al producir 5,00 g de ese color puro, más 20 % de capacidad volumétrica. Usa la masa mínima plausible por pepita cuando calcules el caso de mayor número; deja la capacidad parametrizada hasta hacer la calibración de masa.
- La rueda debe poder terminar de dosificar con el servo de color cerrado, sin empujar pepitas contra la compuerta. Cuando se confirme que la dosis solicitada está en la cámara, el servo abre y descarga esa cámara por gravedad al mezclador. Diseña una trayectoria sin cuello estrecho, escalones ni rincones donde quede una pepita retenida. Incluye una manera de detectar o comprobar que la cámara quedó vacía antes de cerrar y pasar al siguiente color.
- El servo de color **no corta la alimentación entre tolva y rueda**; esa función debe resolverla la geometría/mecanismo del dosificador y su control. No reutilices la función de la compuerta R-06 del CAD viejo: allí está antes de la rueda y no implementa la secuencia solicitada.
- El cuarto SG90 acciona únicamente la compuerta de salida del mezclador hacia el vaso final. Modela el brazo y el recorrido para que abra/cierre sin colisión ni pellizco.

### Pepitas, rueda y alimentación

- Recalcula la rueda para pepitas de 4,25 mm nominales y tolerancias de impresión ya probadas. El canal viejo de 4,5 mm deja solo 0,25 mm de holgura diametral y no debe declararse adecuado sin prueba.
- Revisa el compromiso entre ancho de canal, pared entre alvéolos, radio y diámetro exterior. En el radio actual de 36 mm, la separación circunferencial de 40 alvéolos es 2π·36/40 = **5,655 mm**. Si el canal se ensancha, vuelve a calcular la pared y el tamaño total; conserva una pared imprimible de al menos 1,2 mm cuando sea geométricamente posible y reporta cualquier conflicto con el espacio del módulo.
- Genera un cupón con canales de 4,5, 4,7, 4,9 y 5,1 mm. Incluye un sector de rueda de varios alvéolos con su carcasa y tapa para comprobar con las pepitas reales cuál canal retiene y libera una sola sin trabarse.
- Resuelve explícitamente cómo la rueda deja de tomar pepitas del depósito cuando alcanza la cantidad ordenada. Dibuja y anima tres zonas: (a) ventana de carga limitada, (b) arco cerrado de transporte que cubre y retiene cada alvéolo, y (c) ventana de descarga que cae solo a la cámara de retención con su servo cerrado. La carcasa fija debe separar la ventana de carga de la de descarga; no debe existir un camino abierto continuo desde la tolva hasta la cámara.
- El control debe llevar conteo de pepitas **que efectivamente pasan a la cámara**, no asumir que los pasos ordenados al 28BYJ-48 equivalen a pepitas dispensadas. Integra el sensor de paso G-01 en la salida sin obstruirla y comprueba que detecte los colores y el tamaño real de las pepitas; el Hall KY-003 con imán es solo referencia de origen de la rueda, no contador de pepitas. Al alcanzar N, detén/indexa la rueda de forma que no caigan pepitas N+1 ni se pellizque una pepita; considera y mide el retraso entre detección y parada.
- Define qué pasa con las pepitas que puedan quedar en alvéolos entre las ventanas al finalizar una dosis: no pueden caer de forma imprevista a la cámara ni contaminar el conteo de la siguiente orden. Usa una posición de aparcamiento que las retenga dentro de la rueda y una estrategia explícita de conteo/continuidad o vaciado controlado antes de cambiar de lote. Si la geometría del rotor por sí sola no puede aislar la tolva y evitar excedentes, diseña un corte de alimentación integrado accionado por la rueda/mecanismo; no agregues silenciosamente más servos ni declares el bloqueo resuelto sin demostrarlo en CAD y en una probeta.
- Cierra el escape axial detrás de la rueda. Evalúa alvéolos ciegos con fondo integrado de 1,2 mm como primera variante, manteniendo intacta la interfaz del motor y sin invadir engranes. Si conservas el aspa/engranes, demuestra su función; la auditoría anterior indica que el aspa no alcanza a las pepitas y añade carga y riesgo de pellizco.
- Diseña las tolvas y los tubos como piezas imprimibles integradas, ya que el usuario no tiene tubos comerciales. Usa el diámetro máximo parametrizado y una transición suave hacia la ventana. Evita un estrechamiento abrupto; crea probetas para el paso desde el depósito hasta los alvéolos.
- El sensor G-01 de paso no es el sensor de origen. Integra el de paso sin que su cuerpo obstruya el cono ni el canal. Para el origen usa **un módulo KY-003 con Hall 3144UA y un imán por rueda** (3 módulos y 3 imanes en total). El módulo KY-003 de Zamux mide nominalmente 18,5 × 15 mm; modela la placa, el sensor sobresaliente, los pines y el conector/cable según el componente real, no solo una caja rectangular aproximada.
- Diseña en la carcasa de cada rueda un **bolsillo de montaje para el KY-003**, con caras de apoyo que lo mantengan alineado, holgura de impresión según la tabla de ajustes y retención mediante tapa, clip o tornillo. Deja acceso para instalar, retirar y ajustar el sensor sin desarmar toda la máquina. Protege la placa y los pines de las pepitas, los engranes y las partes móviles; el chip Hall debe quedar orientado hacia el imán.
- Diseña en la rueda un **bolsillo para alojar y retener el imán** de forma mecánica (no depender solo del adhesivo), al ras o ligeramente por debajo de la superficie para que no roce la carcasa. Parametriza diámetro, espesor y método de retención del imán, porque aún debe comprarse/medirse. El imán debe pasar una sola vez por el sensor en cada vuelta y quedar angularmente alineado con el alvéolo de referencia.
- No inventes una distancia universal entre imán y sensor: deja el soporte con ajuste radial/axial (ranura, calces o posiciones alternativas) para calibrarla con el KY-003 y el imán reales. Incluye una probeta o soporte de ensayo que permita comprobar detección confiable en todas las vueltas, sin falsos disparos de los motores ni contacto físico. Registra la distancia probada y define el 0° en el flanco de detección elegido. No confíes en que un TCRT5000 detecte una rueda detrás de una pared opaca.

### Mezcla, embudo y vaso final

- Deja como mínimo **8 mm de paso libre** entre el pico del embudo y la parte superior del mezclador para la pepita nominal de 4,25 mm. La cota anterior del mezclador debe corregirse recortando su altura superior; no desplaces todo el eje hacia abajo si eso acerca las aspas al fondo.
- Mantén holgura entre aspas, pared y fondo suficiente para que las pepitas no queden acuñadas; expresa las holguras en la tabla y revísalas con una esfera del diámetro máximo parametrizado.
- El vaso final desmontable tendrá como nominal: **30 mm de diámetro interior, 20 mm de profundidad interior, pared 1,5 mm, fondo 2 mm**. Dimensiones exteriores nominales: Ø33 × 22 mm. Capacidad cilíndrica aproximada: **14,1 ml**. Incluye borde que pueda sujetarse y retirarse de la máquina para pesarlo.
- Diseña el último servo como compuerta de salida del vaso de mezcla hacia el vaso final. La descarga no debe pellizcar pepitas ni dejar restos en el vaso o ducto.

## Secuencia de operación que debe mostrar el ensamble

1. Hacer homing de las tres ruedas.
2. Seleccionar una de las diez recetas y calcular las cantidades por color para 5,00 g con la calibración `m_R`, `m_G`, `m_B`.
3. Mantener cerrados los tres servos de color. Dosificar rojo a su cámara; contar los pasos para mover la rueda, pero cerrar el dosificado al confirmar **N pepitas efectivamente recibidas** y aparcar la rueda sin una pepita a medio cortar. Evitar que una N+1 entre a la cámara.
4. Abrir el SG90 rojo, vaciar su cámara al mezclador, confirmar cámara vacía y volver a cerrar.
5. Repetir dosificación, conteo y liberación con verde y luego azul; las otras dos compuertas permanecen cerradas durante cada descarga.
6. Tras la llegada de la última pepita, mezclar durante 5 segundos a 36 rpm iniciales.
7. Abrir el cuarto servo, descargar al vaso desmontable, cerrarlo y dejar el vaso accesible para pesarlo en la balanza de la profesora.

Si el control de masa se realiza por conteo calibrado, la animación debe mostrar que la cantidad final depende de la tabla de masas por color y no siempre es 50 pepitas.

## Verificación y entregables

Entrega el proyecto Fusion editable, componentes nombrados, tabla única de parámetros, ensamblaje completo, estudio de movimiento, imágenes/vistas, lista de materiales y STL/STEP listos para revisar e imprimir. Incluye también un paquete de prueba del módulo dosificador de un color con motor, rueda, tapa, tolva/tubo, KY-003, imán, sensor de paso, cámara de retención y SG90 de color. En la vista explotada muestra los cuatro servos: tres compuertas después de las ruedas y el cuarto en la salida final.

Antes de declarar el modelo listo:

1. Contrasta volúmenes y cajas envolventes por dos métodos cuando aplique.
2. Comprueba interferencias estáticas y barre todo el recorrido de motores, ruedas, servos y compuertas.
3. Registra luz mínima de cada par móvil y tolerancia aplicada.
4. Revisa el recorrido geométrico de esferas de 4,25 mm y del diámetro máximo que se mida, desde cada depósito hasta el vaso final.
5. Verifica que las tres cámaras de color tengan capacidad para su dosis máxima parametrizada más 20 % y que los tres servos abran/cierre sin bloquear las ruedas, pellizcar pepitas ni permitir fugas entre colores.
6. Simula dosis N y N+1 en cada módulo: comprueba el conteo en la salida, la parada de la rueda, la ausencia de excedentes en la cámara y el tratamiento de pepitas remanentes en los alvéolos.
7. Separa claramente: verificado geométricamente en CAD, animado cinemáticamente, estimado por cálculo y pendiente de prueba impresa/física. No afirmes que una animación demuestra que nunca habrá atascos.
8. Incluye una lista breve de mediciones/calibraciones que debe hacer el usuario con la balanza de la profesora y los componentes reales: masa por pepita de cada color, resolución de la balanza, diámetro máximo de pepitas, ajuste y sentido real de los SG90 y velocidad/par real del RB04M022.

El diseño debe quedar dimensionado y parametrizado para continuar sin nuevas decisiones conceptuales. Las únicas verificaciones físicas pendientes deben quedar nombradas de forma concreta, con probeta o criterio de aprobación asociado.
