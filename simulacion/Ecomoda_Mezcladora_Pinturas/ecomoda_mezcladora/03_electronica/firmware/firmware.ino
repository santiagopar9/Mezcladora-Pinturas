/*
 * firmware.ino - Sistema digital de mezcla de pinturas (pepitas RGB), ESP32.
 * Práctica 6, Digitales y Laboratorio, UMNG.
 *
 * Este archivo solo conecta el ESP32 con la lógica de fsm_core.h:
 *   - lee código (4 bits), START, RESET y PARO,
 *   - llama a la FSM en cada vuelta del loop,
 *   - escribe las salidas (3 dosificadores, motor y alarma),
 *   - ofrece un modo de calibración por puerto serie (ver más abajo).
 *
 * ESTADO: la lógica de fsm_core.h está probada en computador
 * (03_electronica/test_host). Este sketch NO se compiló con el toolchain del
 * ESP32 ni se probó en placa: hay que compilarlo y probarlo en la placa real.
 *
 * PINES: propuesta, SIN VERIFICAR contra la placa real de Santiago.
 * Se evitan GPIO 6-11 (flash), 34-39 (solo entrada) y los de arranque
 * (0, 2, 12, 15). Ver entregables/fase3/esquematico_y_firmware.md.
 *
 * MODO DE CALIBRACIÓN (puerto serie 115200, fin de línea LF o CR+LF):
 *   CAL <R|G|B> <n> <t_on_ms> <t_off_ms>   ejemplo: CAL G 20 300 200
 *   CAL STOP                               aborta
 * Solo se acepta con la FSM en reposo (S0) y PARO suelto. Genera n pulsos en
 * un canal sin usar la receta. Solo ORDENA pulsos: el volumen entregado se
 * mide con probeta o balanza, no lo informa el firmware. PARO y RESET abortan.
 */
#include "fsm_core.h"

using namespace ecomoda;

// ----- Pines de ENTRADA (con resistencia pull-up interna: activo en BAJO) --
// Código de color: interruptor DIP de 4 bits (bit 0 = menos significativo).
// AVISO: en módulos ESP32-WROVER (con PSRAM) GPIO16 y GPIO17 están ocupados;
// si la placa es WROVER, mover PIN_CODIGO[0] y [1] a otros GPIO libres.
constexpr uint8_t PIN_CODIGO[4] = {16, 17, 18, 19};
constexpr uint8_t PIN_START = 21;   // Pulsador START
constexpr uint8_t PIN_RESET = 22;   // Pulsador RESET
constexpr uint8_t PIN_PARO  = 23;   // Pulsador de paro de emergencia

// ----- Pines de SALIDA (hacia optoacopladores / drivers de potencia) -------
constexpr uint8_t PIN_DOS_R  = 25;  // Dosificador rojo
constexpr uint8_t PIN_DOS_G  = 26;  // Dosificador verde
constexpr uint8_t PIN_DOS_B  = 27;  // Dosificador azul
constexpr uint8_t PIN_MOTOR  = 32;  // Motor DC de agitación
constexpr uint8_t PIN_ALARMA = 33;  // LED de fin de proceso

// Tiempo mínimo estable de un botón para aceptarlo (antirrebote).
constexpr uint32_t T_ANTIRREBOTE_MS = 30;

// Botón con antirrebote simple: solo cambia de estado si la lectura se
// mantiene igual durante T_ANTIRREBOTE_MS. La lógica va DENTRO de la estructura
// (método) para que el generador automático de prototipos de Arduino no tenga
// que declarar funciones libres que reciban este tipo.
struct Boton {
    uint8_t  pin;
    bool     estable;      // Último estado aceptado (true = presionado)
    bool     lectura;      // Última lectura cruda
    uint32_t t_cambio;     // Momento del último cambio de la lectura cruda

    // Lectura cruda: activo en bajo (pulsador a GND, pull-up interna).
    bool cruda() const { return digitalRead(pin) == LOW; }

    // Toma el estado actual como ya estable (se usa una vez en setup()).
    void inicializar(uint32_t ahora) {
        lectura  = cruda();
        estable  = lectura;
        t_cambio = ahora;
    }

    // Actualiza y devuelve el estado estable (true = presionado).
    bool actualizar(uint32_t ahora) {
        const bool c = cruda();
        if (c != lectura) {
            lectura  = c;
            t_cambio = ahora;         // La lectura cambió: reinicia el conteo
        }
        if ((uint32_t)(ahora - t_cambio) >= T_ANTIRREBOTE_MS) {
            estable = lectura;        // Se mantuvo estable: se acepta
        }
        return estable;
    }
};

Boton btnStart = {PIN_START, false, false, 0};
Boton btnReset = {PIN_RESET, false, false, 0};
Boton btnParo  = {PIN_PARO,  false, false, 0};

Fsm fsm;                   // Máquina de estados de producción
Calibracion cal;           // Modo de calibración (independiente de la FSM)
bool startPrevio = false;  // Para detectar el flanco (una sola pulsación = un START)
Estado estadoPrevio = Estado::S0_IDLE;

// Buffer de línea para los comandos por puerto serie.
char lineaSerie[40];
uint8_t nLinea = 0;

// Lee los 4 bits del interruptor DIP y arma el código (0..15).
uint8_t leerCodigo() {
    uint8_t codigo = 0;
    for (uint8_t i = 0; i < 4; i++) {
        if (digitalRead(PIN_CODIGO[i]) == LOW) {   // Interruptor cerrado = bit en 1
            codigo |= (1 << i);
        }
    }
    return codigo;
}

