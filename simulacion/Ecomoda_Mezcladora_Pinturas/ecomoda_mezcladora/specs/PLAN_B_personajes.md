# Plan B: fijar el personaje de cada rol (NO PROBADO)

Problema: Pixel Agents elige el personaje al azar entre los menos usados. No se puede escoger desde la interfaz.

## Opción 1 - Re-sorteo manual (recomendada para empezar)
1. Crea el agente del rol.
2. Mira qué personaje salió.
3. Si no es el de su rol, ciérralo y créalo otra vez.
Con 6 roles y personajes externos adicionales, puede tomar varios intentos por rol.

## Opción 2 - Parche del código (requiere Node y recompilar)
Idea: en `assignPaletteIfNeeded`, si el agente tiene un `directoryName` (el nombre de la carpeta del rol, solo disponible en un espacio de trabajo multi-carpeta), usar una tabla fija carpeta -> índice de paleta, en lugar de `pickDiversePalette`.

Pasos generales (no verificados en tu equipo):
1. Clonar el repositorio pablodelucca/pixel-agents.
2. Editar la función de asignación de paleta.
3. `npm install` y compilar la extensión.
4. Instalar el .vsix resultante.

Riesgos: la estructura del código puede cambiar entre versiones; hay que probarlo antes de depender de él.

## Opción 3 - Reemplazar los personajes integrados
Sustituir `char_0` a `char_5` por los de Ecomoda y recompilar. Mismo costo que la opción 2.

## Pendiente
Decidir cuál usar después de ver cómo se comporta el re-sorteo con tu instalación real.
