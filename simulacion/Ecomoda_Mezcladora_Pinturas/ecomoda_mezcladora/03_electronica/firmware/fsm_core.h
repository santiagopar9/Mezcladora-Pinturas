/*
 * fsm_core.h - Lógica pura de la máquina de estados (FSM) del sistema de mezcla.
 *
 * Esta parte NO usa funciones de Arduino (millis, digitalWrite, etc.).
 * Recibe el tiempo y las entradas como parámetros y devuelve las salidas.
 * Por eso se puede probar en un computador normal (ver test_host/test_fsm.cpp)
 * y usar igual en el ESP32 (ver firmware.ino).
 *
 * Modelo: Moore. Las salidas dependen del estado (y de la fase del pulso,
 * que equivale a dividir cada estado de dosificación en "pulso encendido" y
 * "pausa"). Solo un dosificador puede estar activo a la vez: se garantiza
 * porque las salidas se derivan de UN solo estado, nunca de varios a la vez.
 *
 * VALORES PENDIENTES DE CALIBRACIÓN: T_ON_MS y T_OFF_MS. Son marcadores para
 * que compile y se pruebe. Se deben reemplazar con mediciones reales
 * (pulsos -> ml) hechas con probeta o balanza sobre las pepitas.
 */
#pragma once
#include <stdint.h>

namespace ecomoda {

// ----- Parámetros del sistema -------------------------------------------
constexpr uint8_t  NUM_COLORES      = 10;    // Códigos 1 a 10 (guía práctica 6)
constexpr uint8_t  PULSOS_POR_LOTE  = 20;    // 20 pulsos x 0.25 ml = 5.00 ml
constexpr uint32_t T_ON_MS          = 300;   // PENDIENTE DE CALIBRACIÓN: dosificador abierto
constexpr uint32_t T_OFF_MS         = 200;   // PENDIENTE DE CALIBRACIÓN: pausa entre pulsos
constexpr uint32_t T_MEZCLA_MS      = 5000;  // Agitación del motor DC

// Tiempos por canal (índice 0=R, 1=G, 2=B). Por defecto valen igual que los
// globales, así el comportamiento no cambia. Tras calibrar, se edita cada
// canal por separado. TODOS siguen PENDIENTES DE CALIBRACIÓN.
constexpr uint32_t T_ON_CANAL_MS[3]  = {T_ON_MS,  T_ON_MS,  T_ON_MS};
constexpr uint32_t T_OFF_CANAL_MS[3] = {T_OFF_MS, T_OFF_MS, T_OFF_MS};

// Límites del modo de calibración (protegen el actuador de órdenes absurdas
// por puerto serie; son valores de diseño, no vienen de una hoja de datos).
constexpr uint16_t CAL_N_MAX     = 100;
constexpr uint32_t CAL_T_MIN_MS  = 10;
constexpr uint32_t CAL_T_MAX_MS  = 5000;

// ----- Tabla de recetas en pulsos enteros (1 pulso = 0.25 ml) ------------
// Fila = código de color (0 sin uso). Columnas: R, G, B.
// Cada fila suma 20 pulsos = 5.00 ml.
constexpr uint8_t RECETAS[NUM_COLORES + 1][3] = {
    {0, 0, 0},    // 0  (sin uso)
    {20, 0, 0},   // 1  Rojo
    {0, 20, 0},   // 2  Verde
    {0, 0, 20},   // 3  Azul
    {10, 10, 0},  // 4  Amarillo
    {0, 10, 10},  // 5  Cian
    {10, 0, 10},  // 6  Magenta
    {15, 5, 0},   // 7  Naranja
    {5, 0, 15},   // 8  Morado
    {5, 15, 0},   // 9  Verde claro
    {7, 7, 6},    // 10 Gris (1.75 + 1.75 + 1.50 ml)
};

// ----- Estados ------------------------------------------------------------
enum class Estado : uint8_t {
    S0_IDLE = 0,      // Reposo: espera código válido + START
    S1_DECODE_LOAD,   // Decodifica el código y carga los contadores
    S2_DOSE_R,        // Dosifica rojo
    S3_DOSE_G,        // Dosifica verde
    S4_DOSE_B,        // Dosifica azul
    S5_MIX,           // Motor DC agita
    S6_DONE,          // Alarma visual hasta RESET
    S7_ERROR          // Paro de emergencia: todo apagado hasta RESET
};

// Fase de un pulso dentro de un estado de dosificación.
enum class FasePulso : uint8_t { ENCENDIDO = 0, PAUSA };

// ----- Entradas y salidas -------------------------------------------------
struct Entradas {
    uint8_t codigo;   // 0..15 (solo 1..10 son válidos)
    bool    start;    // Evento de START (un solo ciclo por pulsación)
    bool    reset;    // Nivel de RESET
    bool    paro;     // Paro de emergencia
};

struct Salidas {
    bool dos_r;
    bool dos_g;
    bool dos_b;
    bool motor;
    bool alarma;
};

// ----- Máquina de estados -------------------------------------------------
class Fsm {
public:
    Fsm() { reiniciar(0); }

