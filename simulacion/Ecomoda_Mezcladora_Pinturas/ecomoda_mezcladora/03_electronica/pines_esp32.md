# Pines ESP-32 (PROPUESTA, NO VERIFICADA EN PLACA)

Verificar contra el pinout de tu placa (DevKit de 30 o 38 pines cambia la serigrafía). Se evitan GPIO 0, 2, 12, 15 (pines de arranque) y GPIO 34-39 (solo entrada, sin pull-up interna).

| Señal | GPIO | Tipo | Nota |
|---|---|---|---|
| CODIGO bit 0 | 16 | Entrada, pull-up interna | Interruptor DIP, activo en bajo |
| CODIGO bit 1 | 17 | Entrada, pull-up interna | |
| CODIGO bit 2 | 18 | Entrada, pull-up interna | |
| CODIGO bit 3 | 19 | Entrada, pull-up interna | |
| START | 21 | Entrada, pull-up interna | Pulsador a GND |
| RESET | 22 | Entrada, pull-up interna | Pulsador a GND |
| PARO | 23 | Entrada, pull-up interna | Pulsador a GND |
| DOS_R | 25 | Salida | Hacia optoacoplador y driver |
| DOS_G | 26 | Salida | Idem |
| DOS_B | 27 | Salida | Idem |
| MOTOR | 32 | Salida | Optoacoplador + transistor/MOSFET + diodo flyback |
| ALARMA | 33 | Salida | LED con resistencia (o por driver) |

Reglas eléctricas: el ESP-32 trabaja a 3.3 V y no debe manejar cargas directamente; usar optoacopladores y masa de potencia separada. Los valores de resistencias y transistores no están calculados aquí: Mario debe calcularlos con las hojas de datos reales.
