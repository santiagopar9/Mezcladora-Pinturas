# Resumen de la guía - Práctica 6 "Sistema de mezcla de pinturas"

Estado: el PDF de la guía NO estaba disponible en el disco al revisar este resumen. Se contrastó únicamente con `specs/00_PROYECTO_ECOMODA.md` (sección 1 y 5). Todo lo que no se pudo confirmar queda marcado como **[Por verificar contra el PDF]**. Cuando el PDF esté disponible, Betty debe leerlo una vez y corregir lo que difiera.

## Contenido

| Tema | Resumen | Origen | Estado |
|---|---|---|---|
| Objetivo | Sistema digital que dosifica tres colores base (R, G, B) y los mezcla para obtener 10 colores. | Conversación con Santiago; coherente con 00 (10 recetas). | [Por verificar contra el PDF] |
| Entradas | Código de color, START, RESET. PARO es un extra del equipo, no de la guía. | Conversación; 00. | [Por verificar contra el PDF] |
| Anchura del código | 4 bits (1 a 10 válidos). | Supuesto del equipo para codificar 10 valores. | [Por verificar contra el PDF] |
| Salidas | Tres dosificadores, motor de agitación, LED de alarma. | Conversación; 00. | [Por verificar contra el PDF] |
| Secuencia | Dosificación estrictamente secuencial, sin solapamiento. | 00 la cita como guía, sección 11. | [Por verificar contra el PDF] |
| Fin de proceso | LED de alarma que permanece hasta RESET. | 00 la cita como guía, sección 11. | [Por verificar contra el PDF] |
| Controlador | ESP-32 con la FSM implementada en GPIO. | 00 lo cita como guía, sección 7. | [Por verificar contra el PDF] |
| Material | Pepitas de colores para bisutería, no fluidos. | 00 lo cita como guía, sección 7 (seguridad). | [Por verificar contra el PDF] |
| Recetas | 10 códigos (1 a 10), tabla de colores de la guía. | 00 sección 2. | [Por verificar contra el PDF] |
| Volumen y pulsos | 5 ml por lote, pulsos de 0.25 ml, 20 pulsos por lote. | Decisión del equipo (no es de la guía). | Decisión del equipo |
| Agitación | Motor DC con paleta, 5 s. | Propuesta del equipo (no es de la guía). | Decisión del equipo |
| Análisis 1 | Calibración del volumen por pulso con probeta o balanza. | 00 sección 2 lo atribuye a la guía. | [Por verificar contra el PDF] |

## Pendientes con la docente (Luisa Fernanda García Vargas)

1. Ítem 4 de la rúbrica ("Diseño detallado y justificación", peso 1.5) vs ESP-32: según 00, la rúbrica penaliza el uso de microcontroladores, mientras la guía exige ESP-32. PENDIENTE de confirmar y dejar la respuesta por escrito.
2. Escala de la rúbrica: los pesos de los 16 ítems suman 20 (verificado con la tabla de 00 sección 5), pero cada ítem se califica sobre 5.0. PENDIENTE de aclarar cómo se obtiene la nota final.

## Decisión del equipo

Pepitas de colores en lugar de pintura líquida (cerrada en 00 sección 1).
