# Formato de personajes Pixel Agents (verificado en el código fuente)

Fuente: repositorio pablodelucca/pixel-agents, archivos `core/src/assets/constants.ts`, `core/src/assets/pngDecoder.ts`, `server/src/assetLoader.ts`, `server/src/paletteAssigner.ts`, `webview-ui/src/office/sprites/spriteData.ts`.

## 1. Hoja de sprites

- Un PNG por personaje: `char_N.png`, tamaño **112 × 96 px**, RGBA.
- Cuadrícula: **7 frames por fila × 3 filas**. Cada frame mide **16 × 32 px**.
- Filas (de arriba a abajo):
  1. Abajo (DOWN), frames 0 a 6, píxeles en `y 0–31`
  2. Arriba (UP), `y 32–63`
  3. Derecha (RIGHT), `y 64–95`
- Izquierda no tiene fila propia: se genera espejando la derecha.

## 2. Uso de cada frame

| Estado | Frames usados | Secuencia |
|---|---|---|
| Caminar | 0, 1, 2 | 0 → 1 → 2 → 1 |
| Escribir (typing) | 3, 4 | alternan |
| Leer (reading) | 5, 6 | alternan |

Los frames 0 a 6 se reparten así: 0–2 caminar, 3–4 escribir, 5–6 leer.

## 3. Dónde colocar un personaje externo

- Carpeta de assets externos: la que se añade con **Settings → Add Asset Directory**.
- Dentro: `assets/characters/char_N.png`.
- El código acepta cualquier N. Los integrados son `char_0` a `char_5`. Los externos se **añaden después** de los integrados (`mergeCharacterSprites` concatena), así que empiezan en `char_6` o en el número que sigue al último.
- **Nota:** la guía `docs/external-assets.md` del repositorio solo documenta mobiliario. El soporte de personajes externos está en el código, no en la documentación.

## 4. Asignación de personaje a cada agente (CORREGIDO)

- El servidor asigna `palette` y `hueShift` al crear el agente (`pickDiversePalette` / `assignPaletteIfNeeded`).
- Elige **al azar** entre las paletas menos usadas. Los primeros N agentes reciben personajes distintos, pero **no hay orden fijo ni criterio por rol**.
- La paleta se guarda con el agente: mientras el agente exista conserva su personaje.
- No hay control en la interfaz para elegir personaje a mano.
- ERROR ANTERIOR: una versión previa de este documento decía que crear los agentes en un orden fijo asignaba cada personaje a cada rol. Eso es falso.

Opciones reales para que cada rol tenga su personaje:

1. **Re-sorteo manual (sin código):** crea el agente; si no es el personaje del rol, ciérralo y créalo de nuevo hasta que salga el correcto. Funciona, pero cuesta intentos.
2. **Plan B (ver `PLAN_B_personajes.md`):** modificar el código de la extensión para fijar la paleta por rol. Requiere Node y recompilar. No está probado.
3. **Reemplazar los 6 personajes integrados** por los de Ecomoda (si fueran solo 6 roles, siempre saldrían los de Ecomoda). Requiere recompilar. No está probado.

## 5. Color (hueShift)

- `hueShift` rota el matiz de todo el sprite (en grados).
- Sirve para diferenciar dos personajes que usen la misma hoja. No cambia la silueta ni la ropa por sí solo.

## 6. Cómo cambiar la ropa

Para que Betty, Nicolás, etc. tengan vestimenta propia hay que **pintar la hoja**:

1. Copiar `char_N.png` de un personaje integrado (`webview-ui/public/assets/characters/`).
2. Editarlo en un editor de pixel art (Aseprite, Piskel o similar) manteniendo 112 × 96 px.
3. Conservar la silueta y las posiciones de los frames. Solo cambiar colores o prendas.
4. Guardar en `<carpeta_externa>/assets/characters/char_6.png` y cargar la carpeta con Add Asset Directory.
5. Revisar en la oficina los tres estados (caminar, escribir, leer) y las tres direcciones.

## 7. Pendiente de verificar en tu computador

- Que la versión instalada de la extensión (VS Code 1.139.1, la que revisamos) muestre los personajes externos con el mismo formato que el código actual.
- Que los agentes conserven su personaje tras reiniciar VS Code.