    // Avanza un paso. 'ahora_ms' es el tiempo actual en milisegundos.
    void paso(uint32_t ahora_ms, const Entradas& ent) {
        // RESET tiene prioridad sobre todo: vuelve a reposo y apaga salidas.
        if (ent.reset) {
            reiniciar(ahora_ms);
            return;
        }

        // Paro de emergencia: desde cualquier estado activo pasa a S7.
        if (ent.paro && estado_ != Estado::S0_IDLE && estado_ != Estado::S6_DONE) {
            estado_ = Estado::S7_ERROR;
            return;
        }

        switch (estado_) {
        case Estado::S0_IDLE:
            // Solo arranca con código válido (1..10), evento START y PARO
            // NO activo: con el paro mantenido no se permite un nuevo lote.
            if (ent.start && !ent.paro && ent.codigo >= 1 && ent.codigo <= NUM_COLORES) {
                codigo_ = ent.codigo;
                estado_ = Estado::S1_DECODE_LOAD;
            }
            break;

        case Estado::S1_DECODE_LOAD:
            // Carga los contadores de pulsos desde la tabla de recetas.
            for (uint8_t c = 0; c < 3; c++) {
                pulsos_[c] = RECETAS[codigo_][c];
            }
            irAlSiguienteCanal(0, ahora_ms);
            break;

        case Estado::S2_DOSE_R:
        case Estado::S3_DOSE_G:
        case Estado::S4_DOSE_B:
            avanzarDosificacion(ahora_ms);
            break;

        case Estado::S5_MIX:
            // El motor trabaja T_MEZCLA_MS y luego pasa a S6.
            if ((uint32_t)(ahora_ms - t_ref_) >= T_MEZCLA_MS) {
                estado_ = Estado::S6_DONE;
            }
            break;

        case Estado::S6_DONE:
        case Estado::S7_ERROR:
            // Permanecen hasta que llegue RESET (se atiende arriba).
            break;
        }
    }

    // Salidas actuales (Moore: dependen del estado y de la fase del pulso).
    Salidas salidas() const {
        Salidas s = {false, false, false, false, false};
        const bool pulso_on = (fase_ == FasePulso::ENCENDIDO);
        switch (estado_) {
        case Estado::S2_DOSE_R: s.dos_r = pulso_on; break;
        case Estado::S3_DOSE_G: s.dos_g = pulso_on; break;
        case Estado::S4_DOSE_B: s.dos_b = pulso_on; break;
        case Estado::S5_MIX:    s.motor = true;     break;
        case Estado::S6_DONE:   s.alarma = true;    break;
        default: break;  // S0, S1 y S7: todo apagado
        }
        return s;
    }

    Estado estado() const { return estado_; }

private:
    Estado    estado_;
    FasePulso fase_;
    uint8_t   codigo_;
    uint8_t   pulsos_[3];   // Pulsos restantes por canal (R, G, B)
    uint32_t  t_ref_;       // Marca de tiempo de la fase actual

    void reiniciar(uint32_t ahora_ms) {
        estado_ = Estado::S0_IDLE;
        fase_   = FasePulso::PAUSA;
        codigo_ = 0;
        for (uint8_t c = 0; c < 3; c++) pulsos_[c] = 0;
        t_ref_  = ahora_ms;
    }

    // Busca desde el canal 'desde' el primero con pulsos pendientes.
    // Si no queda ninguno, pasa a mezclar (S5). Los canales en 0 se saltan.
    void irAlSiguienteCanal(uint8_t desde, uint32_t ahora_ms) {
        for (uint8_t c = desde; c < 3; c++) {
            if (pulsos_[c] > 0) {
                estado_ = static_cast<Estado>(static_cast<uint8_t>(Estado::S2_DOSE_R) + c);
                fase_   = FasePulso::ENCENDIDO;  // El primer pulso arranca al entrar
                t_ref_  = ahora_ms;
                return;
            }
        }
        estado_ = Estado::S5_MIX;
        fase_   = FasePulso::PAUSA;
        t_ref_  = ahora_ms;
    }

