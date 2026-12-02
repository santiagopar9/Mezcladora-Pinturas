# ECOMODA S.A. — Sistema digital de mezcla de pinturas (pepitas RGB)

Documento maestro corregido. Práctica 6, Digitales y Laboratorio, UMNG, 2026-II.
Fuente única de decisiones. Los agentes NO leen este archivo completo: leen su brief y los entregables de su fase.

## 1. Decisiones de diseño (cerradas)

| Tema | Decisión | Fuente |
|---|---|---|
| Material dosificado | Pepitas de colores para bisutería (no fluidos) | Guía práctica 6, sección 7 (seguridad) |
| Controlador | ESP-32, lógica de control en FSM implementada con GPIO | Guía práctica 6, sección 7 |
| Volumen objetivo | 5 ml por lote, dosificados por pulsos de 0.25 ml (20 pulsos por lote) | Decisión del equipo |
| Recetas | 10 códigos (1 a 10) | Guía práctica 6, tabla de colores |
| Secuencia | Dosificación estrictamente secuencial, sin solapamiento de dosificadores | Guía práctica 6, sección 11 |
| Mezcla | Motor DC con paleta, 5 s de agitación | Propuesta del equipo |
| Fin de proceso | LED de alarma visual que permanece hasta RESET | Guía práctica 6, sección 11 |

**Pendiente a confirmar con la docente (Luisa Fernanda García Vargas):** la rúbrica de la práctica 6 (ítem 4) penaliza microcontroladores, mientras que la guía exige ESP-32. Documentar la respuesta por escrito.

## 2. Tabla de dosificación en pulsos enteros (1 pulso = 0.25 ml)

Cada fila suma 20 pulsos = 5.00 ml. Gris corregido: 1.66 ml × 3 sumaba 4.98 ml; en pulsos enteros queda exacto.

| Código | Color | R (pulsos) | G (pulsos) | B (pulsos) | R (ml) | G (ml) | B (ml) | Total |
|---|---|---|---|---|---|---|---|---|
| 1 | Rojo | 20 | 0 | 0 | 5.00 | 0.00 | 0.00 | 5.00 |
| 2 | Verde | 0 | 20 | 0 | 0.00 | 5.00 | 0.00 | 5.00 |
| 3 | Azul | 0 | 0 | 20 | 0.00 | 0.00 | 5.00 | 5.00 |
| 4 | Amarillo | 10 | 10 | 0 | 2.50 | 2.50 | 0.00 | 5.00 |
| 5 | Cian | 0 | 10 | 10 | 0.00 | 2.50 | 2.50 | 5.00 |
| 6 | Magenta | 10 | 0 | 10 | 2.50 | 0.00 | 2.50 | 5.00 |
| 7 | Naranja | 15 | 5 | 0 | 3.75 | 1.25 | 0.00 | 5.00 |
| 8 | Morado | 5 | 0 | 15 | 1.25 | 0.00 | 3.75 | 5.00 |
| 9 | Verde claro | 5 | 15 | 0 | 1.25 | 3.75 | 0.00 | 5.00 |
| 10 | Gris | 7 | 7 | 6 | 1.75 | 1.75 | 1.50 | 5.00 |

**Advertencia:** la equivalencia pulso → ml es teórica para pepitas. Debe calibrarse midiendo con probeta (o balanza) cuántos ml entrega cada dosificador por pulso. Esa medición es el dato real que pide el análisis 1 de la guía. No reportar errores sin medirlos.

## 3. Máquina de estados (FSM, modelo Moore)

| Estado | Salidas activas | Condición de salida |
|---|---|---|
| S0 IDLE | ninguna | Código válido + START |
| S1 DECODE_LOAD | ninguna | Carga contadores R, G, B desde la tabla |
| S2 DOSE_R | DOS_R | Contador R = 0 (si R = 0, se salta) |
| S3 DOSE_G | DOS_G | Contador G = 0 (si G = 0, se salta) |
| S4 DOSE_B | DOS_B | Contador B = 0 (si B = 0, se salta) |
| S5 MIX | MOTOR | Tiempo de agitación cumplido (5 s) |
| S6 DONE | ALARMA | Pulsación de RESET |
| S7 ERROR (opcional) | todas OFF | Fallo de dosificador o parada de emergencia |

**Cero solapamiento por diseño:** solo una salida de dosificación puede estar activa en cada estado. No hace falta lógica de guarda adicional, porque las salidas están decodificadas desde el estado.

**Contador por pulsos:** en S2, S3 y S4 se cuenta un pulso por cada 0.25 ml entregado. Cuando el contador llega a cero, pasa al siguiente estado.

## 4. Roster y fases

Núcleo (6 agentes): Betty, Nicolás, Mario, Armando, Freddy, Marcela.
Opcionales: Aura, Hugo, Inesita, Daniel, Patricia, Sandra, Roberto (ver `briefs/opcionales.md`).

| Fase | Agentes activos | Entregables |
|---|---|---|
| 1 Requerimientos | Betty | `entregables/fase1/requerimientos.md`, `entregables/fase1/resumen_guia.md` |
| 2 Lógica y geometría | Nicolás (+ Inesita opcional) | `entregables/fase2/fsm.md`, `entregables/fase2/tiempos.md`, `entregables/fase2/layout_mecanico.md` |
| 3 Diseño | Armando, Mario | `entregables/fase3/cad.md`, `entregables/fase3/esquematico_y_firmware.md` |
| 4 Pruebas e informe | Freddy, Marcela (+ Roberto simulacro) | `entregables/fase4/mediciones.md`, `entregables/fase4/informe_ieee.md` |

Solo una fase está activa a la vez (ver `02_REGLAS_TOKENS.md`).

## 5. Rúbrica (pesos según el PDF)

Los pesos de los 16 ítems suman 20 (la rúbrica indica "/5.0" por ítem). Confirmar con la docente la escala final.

| Ítem | Peso | Dónde se cubre |
|---|---|---|
| 1 Entradas y salidas | 1.0 | Fase 1 |
| 2 Diagrama de bloques (control path / data path) | 1.5 | Fase 1 |
| 3 Descripción funcional de bloques | 1.0 | Fase 1 |
| 4 Diseño detallado y justificación (sin microcontroladores según rúbrica) | 1.5 | Pendiente de confirmación |
| 5 Diagramas de estados | 2.0 | Fase 2 |
| 6 Diagramas de tiempo | 1.0 | Fase 2 y 4 |
| 7 Lógica secuencial de válvulas | 0.5 | Fase 2 |
| 8 Estrategia de temporización | 1.0 | Fase 2 |
| 9 Control del motor DC | 0.5 | Fase 3 |
| 10 Simulación y validación funcional (Proteus) | 3.0 | Fase 3 |
| 11 CAD mecánico e integración | 2.0 | Fase 3 |
| 12 Funcionamiento total | 1.5 | Fase 4 |
| 13 Protocolo de pruebas | 1.0 | Fase 4 |
| 14 Sustentación | 1.0 | Fase 4 |
| 15 Informe IEEE | 1.0 | Fase 4 |
| 16 Roles en equipo | 0.5 | Fase 4 |

## 6. Riesgos y reglas de honestidad

- No se presentan mediciones que no se hicieron. Si no hay osciloscopio o probeta, la sección correspondiente dice "simulado" o "pendiente de medir".
- Proteus: verificar que la biblioteca de Proteus 8 tenga modelo de ESP-32 antes de planear la simulación de la práctica.
- Los nombres de archivos de este documento son los únicos válidos. Cualquier otro nombre se corrige.
- El equipo debe entender cada decisión: la sustentación pregunta por qué, no solo qué.
