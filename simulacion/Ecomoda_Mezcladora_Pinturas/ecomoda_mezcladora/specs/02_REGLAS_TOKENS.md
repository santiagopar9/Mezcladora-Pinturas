# Reglas para no gastar tokens de golpe

Pixel Agents en sí no consume tokens: solo lee los `.jsonl` locales de Claude Code (según su README). El gasto lo generan las sesiones de Claude Code cuando trabajan y el contexto que cargan.

## Reglas

1. **Una fase activa a la vez.** Fase 1 termina antes de empezar la 2. No abrir las 13 sesiones juntas.
2. **Máximo 3 sesiones activas al mismo tiempo** dentro de una fase.
3. **Nadie lee el documento maestro completo.** Cada agente lee su brief (`briefs/<rol>.md`) y los entregables de la fase anterior que le toquen.
4. **Un resumen de la guía, no el PDF.** Convertir la guía a `specs/resumen_guia.md` una sola vez (lo hace Betty en Fase 1). Los demás agentes nunca abren el PDF.
5. **Entregables como memoria compartida.** Cada agente escribe su salida en `entregables/faseN/` y termina. La siguiente sesión lee solo ese archivo.
6. **`/clear` al cambiar de tarea**, para no arrastrar el contexto de otra tarea.
7. **`/compact` cuando una sesión crezca mucho** y siga siendo la misma tarea.
8. **Modelo según la tarea:** el más potente para la FSM y el diseño de Proteus; uno intermedio para mecánica y pruebas; uno ligero para formato, BOM y revisiones de ortografía. Cambia con `/model`.
9. **Cerrar sesiones inactivas.** Una sesión abierta y sin trabajo no consume tokens, pero si se reanuda arrastra todo su historial.
10. **Revisar el consumo** con el comando de uso de Claude Code en tu versión (confirmar el nombre con `/help`).

## Orden de trabajo por fase

| Paso | Qué hace | Quién lee |
|---|---|---|
| 1 | Betty resume la guía y escribe requerimientos | PDF de la guía (una vez) |
| 2 | Nicolás diseña FSM y tiempos | `specs/00_PROYECTO_ECOMODA.md` (sección 2 y 3) + `entregables/fase1/` |
| 3 | Armando y Mario diseñan CAD y circuito | `entregables/fase2/` + su brief |
| 4 | Freddy mide y Marcela redacta | `entregables/fase3/` + sus briefs |

## Señales de que se está gastando demasiado

- Una sesión tarda mucho en responder al primer mensaje: probablemente cargó demasiados archivos.
- Un agente relee el documento maestro varias veces: su brief no es suficiente, hay que recortarlo.
- Dos agentes hacen el mismo trabajo: uno de los roles está duplicado.
