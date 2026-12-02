# Instalación (borrador)

1. Descomprime el paquete en Documentos: quedan `ecomoda_personajes/` y `ecomoda_mezcladora/`.
2. Instala la extensión "Pixel Agents" (autor pablodelucca) desde el Marketplace de VS Code.
3. En Pixel Agents: Settings -> Add Asset Directory -> elige `Documentos\ecomoda_personajes`.
4. Verifica que aparezcan 7 personajes nuevos (char_6 a char_12: Betty, Armando, Hugo, Marcela, Freddy, Nicolás, Mario).
5. Abre `ecomoda_mezcladora` como carpeta en VS Code. Crea un área por carpeta (ver `specs/01_ESTRUCTURA_OFICINA.md`).
6. Lee `specs/PLAN_B_personajes.md`: el personaje por rol NO se asigna automáticamente.

Verifica en tu PC: Node.js, npm y Claude Code instalados (no se pudieron comprobar desde aquí).

Pruebas de la FSM en computador:
`g++ -std=c++17 -Wall -Wextra -o test_fsm test_fsm.cpp && ./test_fsm` (desde `03_electronica/test_host`).
