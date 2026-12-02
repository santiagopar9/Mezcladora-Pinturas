/*
 * test_fsm.cpp - Prueba en computador (sin ESP32) de la lógica de la FSM.
 *
 * Simula el tiempo en pasos de 1 ms y verifica, para los 10 colores:
 *   1. Los pulsos por canal coinciden con la tabla de recetas.
 *   2. El total es 20 pulsos (5.00 ml).
 *   3. Nunca hay dos dosificadores activos a la vez (cero solapamiento).
 *   4. El motor solo se activa DESPUÉS de dosificar y durante T_MEZCLA_MS.
 *   5. La alarma se activa al final y el sistema termina en S6.
 * Además prueba código inválido, RESET a mitad de dosificación, paro de
 * emergencia y que un segundo lote se comporta igual que el primero.
 *
 * Compilar y ejecutar (desde esta carpeta):
 *   g++ -std=c++17 -Wall -Wextra -o test_fsm test_fsm.cpp && ./test_fsm
 */
#include <cstdio>
#include <cstdint>
#include "../firmware/fsm_core.h"

using namespace ecomoda;

static int fallos = 0;

// Registra una verificación: si falla, la cuenta e imprime el motivo.
static void verificar(bool condicion, const char* mensaje, int codigo) {
    if (!condicion) {
        std::printf("  FALLO (codigo %d): %s\n", codigo, mensaje);
        fallos++;
    }
}

struct Resultado {
    int pulsos[3];          // Flancos de subida contados por canal
    bool solapamiento;      // true si hubo dos dosificadores a la vez
    bool motor_antes;       // true si el motor se activó mientras dosificaba
    uint32_t t_motor_ms;    // Tiempo total con motor encendido
    bool alarma;            // true si la alarma llegó a encenderse
    Estado final;           // Estado al terminar la simulación
};

// Ejecuta un lote completo para un código y devuelve las mediciones.
static Resultado simularLote(Fsm& fsm, uint8_t codigo, uint32_t t0, uint32_t duracion_ms) {
    Resultado r = {{0, 0, 0}, false, false, 0, false, Estado::S0_IDLE};
    bool previo[3] = {false, false, false};

    for (uint32_t dt = 0; dt < duracion_ms; dt++) {
        const uint32_t ahora = t0 + dt;
        Entradas e = {codigo, (dt == 1), false, false};  // START en el 2.º milisegundo
        fsm.paso(ahora, e);
        const Salidas s = fsm.salidas();

        const bool dos[3] = {s.dos_r, s.dos_g, s.dos_b};
        int activos = 0;
        for (int c = 0; c < 3; c++) {
            if (dos[c] && !previo[c]) r.pulsos[c]++;  // Flanco de subida = un pulso
            if (dos[c]) activos++;
            previo[c] = dos[c];
        }
        if (activos > 1) r.solapamiento = true;
        if (s.motor && activos > 0) r.motor_antes = true;
        if (s.motor) r.t_motor_ms++;
        if (s.alarma) r.alarma = true;
    }
    r.final = fsm.estado();
    return r;
}

