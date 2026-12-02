# Estructura de oficina Pixel Agents — ECOMODA

## 1. Árbol de carpetas (una zona por carpeta)

```
ecomoda_mezcladora/
├── CLAUDE.md                      # reglas globales (cortas): idioma, nombres de archivo, no leer todo el proyecto
├── specs/
│   ├── 00_PROYECTO_ECOMODA.md     # fuente única de decisiones (solo lectura para agentes)
│   └── resumen_guia.md            # resumen de 1 página de la guía práctica 6 (se genera una vez)
├── 00_requerimientos/             # zona Recepción — Betty
├── 01_logica/                     # zona Lógica — Nicolás (FSM, tiempos)
├── 02_mecanica/                   # zona Mecánica — Armando (+ Inesita, Hugo opcionales)
├── 03_electronica/                # zona Electrónica — Mario (Proteus, firmware ESP-32)
├── 04_pruebas/                    # zona Laboratorio — Freddy (mediciones, simulación)
├── 05_informe/                    # zona Oficina de informes — Marcela (+ Roberto, Sandra, Patricia)
└── entregables/
    ├── fase1/
    ├── fase2/
    ├── fase3/
    └── fase4/
```

## 2. Mapa de zonas en Pixel Agents

En el editor de Layout (botón Layout) crea una **área** por carpeta y asígnala a la carpeta correspondiente. Así, cuando un agente trabaja en `01_logica/`, su personaje se sienta en la zona de Lógica.

| Zona de oficina | Carpeta asignada | Personaje (núcleo) |
|---|---|---|
| Recepción | `00_requerimientos/` | Betty |
| Lógica | `01_logica/` | Nicolás |
| Mecánica | `02_mecanica/` | Armando |
| Electrónica | `03_electronica/` | Mario |
| Laboratorio | `04_pruebas/` | Freddy |
| Informes | `05_informe/` | Marcela |

## 3. Personajes: consistencia y vestimenta

**Lo que sí está verificado (README público de Pixel Agents):**

- Hay 6 personajes diversos. Cada terminal de Claude Code recibe uno propio ("one agent, one character").
- Es posible cargar personajes externos con **Settings → Add Asset Directory**.
- Los personajes integrados viven en `webview-ui/public/assets/`.
- El editor de Layout permite colocar, rotar y recolorear mobiliario. **No menciona cambiar la ropa de los personajes.**
- No hay criterio documentado para asignar un personaje concreto a un agente.

**Lo que no está verificado:** el formato exacto de un paquete de personajes (tamaño de la hoja de sprites, animaciones necesarias). Antes de diseñar sprites hay que copiar la carpeta `webview-ui/public/assets/` del código fuente y revisar cómo está hecho un personaje integrado.

**Plan práctico para que cada personaje represente a su rol:**

1. Mantén una tabla fija "rol → personaje". OJO: Pixel Agents asigna el personaje al azar entre los menos usados; no sale según el orden de creación. Para forzarlo ver `03_FORMATO_PERSONAJES.md` sección 4 y `PLAN_B_personajes.md`.
2. Usa el nombre del rol en el nombre de la sesión (Betty, Nicolás, etc.) para identificarlo rápido.
3. Si quieres vestimenta propia (por ejemplo, bata blanca para Pruebas), crea un paquete de personajes con el mismo formato de los integrados y cárgalo con Add Asset Directory. Solo después de revisar el formato en el código fuente.

## 4. Lo que requiere confirmación

- Que la versión instalada de la extensión acepte paquetes externos de personajes (confirmar en Settings).
- Que el formato de sprites sea el mismo en la versión de VS Code 1.139.1 que tienes.