// Interpreta una línea completa del puerto serie. 'paro' es el nivel
// estable actual de PARO. No bloquea.
void procesarComando(const char* linea, bool paro, uint32_t ahora) {
    if (strncmp(linea, "CAL STOP", 8) == 0) {
        cal.detener();
        Serial.println("CAL: detenida.");
        return;
    }
    char canalCh = 0;
    unsigned long n = 0, tOn = 0, tOff = 0;
    if (sscanf(linea, "CAL %c %lu %lu %lu", &canalCh, &n, &tOn, &tOff) != 4) {
        Serial.println("Uso: CAL <R|G|B> <n> <t_on_ms> <t_off_ms>  |  CAL STOP");
        return;
    }
    // Solo con la FSM en reposo, sin calibración en curso y PARO suelto.
    if (fsm.estado() != Estado::S0_IDLE || cal.activa() || paro) {
        Serial.println("CAL rechazada: requiere S0, sin calibracion activa y PARO suelto.");
        return;
    }
    int canal = -1;
    if (canalCh == 'R' || canalCh == 'r') canal = 0;
    if (canalCh == 'G' || canalCh == 'g') canal = 1;
    if (canalCh == 'B' || canalCh == 'b') canal = 2;
    if (canal < 0 || !cal.iniciar((uint8_t)canal, n, tOn, tOff, ahora)) {
        Serial.println("CAL rechazada: parametros fuera de rango (ver fsm_core.h).");
        return;
    }
    Serial.print("CAL: inicia canal "); Serial.print(canalCh);
    Serial.print(" n="); Serial.print(n);
    Serial.print(" T_ON="); Serial.print(tOn);
    Serial.print(" T_OFF="); Serial.println(tOff);
}

// Acumula caracteres del puerto serie sin bloquear y procesa al fin de línea.
void leerSerie(bool paro, uint32_t ahora) {
    while (Serial.available() > 0) {
        const char ch = (char)Serial.read();
        if (ch == '\n' || ch == '\r') {
            if (nLinea > 0) {
                lineaSerie[nLinea] = '\0';
                procesarComando(lineaSerie, paro, ahora);
                nLinea = 0;
            }
        } else if (nLinea < sizeof(lineaSerie) - 1) {
            lineaSerie[nLinea++] = ch;
        } else {
            nLinea = 0;   // Línea demasiado larga: se descarta
        }
    }
}

void setup() {
    Serial.begin(115200);

    // Entradas con pull-up interna.
    for (uint8_t i = 0; i < 4; i++) pinMode(PIN_CODIGO[i], INPUT_PULLUP);
    pinMode(PIN_START, INPUT_PULLUP);
    pinMode(PIN_RESET, INPUT_PULLUP);
    pinMode(PIN_PARO,  INPUT_PULLUP);

    // Salidas: se configuran y se ponen en LOW de inmediato. (Antes se hacía
    // digitalWrite sobre un pin aún no configurado como salida; en el núcleo
    // Arduino-ESP32 eso puede activar resistencias de pull y no es fiable.)
    // Mientras el pin es de alta impedancia (arranque), la resistencia de
    // pull-down del circuito mantiene apagado el optoacoplador.
    const uint8_t salidas[] = {PIN_DOS_R, PIN_DOS_G, PIN_DOS_B, PIN_MOTOR, PIN_ALARMA};
    for (uint8_t pin : salidas) {
        pinMode(pin, OUTPUT);
        digitalWrite(pin, LOW);
    }

    // Se toma como estable lo que haya en los pulsadores al encender. Así un
    // START mantenido al arrancar NO se interpreta como una pulsación nueva
    // (antes podía iniciar un lote solo con encender el equipo).
    const uint32_t ahora = millis();
    btnStart.inicializar(ahora);
    btnReset.inicializar(ahora);
    btnParo.inicializar(ahora);
    startPrevio = btnStart.estable;

    Serial.println("Ecomoda: sistema listo (S0 IDLE). Calibracion: CAL R|G|B n t_on t_off");
}

void loop() {
    const uint32_t ahora = millis();

    // 1) Leer entradas.
    const bool start = btnStart.actualizar(ahora);
    const bool reset = btnReset.actualizar(ahora);
    const bool paro  = btnParo.actualizar(ahora);

    leerSerie(paro, ahora);

    Entradas ent;
    ent.codigo = leerCodigo();
    // Solo el flanco de subida; se enmascara durante una calibración.
    ent.start  = (start && !startPrevio) && !cal.activa();
    ent.reset  = reset;
    ent.paro   = paro;

    // Aviso útil: START ignorado porque PARO está activo (lo decide la FSM).
    if (start && !startPrevio && paro) {
        Serial.println("START ignorado: PARO activo.");
    }
    startPrevio = start;

    // 2) Avanzar la FSM y la calibración (PARO/RESET abortan ambas).
    fsm.paso(ahora, ent);
    cal.paso(ahora, paro, reset);

    // 3) Escribir las salidas. Durante la calibración la FSM está en S0 (todo
    // apagado) y mandan las salidas de la calibración; si no, las de la FSM.
    const Salidas s = cal.activa() ? cal.salidas() : fsm.salidas();
    digitalWrite(PIN_DOS_R,  s.dos_r  ? HIGH : LOW);
    digitalWrite(PIN_DOS_G,  s.dos_g  ? HIGH : LOW);
    digitalWrite(PIN_DOS_B,  s.dos_b  ? HIGH : LOW);
    digitalWrite(PIN_MOTOR,  s.motor  ? HIGH : LOW);
    digitalWrite(PIN_ALARMA, s.alarma ? HIGH : LOW);

    // 4) Informar por el puerto serie solo cuando cambia el estado.
    const Estado actual = fsm.estado();
    if (actual != estadoPrevio) {
        Serial.print("Estado: S");
        Serial.println(static_cast<uint8_t>(actual));
        estadoPrevio = actual;
    }
}