    // Maneja el ciclo pulso/pausa del canal activo.
    void avanzarDosificacion(uint32_t ahora_ms) {
        const uint8_t canal = static_cast<uint8_t>(estado_) -
                              static_cast<uint8_t>(Estado::S2_DOSE_R);
        const uint32_t transcurrido = (uint32_t)(ahora_ms - t_ref_);

        if (fase_ == FasePulso::ENCENDIDO) {
            // Terminó el pulso: se cuenta y se pasa a la pausa.
            if (transcurrido >= T_ON_CANAL_MS[canal]) {
                pulsos_[canal]--;
                fase_  = FasePulso::PAUSA;
                t_ref_ = ahora_ms;
            }
        } else {
            // Terminó la pausa: o se acabaron los pulsos de este canal
            // (pasa al siguiente) o arranca otro pulso.
            if (transcurrido >= T_OFF_CANAL_MS[canal]) {
                if (pulsos_[canal] == 0) {
                    irAlSiguienteCanal(canal + 1, ahora_ms);
                } else {
                    fase_  = FasePulso::ENCENDIDO;
                    t_ref_ = ahora_ms;
                }
            }
        }
    }
};

// ----- Modo de calibración (independiente de la FSM de producción) ----------
// Genera N pulsos en UN canal con T_ON y T_OFF elegidos, sin pasar por la
// receta. Sirve para medir volumen por pulso con probeta/balanza. Solo ordena
// pulsos: no mide lo que entrega el actuador. PARO o RESET lo abortan.
class Calibracion {
public:
    Calibracion() { detener(); }

    // Devuelve false (y no arranca) si algún parámetro está fuera de rango.
    // canal: 0=R, 1=G, 2=B.
    bool iniciar(uint8_t canal, uint32_t n, uint32_t t_on, uint32_t t_off,
                 uint32_t ahora_ms) {
        if (canal > 2) return false;
        if (n < 1 || n > CAL_N_MAX) return false;
        if (t_on  < CAL_T_MIN_MS || t_on  > CAL_T_MAX_MS) return false;
        if (t_off < CAL_T_MIN_MS || t_off > CAL_T_MAX_MS) return false;
        activa_ = true;
        canal_ = canal;
        restantes_ = static_cast<uint16_t>(n);
        t_on_ = t_on;
        t_off_ = t_off;
        fase_ = FasePulso::ENCENDIDO;   // El primer pulso arranca al iniciar
        t_ref_ = ahora_ms;
        return true;
    }

    void detener() {
        activa_ = false;
        canal_ = 0;
        restantes_ = 0;
        t_on_ = 0;
        t_off_ = 0;
        fase_ = FasePulso::PAUSA;
        t_ref_ = 0;
    }

    // Avanza un paso. Misma convención que Fsm: sin retardos bloqueantes.
    void paso(uint32_t ahora_ms, bool paro, bool reset) {
        if (!activa_) return;
        if (paro || reset) { detener(); return; }   // Aborta de inmediato
        const uint32_t transcurrido = (uint32_t)(ahora_ms - t_ref_);
        if (fase_ == FasePulso::ENCENDIDO) {
            if (transcurrido >= t_on_) {
                restantes_--;                        // Pulso completado
                fase_ = FasePulso::PAUSA;
                t_ref_ = ahora_ms;
            }
        } else if (transcurrido >= t_off_) {         // Se espera también la última pausa
            if (restantes_ == 0) {
                detener();
            } else {
                fase_ = FasePulso::ENCENDIDO;
                t_ref_ = ahora_ms;
            }
        }
    }

    Salidas salidas() const {
        Salidas s = {false, false, false, false, false};
        if (activa_ && fase_ == FasePulso::ENCENDIDO) {
            s.dos_r = (canal_ == 0);
            s.dos_g = (canal_ == 1);
            s.dos_b = (canal_ == 2);
        }
        return s;
    }

    bool     activa() const     { return activa_; }
    uint16_t restantes() const  { return restantes_; }

private:
    bool      activa_;
    uint8_t   canal_;
    uint16_t  restantes_;   // Pulsos que faltan por completar
    uint32_t  t_on_;
    uint32_t  t_off_;
    FasePulso fase_;
    uint32_t  t_ref_;
};

}  // namespace ecomoda
