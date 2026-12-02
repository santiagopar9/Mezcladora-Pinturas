/*
 * sim_tiempos.cpp - Vuelca los cambios de estado y de salidas de la FSM real
 * (fsm_core.h, SIN modificarla) para cada código 1..10, con paso de 1 ms.
 * Salida CSV por línea: codigo,t_ms,estado,dos_r,dos_g,dos_b,motor,alarma
 * Solo se imprime una línea cuando cambia el estado o alguna salida.
 * Es SIMULACION en computador: no es una medición sobre hardware.
 */
#include <cstdio>
#include <cstdint>
#include "../../03_electronica/firmware/fsm_core.h"
using namespace ecomoda;

int main() {
    const uint32_t DURACION_MS = 20000;               // sobra para 15 s + arranque
    std::printf("codigo,t_ms,estado,dos_r,dos_g,dos_b,motor,alarma\n");
    for (uint8_t cod = 1; cod <= NUM_COLORES; cod++) {
        Fsm fsm;
        int ult_estado = -1; int ult[5] = {-1, -1, -1, -1, -1};
        for (uint32_t t = 0; t < DURACION_MS; t++) {
            Entradas e = {cod, t == 1, false, false}; // START (flanco) en t = 1 ms
            fsm.paso(t, e);
            Salidas s = fsm.salidas();
            int cur[5] = {s.dos_r, s.dos_g, s.dos_b, s.motor, s.alarma};
            int est = (int)fsm.estado();
            bool cambio = (est != ult_estado);
            for (int i = 0; i < 5; i++) if (cur[i] != ult[i]) cambio = true;
            if (cambio) {
                std::printf("%d,%u,%d,%d,%d,%d,%d,%d\n", cod, (unsigned)t, est,
                            cur[0], cur[1], cur[2], cur[3], cur[4]);
                ult_estado = est;
                for (int i = 0; i < 5; i++) ult[i] = cur[i];
            }
        }
    }
    return 0;
}
