# Especificación de cambios y validación — mezcladora mini v2

## Propósito y estado

Este documento convierte la auditoría de `auditoria_mezcladora_mini.md`, el archivo de parámetros `mini_def.py`, los reportes de geometría y el plano del 28BYJ-48 en una lista de decisiones para rehacer el módulo dosificador en SolidWorks 2025. Es una especificación de diseño; todavía no modifica ni valida la nueva geometría en SolidWorks.

**Conclusión:** no imprimir aún el ensamble completo. La primera impresión útil es un módulo dosificador funcional de un color, con motor, rueda, carcasa, tapa, tolva, tubo y servo reales. La simulación CAD puede demostrar espacio, movimiento e interferencias; el flujo sin atascos requiere además probar las pepitas reales.

## Software y método

Recomiendo mantener SolidWorks como modelo maestro y crear una copia `mini_v2`. Ya existen allí 23 piezas, un ensamble de 53 componentes y las uniones de movimiento. Rehacer todo en Fusion duplicaría la geometría y exigiría reconciliar dos versiones. El cambio de aplicación no tiene un multiplicador fijo de tokens: el consumo depende de cuántas piezas, datos y rondas de revisión se procesen.

Para la visualización se debe usar un estudio de movimiento con contactos y motores, no solo una animación de posiciones. SolidWorks Motion Analysis puede incorporar contacto, material, fricción, gravedad, fuerzas y motores, pero requiere el complemento/licencia compatible. Fusion también tiene juntas, estudios de movimiento y conjuntos de contacto. En ninguno de los dos una animación estándar certifica el flujo granular de decenas de bolitas. [Documentación de SolidWorks Motion Analysis](https://help.solidworks.com/2021/English/SWConnected/motionstudies/c_Motion_Analysis.htm), [contacto en SolidWorks](https://help.solidworks.com/2023/english/SolidWorks/motionstudies/c_component_contact.htm?id=22.7), [Contact Sets en Fusion](https://help.autodesk.com/cloudhelp/ENU/Fusion-Assemble/files/ASM-CONTACT-SETS.htm).

La skill de Fusion indica calcular primero, centralizar cotas, contrastar volumen y caja envolvente, verificar interferencias y barrer el recorrido completo. La skill de Ackermann describe automatización de SolidWorks para otro proyecto. Tomo esos métodos como referencias, no sus medidas de tolerancia de Ackermann: los encajes de esta mezcladora se deben calibrar con la impresora, el filamento y las piezas reales.

## Geometría base y cálculos

Las siguientes medidas salen de la definición de piezas y del informe de auditoría. Son nominales de CAD, no mediciones de la máquina impresa.

| Característica | Cálculo/valor nominal | Consecuencia |
|---|---:|---|
| Alvéolos por rueda | 40 | Mantener en la primera versión para no cambiar también la dosificación. |
| Giro por pepita | 360° / 40 = **9°** | La rueda debe indexar un alvéolo por pepita. |
| Radio de centros de alvéolos | 36 mm | Separación sobre el arco: 2π·36/40 = **5,655 mm**. |
| Ancho nominal del canal | 4,5 mm | Con pepita de 4,05 mm quedan 0,45 mm diametrales, o 0,225 mm por lado si está centrada; con 4,01 mm quedan 0,49 mm diametrales. Confirmar el máximo real y la resolución XY de la impresora. |
| Pared entre canales a R=36 | 5,655 − 4,5 = **1,155 mm** | Mantener un espesor que la impresora pueda producir de forma repetible; no adelgazar la rueda antes de una prueba. |
| Pepita y canto de rueda | Centro de pepita nominal a R=38,025 mm; canto a R=38,25 mm | La pepita queda retenida radialmente por el aro. Falta impedir que escape axialmente por detrás. |
| Paso del tubo | ID 12 mm frente a pepita D=4,05 mm | Caben casi tres diámetros en el ancho; pueden formarse puentes. |
| Estrechamiento de tolva | D7 / D4,05 = **1,73** | Riesgo de puenteo. Probar el D7 actual frente a una abertura suavizada de 9×7 mm; no ampliar sin comprobar que sigue llenando un solo alvéolo. |
| Volumen de la esfera D=4,05 | π·4,05³/6 = **34,8 mm³** | Referencia para capacidad y conteo. Medir también D máximo, mínimo y ovalamiento de las pepitas reales. |
| Tubo CAD recto | ID 12, L=24; volumen interior ≈ **2.714 mm³** | A empaquetamiento 0,45–0,60 contiene aproximadamente 35–47 pepitas D4,05. El cono de la tolva añade capacidad; el informe estima 45–62 pepitas para el depósito total. Está justo para una receta de 50 pepitas de un solo color. |
| Pasos nominales del 28BYJ-48 | PDF 1/64: 4096 medios pasos/vuelta de rueda | 4096/40 = **102,4 medios pasos por alvéolo**; cada intervalo de movimiento debe alternar entre 102 y 103 pasos. No redondear siempre a 102. |
| Variante real de reducción | Auditoría cita aprox. 63,684:1 en algunas unidades: 4075,8 medios pasos/vuelta; 4075,8/40 = **101,9** | Medir la unidad real. Para 50 pepitas, objetivo aproximado 5095 pasos si se confirma esa reducción, o 5120 si se confirma 4096/vuelta. No fijar el firmware con un valor supuesto. |
| Velocidad de referencia del motor | 100–120 Hz según el rango del PDF | Aproximadamente 1,02–0,85 s por pepita, es decir 51–43 s por 50. El par a velocidades superiores no está garantizado por el informe. |

Para el firmware, medir `S = medios_pasos_por_vuelta` en el conjunto real y calcular `objetivo(k) = round(k*S/40)`, moviendo `objetivo(k)-objetivo(k-1)` pasos. Así el error de redondeo no se acumula. Hacer homing al inicio y mantener un solo sentido de giro para reducir el efecto del juego de la reductora.

## Cambios obligatorios por pieza

### R-01 — rueda dosificadora

1. Mantener 40 alvéolos, paso de 9°, ancho nominal de 4,5 mm y disco de 6 mm hasta probar las pepitas reales.
2. Sustituir el hueco D de NEMA por un cubo para el eje del 28BYJ-48: eje nominal D5 con dos planos, anchura entre caras cercana a 3 mm y tramo plano de unos 6 mm según el PDF auditado. Medir la unidad comprada con calibrador antes de cerrar el CAD.
3. No usar un agujero holgado ni confiar en un press-fit sin cupón. Primera opción: cubo con dos planos que copie el eje y una sujeción tipo abrazadera partida con tornillo M3. Alternativa: prisionero M3 apoyado sobre un plano; comprobar el juego angular bajo carga. La forma final del tornillo, tuerca/insertos y cubo depende de la impresión y del eje real.
4. Investigar el cierre axial de alvéolos dejando un fondo integrado de **1,2 mm como primer prototipo** dentro del disco existente de 6 mm. El canal quedaría con unos 4,8 mm de profundidad axial, mayor que D4,05, y el fondo no añadiría una placa detrás del engrane. Verificar el corte ciego en CAD y probar que la bolita no escapa por la cara frontal, cuyo espacio con la tapa es nominalmente 0,5 mm.
5. La auditoría indica que el aspa R-04 no llega a la zona de carga ni a las bolitas asentadas. Primera opción: quitar aspa y transmisión si se confirma que no hacen otra función. Esto reduce piezas, rozamiento y puntos de pellizco. Si se conserva, demostrar la función y calcular nuevamente el par y la cavidad trasera.

### R-02 — carcasa y placa del motor

1. El PDF auditado da cuerpo de 28 mm de diámetro, 19 mm de fondo, resalte D9×1,5 mm y eje descentrado 8 mm respecto al centro del cuerpo.
2. Agregar los dos montajes de orejas: 35±0,2 mm entre centros; línea de agujeros a 8 mm del eje de salida. Como disposición inicial en coordenadas locales, orientar el cuerpo hacia afuera del centro de la máquina: si el eje de la rueda es (0,0) y la radial hacia afuera es +X, centrar la carcasa del motor en (+8,0) y ubicar los centros de orejas en (+8,+17,5) y (+8,−17,5) mm. Rotar el patrón con cada módulo.
3. Los agujeros D4,2 pertenecen a las orejas del motor en el plano; para fijarlo, seleccionar tornillos M3 y un método de retención definido (tuerca, inserto o tornillo a través). No tratar D4,2 como un agujero impreso de precisión ni asumir que un M4 tendrá holgura correcta.
4. Modelar el resalte del motor, el espacio de la cubierta de cables y una salida de cable sin doblez brusco. La auditoría probó cuatro orientaciones del cuerpo sin choques con sólidos, pero no validó el cable flexible real ni su acceso de montaje.
5. Incorporar una superficie de apoyo concéntrica para limitar cabeceo de la rueda. Antes de añadir un segundo apoyo rígido, revisar alineación: dos apoyos descentrados pueden frenar el motor. Preferir un piloto/buje con holgura de deslizamiento calibrada y medir el rozamiento montado.

### R-03 — tapa

1. Mantenerla desmontable para limpiar y observar la rueda. El modelo actual usa una tapa de 4 mm y 0,5 mm de luz axial respecto al disco.
2. Verificar que la tapa conserve la contención de pepitas sin rozar el disco al imprimirse y atornillarse. Añadir o integrar el apoyo delantero solo después de definir el cubo y el eje del motor.
3. Añadir un alojamiento para sensor Hall de origen por rueda y una marca/imán en R-01 si se adopta esta solución. Medir el imán y el sensor reales para dimensionar bolsillo y entrehierro. El TCRT5000 no está en el CAD y la carcasa cerrada no le da visión a la rueda.

### R-05, R-06 y R-07 — tolva, servo y tubo

1. Conservar el paso de tubo ID12 / OD16 como punto de partida, pero medir el tubo comercial. El CAD deja un alojamiento de aproximadamente 16,3 mm para un tubo OD16: 0,3 mm diametrales nominales; probar retención y extracción antes de fijarlo.
2. Modelar solo **un SG90 por módulo de color**, con orejas, tornillos y brazo reales. La documentación indica tres SG90 de alimentación (uno por color) y uno en la salida; no son tres servos por tubo.
3. El servo actual mueve una compuerta de entrada con carrera de 9 mm. No cumple la función descrita de liberar pepitas después de la rueda. Decisión funcional pendiente: (A) conservarlo como aislamiento de entrada, rediseñándolo para que no pellizque una bolita y probando cierre con depósito lleno, o (B) crear una compuerta de salida nueva. Si se pone una compuerta cerrada a la salida mientras la rueda gira, la rueda puede seguir llevando bolitas contra el bloqueo y atascarse; debe interbloquearse con la rueda o llevar un buffer con capacidad y geometría diseñados. No mover el servo sin modelar esa interacción.
4. Probar dos entradas a la rueda: cono actual D7 con borde redondeado y un inserto alternativo de 9×7 mm con transición suave. Comprobar que el ensanchamiento no permita que dos bolitas se acuñen simultáneamente ni que una quede atrapada en el borde de salida; el borde debe llevar chaflán en el sentido de giro elegido.
5. El tubo de 24 mm por sí solo puede no almacenar 50 bolitas. Como objetivo inicial de prueba, verificar que el conjunto tubo+tolva cargue **60** (50 requeridas más 20% de reserva) y alimente sin puenteo. Si no, aumentar el almacenamiento y volver a revisar la altura total de 300,1 mm.

### G-01 y sensor de origen

G-01 es un sensor de paso de salida; no es el sensor de homing TCRT5000. La auditoría encontró que su extremo queda a 3,02 mm del cono y obstruye el recorrido. Probar acortar el extremo inferior 3 mm (14 mm a 11 mm en el modelo de tubo) o modelar un extremo inclinado paralelo al cono. El cálculo indica que 1 mm basta sin margen y 3 mm deja unos 6,02 mm de hueco bajo el eje; volver a comprobar toda la sección y que el haz óptico siga alineado.

Para el origen, usar como primera alternativa un Hall y un imán por rueda. Si se insiste en TCRT5000, diseñar una ventana real hacia la cara de la rueda y una marca que contraste en infrarrojo; el color visible no garantiza ese contraste.

### E-01, D-01 y C-01 — embudo, mezclador y vaso

1. La geometría actual tiene 1,5 mm entre el pico del embudo y la parte alta del mezclador, menos que el diámetro de una bolita.
2. La simulación auditada deja pasar la bolita si la parte más alta del mezclador termina a **14 mm o menos del fondo exterior del vaso** (hueco pico-mezclador de 8 mm). Opción intermedia de 16 mm da 6 mm de hueco, pero menos margen. La cota actual reportada es 20,5 mm; el cambio recomendado es acortar la envolvente alta en al menos 6,5 mm hasta 14 mm, manteniendo la parte baja de las aspas a 1,5 mm del fondo interior. **No bajar el mezclador completo**: eso podría hacer que las aspas choquen con el fondo.
3. Comprobar que las aspas acortadas todavía mezclen. El motor DC de 12 V no tiene modelo real ni cotas confirmadas; no cerrar soporte ni acople hasta medirlo. Fijar axialmente el mezclador al motor después de crear la nueva separación.
4. El vaso tiene fondo plano y salida descentrada; probar el vaciado y considerar fondo inclinado o giro del mezclador durante la descarga. Medir el vaso comercial antes de cerrar C-01/H-02.

## Ensamble y secuencia que debe visualizarse

- Un eje revoluto para cada rueda y para el mezclador; una unión lineal para cada compuerta; unión de salida para la barra final.
- Modelar el 28BYJ y su ULN2003 como envolventes; definir giro, velocidad medida y posiciones por índice de alvéolo. Modelar el SG90 y el brazo con el recorrido real, topes y sentido de apertura.
- Secuencia: homing; seleccionar rojo; abrir su alimentación si se conserva esa compuerta; dosificar la cantidad calculada; esperar el tiempo de tránsito o confirmar llegada; repetir verde y azul; mezclar por 5 s medidos con el motor real; abrir salida; cerrar y volver a estado seguro.
- El informe actual dice que `mezclar()` solo anima SolidWorks y hace 3 vueltas, no que exista firmware de rueda. No usar esa animación como prueba de los 5 segundos ni de la electrónica.
- Antes de reconstruir el ensamble completo, validar el primer módulo y fijar la función de la compuerta. Después replicarlo en los tres colores y revisar la orientación de cables, servos y soportes en cada posición.

## Impresión de prueba y criterios de aprobación

### Antes de imprimir

Medir con calibrador: 20 pepitas por color (mínimo, máximo y promedio); eje D5 y distancia entre planos del 28BYJ-48 real; proyección y longitud del tramo plano; agujeros/orejas del motor; carcasa, orejas, eje y brazo del SG90; tubo ID/OD; diámetro y posición de tornillos. Registrar impresora, boquilla, filamento, altura de capa, ancho de línea y orientación. Si el SG90, el tubo o el motor mezclador real no están disponibles, marcar esos alojamientos como provisionales.

### Imprimir un módulo

Imprimir rueda, carcasa/placa de motor, tapa, tolva, compuerta, brazo del servo y un tramo de tubo con la longitud real. Usar tapa removible o transparente para inspeccionar el recorrido. Incluir una probeta de acople y un cupón con canales de 4,5 / 4,7 / 4,9 mm para calibrar el paso de las pepitas; no cambiar la cota de la rueda completa a partir de una sola impresión mal orientada.

### Aprobación mínima del módulo

1. Motor y SG90 se instalan con tornillos sin forzar; cable sale y puede retirarse sin desmontar toda la máquina.
2. Rueda da 40 pasos manuales en una dirección sin roce, inclinación ni puntos duros. La tapa no frena la rueda.
3. Probar llenado y descarga con 100 bolitas en total; cero bolitas fugadas por detrás, cero pellizcos y ningún doble conteo. Hacer dosis de 10, 25 y 50 con conteo manual.
4. Repetir con depósito lleno, medio y casi vacío. La compuerta hace 50 aperturas/cierres sin atascar ni forzar el SG90.
5. Medir pasos reales por vuelta y ejecutar al menos 20 búsquedas de origen; anotar dispersión angular. No declarar el conteo exacto sin ese ensayo.
6. Para el recorrido posterior, probar por separado 100 bolitas a través del G-01 corregido y del cono. Para el embudo-mezclador, ninguna bolita debe quedarse en el pico en 20 intentos desde reposo. Esas pruebas no las sustituye el módulo de rueda.

Un único módulo aprobado prueba el ajuste de ese color y sus interfaces; no garantiza todavía los otros dos motores, el cableado común, la mezcla, los 5 g/5 ml ni la descarga final.

## Datos aún necesarios para cerrar cotas

1. Diámetro máximo real de las bolitas (20 por color) y objetivo acordado: 50 pepitas, 5 ml o 5 g. La auditoría dice que la guía pide 5 ml y el CAD reparte 50 pepitas; no hay balanza en el diseño.
2. Mediciones del 28BYJ-48 comprado si difiere del PDF, especialmente eje/plano, orejas y cubierta del cable.
3. Medidas del SG90 y horn reales.
4. Tubo comercial (ID, OD, material y largo que se desea).
5. Impresora, material y boquilla.
6. Modelo exacto y dimensiones del motor DC de 12 V del mezclador.
7. Confirmación de la función de los tres SG90 de color: aislamiento de entrada o compuerta de salida.

## Fuentes de proyecto

- Auditoría: `auditoria_mezcladora_mini.md` y scripts/resultados `audit_28byj`, `audit_fix`, `audit_geo`, `audit_pico`, `audit_sensor`, `audit_tt`.
- Geometría: `mini_def.py`, en la carpeta de auditoría.
- Base SolidWorks: `rueda_dosi/solidworks_mini/`.
- Motor: PDF Kiatronics `28BYJ-48.PDF` y foto aportados por el usuario.
- Skills aportadas: `mecanica.skill` de Fusion y `renata-mecanica-ackermann/SKILL.md`, usadas como referencias de metodología, no como especificación de cotas de esta máquina.
