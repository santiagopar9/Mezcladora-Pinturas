# Contexto del proyecto (resumen corto para agentes de Claude Code)

Dueño: Santiago, Ingeniería Mecatrónica 4to semestre, UMNG. Responder en español, sin emojis, código comentado y explícito, informes en formato IEEE de dos columnas. Si un cálculo o dato no es seguro, decirlo y validarlo 2 o 3 veces.

## Qué es
Práctica 6 de Digitales y Laboratorio: sistema digital que dosifica pepitas de colores (R, G, B) y las mezcla para obtener 10 colores. La oficina de Pixel Agents está temática de ECOMODA ("Yo soy Betty, la fea") y sirve para supervisar a los agentes.

## Decisiones cerradas
- Control solo con ESP-32 (FSM en GPIO). Pendiente confirmar con la docente Luisa Fernanda García Vargas por el ítem 4 de la rúbrica (parece penalizar microcontroladores) y por los pesos (suman 20, ítems sobre 5.0).
- 1 pulso = 0.25 ml; 20 pulsos por lote = 5 ml. Tabla de pulsos en specs/00_PROYECTO_ECOMODA.md.
- Dosificación secuencial sin solapamiento; mezcla 5 s con motor DC; LED de alarma hasta RESET.

## Estado (2026-10-18)
- Hecho: lógica de la FSM en 03_electronica/firmware/fsm_core.h, probada en computador (test_host/test_fsm.cpp). Borradores de las fases 1, 2 y 4 en entregables/. Sketch del ESP-32 sin compilar en placa. Pines propuestos sin verificar.
- Pendiente: calibrar T_ON y T_OFF con probeta (valores actuales son supuestos), diseño CAD de pepitas, esquemático y simulación, mediciones reales (no inventarlas), informe IEEE.
- Personajes: char_6 a char_12 en ecomoda_personajes. Pixel Agents asigna personaje al azar; ver specs/PLAN_B_personajes.md.

## Reglas para ahorrar tokens
Una fase activa a la vez, máximo 3 sesiones, leer solo tu CLAUDE.md y los entregables que tu brief nombra, no abrir el PDF de la guía completo, dejar el resultado en entregables/ y terminar.