int main() {
    const uint32_t DURACION = 60000;  // 60 s simulados por lote (sobra para el peor caso)

    std::printf("Codigo | R  G  B | Total | Solap | Motor(ms) | Alarma | Estado final\n");
    std::printf("-------+---------+-------+-------+-----------+--------+-------------\n");

    // --- Prueba 1: los 10 colores ---
    for (uint8_t cod = 1; cod <= NUM_COLORES; cod++) {
        Fsm fsm;
        Resultado r = simularLote(fsm, cod, 0, DURACION);
        const int total = r.pulsos[0] + r.pulsos[1] + r.pulsos[2];

        std::printf("  %2d   | %2d %2d %2d |  %2d   |  %s   |   %5u   |  %s   | S%d\n",
                    cod, r.pulsos[0], r.pulsos[1], r.pulsos[2], total,
                    r.solapamiento ? "SI" : "no", (unsigned)r.t_motor_ms,
                    r.alarma ? "si" : "NO", (int)r.final);

        for (int c = 0; c < 3; c++) {
            verificar(r.pulsos[c] == RECETAS[cod][c], "pulsos del canal distintos a la receta", cod);
        }
        verificar(total == PULSOS_POR_LOTE, "el total no es 20 pulsos", cod);
        verificar(!r.solapamiento, "dos dosificadores activos a la vez", cod);
        verificar(!r.motor_antes, "el motor se activo durante la dosificacion", cod);
        verificar(r.t_motor_ms == T_MEZCLA_MS, "el motor no estuvo encendido T_MEZCLA_MS", cod);
        verificar(r.alarma, "la alarma no se activo", cod);
        verificar(r.final == Estado::S6_DONE, "no termino en S6", cod);
    }

    // --- Prueba 2: códigos inválidos no arrancan ---
    const uint8_t invalidos[] = {0, 11, 15};
    for (uint8_t cod : invalidos) {
        Fsm fsm;
        Resultado r = simularLote(fsm, cod, 0, 2000);
        const int total = r.pulsos[0] + r.pulsos[1] + r.pulsos[2];
        verificar(total == 0 && r.final == Estado::S0_IDLE, "un codigo invalido arranco el proceso", cod);
    }
    std::printf("Codigos invalidos (0, 11, 15): no arrancan.\n");

    // --- Prueba 3: RESET a mitad de dosificación apaga todo y vuelve a S0 ---
    {
        Fsm fsm;
        for (uint32_t t = 0; t < 700; t++) {
            Entradas e = {4, t == 1, false, false};
            fsm.paso(t, e);
        }
        const bool estaba_dosificando = fsm.salidas().dos_r || fsm.salidas().dos_g || fsm.salidas().dos_b ||
                                        fsm.estado() == Estado::S2_DOSE_R;
        Entradas reset = {4, false, true, false};
        fsm.paso(700, reset);
        const Salidas s = fsm.salidas();
        verificar(estaba_dosificando, "la prueba de RESET no llego a dosificar", 4);
        verificar(!s.dos_r && !s.dos_g && !s.dos_b && !s.motor && !s.alarma, "RESET no apago las salidas", 4);
        verificar(fsm.estado() == Estado::S0_IDLE, "RESET no volvio a S0", 4);
        std::printf("RESET a mitad de dosificacion: salidas apagadas y estado S0.\n");
    }

    // --- Prueba 4: paro de emergencia lleva a S7 con todo apagado ---
    {
        Fsm fsm;
        for (uint32_t t = 0; t < 700; t++) {
            Entradas e = {7, t == 1, false, false};
            fsm.paso(t, e);
        }
        Entradas paro = {7, false, false, true};
        fsm.paso(700, paro);
        const Salidas s = fsm.salidas();
        verificar(fsm.estado() == Estado::S7_ERROR, "el paro no llevo a S7", 7);
        verificar(!s.dos_r && !s.dos_g && !s.dos_b && !s.motor && !s.alarma, "el paro no apago las salidas", 7);
        std::printf("Paro de emergencia: estado S7 y salidas apagadas.\n");
    }

    // --- Prueba 5: un segundo lote tras RESET repite el comportamiento ---
    {
        Fsm fsm;
        Resultado a = simularLote(fsm, 10, 0, DURACION);
        Entradas reset = {10, false, true, false};
        fsm.paso(DURACION, reset);
        Resultado b = simularLote(fsm, 10, DURACION + 10, DURACION);
        for (int c = 0; c < 3; c++) {
            verificar(a.pulsos[c] == b.pulsos[c], "el segundo lote difiere del primero", 10);
        }
        std::printf("Segundo lote tras RESET (codigo 10): %d/%d/%d pulsos, igual al primero.\n",
                    b.pulsos[0], b.pulsos[1], b.pulsos[2]);
    }

    // --- Prueba 6 (nueva): PARO mantenido no permite un nuevo START ---
    {
        Fsm fsm;
        // START con PARO activo en reposo: no debe arrancar.
        Entradas e1 = {4, true, false, true};
        fsm.paso(0, e1);
        verificar(fsm.estado() == Estado::S0_IDLE, "START con PARO activo arranco el proceso", 4);
        // Lote en curso, PARO -> S7, RESET con PARO aun presionado -> S0, START ignorado.
        Fsm f2;
        f2.paso(0, Entradas{4, false, false, false});
        f2.paso(1, Entradas{4, true, false, false});
        f2.paso(2, Entradas{4, false, false, false});
        f2.paso(3, Entradas{4, false, false, true});
        verificar(f2.estado() == Estado::S7_ERROR, "el paro no llevo a S7 (prueba 6)", 4);
        f2.paso(4, Entradas{4, false, true, true});
        verificar(f2.estado() == Estado::S0_IDLE, "RESET no volvio a S0 (prueba 6)", 4);
        f2.paso(5, Entradas{4, true, false, true});
        verificar(f2.estado() == Estado::S0_IDLE, "START con PARO mantenido arranco tras RESET", 4);
        // Al soltar PARO, un START nuevo si arranca.
        f2.paso(6, Entradas{4, true, false, false});
        verificar(f2.estado() == Estado::S1_DECODE_LOAD, "START sin PARO no arranco", 4);
        std::printf("PARO mantenido: no arranca; al soltarlo, START funciona.\n");
    }

    // --- Prueba 7 (nueva): modo de calibracion ---
    {
        // Parametros fuera de rango se rechazan y no activan salidas.
        Calibracion c;
        verificar(!c.iniciar(3, 10, 100, 100, 0), "calibracion acepto canal 3", 0);
        verificar(!c.iniciar(0, 0, 100, 100, 0), "calibracion acepto n=0", 0);
        verificar(!c.iniciar(0, CAL_N_MAX + 1, 100, 100, 0), "calibracion acepto n > maximo", 0);
        verificar(!c.iniciar(0, 5, CAL_T_MIN_MS - 1, 100, 0), "calibracion acepto T_ON bajo", 0);
        verificar(!c.iniciar(0, 5, 100, CAL_T_MAX_MS + 1, 0), "calibracion acepto T_OFF alto", 0);
        verificar(!c.activa(), "calibracion quedo activa tras parametros invalidos", 0);

        // Corrida valida en canal G: 8 pulsos, T_ON=120, T_OFF=80, anchos y periodo exactos.
        const uint32_t TON = 120, TOFF = 80;
        verificar(c.iniciar(1, 8, TON, TOFF, 0), "calibracion rechazo parametros validos", 0);
        int pulsos = 0;
        bool previo = false, otros = false;
        uint32_t t_sube = 0, ancho_malo = 0, periodo_malo = 0, ult_sube = 0;
        for (uint32_t t = 0; t < 3000; t++) {
            c.paso(t, false, false);
            const Salidas s = c.salidas();
            if (s.dos_r || s.dos_b || s.motor || s.alarma) otros = true;
            if (s.dos_g && !previo) {
                if (pulsos > 0 && (t - ult_sube) != TON + TOFF) periodo_malo++;
                ult_sube = t; t_sube = t; pulsos++;
            }
            if (!s.dos_g && previo && (t - t_sube) != TON) ancho_malo++;
            previo = s.dos_g;
        }
        verificar(pulsos == 8, "calibracion no genero 8 pulsos", 0);
        verificar(ancho_malo == 0, "ancho de pulso de calibracion distinto de T_ON", 0);
        verificar(periodo_malo == 0, "periodo de calibracion distinto de T_ON+T_OFF", 0);
        verificar(!otros, "calibracion activo otra salida distinta del canal elegido", 0);
        verificar(!c.activa(), "calibracion no termino sola", 0);

        // PARO aborta a mitad de pulso y apaga la salida en el mismo paso.
        verificar(c.iniciar(0, 50, 300, 200, 10000), "calibracion rechazo segunda corrida", 0);
        c.paso(10100, false, false);
        verificar(c.salidas().dos_r, "calibracion R no estaba encendida antes del PARO", 0);
        c.paso(10150, true, false);
        verificar(!c.activa() && !c.salidas().dos_r, "PARO no aborto la calibracion", 0);
        std::printf("Calibracion: rangos, 8 pulsos exactos en G, aborto por PARO.\n");
    }

    // --- Prueba 8 (nueva): los tiempos por canal por defecto igualan a los globales ---
    for (int c = 0; c < 3; c++) {
        verificar(T_ON_CANAL_MS[c] == T_ON_MS && T_OFF_CANAL_MS[c] == T_OFF_MS,
                  "tiempo por canal distinto al global por defecto", c);
    }

    if (fallos == 0) {
        std::printf("\nRESULTADO: todas las verificaciones pasaron.\n");
        return 0;
    }
    std::printf("\nRESULTADO: %d verificacion(es) fallaron.\n", fallos);
    return 1;
}
