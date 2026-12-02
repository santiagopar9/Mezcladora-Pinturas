//codigo mezcladora de pintura
//santiagopar9

#include <Arduino.h>
#include <BluetoothSerial.h>

BluetoothSerial SerialBT;

// Pines de los registros 74HC595 (Motores paso a paso R, G, B)
const uint8_t DATA_595 = 23;
const uint8_t CLOCK_595 = 18;
const uint8_t LATCH_595 = 19;

// Pines del Driver L293D (Motor DC Mezclador a voltaje normal)
const uint8_t PIN_DC_ENABLE = 25; // Pin 1 del L293D (1,2EN)
const uint8_t PIN_DC_IN1 = 26;    // Pin 2 del L293D (1A)
const uint8_t PIN_DC_IN2 = 27;    // Pin 7 del L293D (2A)

// Pines de los 3 Sensores Hall (34: Rojo, 35: Verde, 36: Azul)
const uint8_t PIN_HALL[3] = {34, 35, 36};
const char* NOMBRE_COLOR[3] = {"R", "G", "B"};

// Pin del Buzzer y LED indicador
const uint8_t PIN_BUZZER = 15;

const char* NOMBRE_RECETA[10] = {
  "Rojo", "Verde", "Azul", "Amarillo", "Cian",
  "Magenta", "Naranja", "Morado", "Verde claro", "Gris"
};

// Pepitas por canal [Rojo, Verde, Azul] para 50 pepitas (5 ml)
const uint8_t DOSIS[10][3] = {
  {50, 0, 0},   // C1: Rojo
  {0, 50, 0},   // C2: Verde
  {0, 0, 50},   // C3: Azul
  {25, 25, 0},  // C4: Amarillo
  {0, 25, 25},  // C5: Cian
  {25, 0, 25},  // C6: Magenta
  {38, 12, 0},  // C7: Naranja
  {12, 0, 38},  // C8: Morado
  {12, 38, 0},  // C9: Verde claro
  {17, 17, 16}  // C10: Gris
};

const uint8_t secuencia[8] = {0x1, 0x3, 0x2, 0x6, 0x4, 0xC, 0x8, 0x9};
const uint16_t PASOS_POR_VUELTA = 4096;    // 1 vuelta = 25 alvéolos
const uint16_t MAX_PASOS_HOME = 4096;      // Exactamente 1 vuelta antes de saltar al siguiente
const uint16_t MIN_PASOS_DESPEGUE = 350;   // Despegue inicial si ya estaba sobre el imán
const uint8_t LECTURAS_CONFIRMACION = 3;   // Lecturas seguidas para validar el imán
const uint32_t INTERVALO_PASO_US = 5000;   // Velocidad motores paso a paso (5 ms)

// Tiempos de espera para tapa y mezclado
const uint32_t TIEMPO_TAPA_MS = 5000;      // 5 segundos para poner la tapa
const uint32_t TIEMPO_MEZCLA_MS = 10000;   // 10 segundos de mezclado con motor DC

enum EstadoMaquina : uint8_t { IDLE, HOMING_TODOS, DOSIFICANDO, ESPERA_TAPA, MEZCLANDO, FALLO };

char linea[16];
uint8_t largoLinea = 0;
uint8_t codigoSeleccionado = 0;
uint8_t canalActual = 0;
uint8_t fase = 0;
uint32_t pasos = 0;
uint16_t pasosHome = 0;
uint32_t pasosObjetivo = 0;
uint32_t ultimoPasoUs = 0;
uint32_t inicioTemporizadorMs = 0;
uint8_t contadorDeteccionIman = 0;
EstadoMaquina estado = IDLE;

bool hallAnterior[3] = {false, false, false};
bool hallEstado[3] = {false, false, false};

void responder(const char* texto) {
  Serial.println(texto);
  if (SerialBT.hasClient()) SerialBT.println(texto);
}

void sonarBuzzer(uint8_t pitidos, uint16_t duracionMs) {
  for (uint8_t i = 0; i < pitidos; i++) {
    digitalWrite(PIN_BUZZER, HIGH);
    delay(duracionMs);
    digitalWrite(PIN_BUZZER, LOW);
    if (i < pitidos - 1) delay(120);
  }
}

void encenderMotorDC() {
  pinMode(PIN_DC_ENABLE, OUTPUT);
  pinMode(PIN_DC_IN1, OUTPUT);
  pinMode(PIN_DC_IN2, OUTPUT);

  digitalWrite(PIN_DC_IN1, HIGH);
  digitalWrite(PIN_DC_IN2, LOW);
  digitalWrite(PIN_DC_ENABLE, HIGH);

  Serial.printf("MOTOR_DC_ON -> GPIO25(EN)=%d | GPIO26(IN1)=%d | GPIO27(IN2)=%d\n",
                digitalRead(PIN_DC_ENABLE), digitalRead(PIN_DC_IN1), digitalRead(PIN_DC_IN2));
}

void apagarMotorDC() {
  digitalWrite(PIN_DC_ENABLE, LOW);
  digitalWrite(PIN_DC_IN1, LOW);
  digitalWrite(PIN_DC_IN2, LOW);
}

uint16_t leerHallMv(uint8_t indice) {
  uint32_t suma = 0;
  for (uint8_t i = 0; i < 8; i++) {
    suma += analogReadMilliVolts(PIN_HALL[indice]);
  }
  return suma / 8;
}

bool hallActivo(uint8_t indice) {
  const uint16_t lecturaMv = leerHallMv(indice);

  if (indice == 0) {
    // ROJO (Invertido): El LED se apaga y el voltaje SUBE al ver el imán
    if (lecturaMv > 2250) {
      hallEstado[0] = true;
    } else if (lecturaMv < 1950) {
      hallEstado[0] = false;
    }
  } else if (indice == 1) {
    // VERDE: El LED enciende y el voltaje baja (< 2150 mV)
    if (lecturaMv < 2150) {
      hallEstado[1] = true;
    } else if (lecturaMv > 2350) {
      hallEstado[1] = false;
    }
  } else {
    // AZUL: El LED enciende y el voltaje baja (< 1950 mV)
    if (lecturaMv < 1950) {
      hallEstado[2] = true;
    } else if (lecturaMv > 2250) {
      hallEstado[2] = false;
    }
  }
  return hallEstado[indice];
}

void reportarCambiosHall() {
  for (uint8_t i = 0; i < 3; i++) {
    const bool activo = hallActivo(i);
    if (activo != hallAnterior[i]) {
      char mensaje[40];
      snprintf(mensaje, sizeof(mensaje), "HALL;%s;%u (%u mV)",
               NOMBRE_COLOR[i], activo ? 1 : 0, leerHallMv(i));
      responder(mensaje);
      hallAnterior[i] = activo;
    }
  }
}

void escribir595(uint8_t chip1, uint8_t chip2) {
  digitalWrite(LATCH_595, LOW);
  shiftOut(DATA_595, CLOCK_595, MSBFIRST, chip2);
  shiftOut(DATA_595, CLOCK_595, MSBFIRST, chip1);
  digitalWrite(LATCH_595, HIGH);
}

void escribirMotorActual() {
  const uint8_t valor = secuencia[fase];
  if (canalActual == 0) {
    escribir595(0, valor);
  } else if (canalActual == 1) {
    escribir595(valor, 0);
  } else {
    escribir595(static_cast<uint8_t>(valor << 4), 0);
  }
}

void detenerTodo() {
  estado = IDLE;
  escribir595(0, 0);
  apagarMotorDC();
}

void prepararSiguienteMotorHome() {
  if (canalActual >= 3) {
    detenerTodo();
    Serial.println("HOME_COMPLETO: Calibracion finalizada. Listo para seleccionar color.");
    responder("OK;HOME_LISTO");
    sonarBuzzer(2, 200);
    return;
  }

  fase = 0;
  pasosHome = 0;
  contadorDeteccionIman = 0;
  ultimoPasoUs = micros();
  Serial.printf("HOME;%s;BUSCANDO_IMAN (Voltaje actual: %u mV)...\n",
                NOMBRE_COLOR[canalActual], leerHallMv(canalActual));
}

// Omite el canal actual tras 1 vuelta sin bloquear la secuencia y pasa al siguiente
void saltarCanalPorTimeoutHome() {
  escribir595(0, 0);
  char mensaje[72];
  snprintf(mensaje, sizeof(mensaje), "WARN;HALL_1_VUELTA_OMITIDO;%s (Ultima lectura: %u mV)",
           NOMBRE_COLOR[canalActual], leerHallMv(canalActual));
  responder(mensaje);
  
  canalActual++;
  prepararSiguienteMotorHome();
}

void iniciarReinicioConHome() {
  detenerTodo();
  codigoSeleccionado = 0;
  canalActual = 0;
  estado = HOMING_TODOS;
  
  Serial.println("REINICIO RECIBIDO: Calibrando los 3 motores (max 1 vuelta por canal)...");
  responder("OK;R");
  sonarBuzzer(1, 80);
  prepararSiguienteMotorHome();
}

void iniciarEsperaTapa() {
  escribir595(0, 0);
  estado = ESPERA_TAPA;
  Serial.println("DOSIFICACION LISTA: Pitido de aviso y esperando 5 segundos para poner la tapa...");
  responder("EST;PONER_TAPA_5S");
  sonarBuzzer(2, 250);
  inicioTemporizadorMs = millis();
}

void iniciarFaseMezclaDC() {
  inicioTemporizadorMs = millis();
  estado = MEZCLANDO;
  encenderMotorDC();
  Serial.println("MEZCLANDO: Motor DC encendido por 10 segundos...");
  responder("EST;MEZCLANDO_DC");
}

void iniciarSiguienteCanalDosis() {
  while (canalActual < 3 && DOSIS[codigoSeleccionado - 1][canalActual] == 0) {
    canalActual++;
  }

  if (canalActual >= 3) {
    iniciarEsperaTapa();
    return;
  }

  fase = 0;
  pasos = 0;
  uint8_t pepitasObjetivo = DOSIS[codigoSeleccionado - 1][canalActual];
  pasosObjetivo = (static_cast<uint32_t>(pepitasObjetivo) * PASOS_POR_VUELTA + 12) / 25;
  ultimoPasoUs = micros();
  estado = DOSIFICANDO;

  Serial.printf("DOSIS;%s;Echando %u pepas (%lu pasos)...\n",
                NOMBRE_COLOR[canalActual], pepitasObjetivo,
                static_cast<unsigned long>(pasosObjetivo));
}

void iniciarMezcla() {
  if (estado == HOMING_TODOS || estado == DOSIFICANDO || estado == ESPERA_TAPA || estado == MEZCLANDO) {
    responder("ERR;OCUPADO");
    return;
  }
  if (codigoSeleccionado < 1 || codigoSeleccionado > 10) {
    responder("ERR;SELECCIONA_C1_C10");
    return;
  }

  canalActual = 0;
  responder("OK;S");
  iniciarSiguienteCanalDosis();
}

void procesarLinea() {
  linea[largoLinea] = '\0';
  if (largoLinea == 0) return;

  if (linea[0] == 'C' || linea[0] == 'c') {
    const int codigo = atoi(linea + 1);
    if (estado == HOMING_TODOS || estado == DOSIFICANDO || estado == ESPERA_TAPA || estado == MEZCLANDO) {
      responder("ERR;OCUPADO");
    } else if (codigo >= 1 && codigo <= 10) {
      codigoSeleccionado = static_cast<uint8_t>(codigo);
      char mensaje[40];
      snprintf(mensaje, sizeof(mensaje), "OK;C;%u;%s", codigoSeleccionado, NOMBRE_RECETA[codigoSeleccionado - 1]);
      responder(mensaje);
    } else {
      codigoSeleccionado = 0;
      responder("ERR;RECETA_1_A_10");
    }
  } else if ((linea[0] == 'S' || linea[0] == 's') && linea[1] == '\0') {
    iniciarMezcla();
  } else if ((linea[0] == 'P' || linea[0] == 'p') && linea[1] == '\0') {
    detenerTodo();
    responder("OK;P;PARO");
  } else if ((linea[0] == 'R' || linea[0] == 'r')) {
    iniciarReinicioConHome();
  } else if (linea[0] == '?' && linea[1] == '\0') {
    Serial.printf("VOLTAJES_HALL_MV -> R=%u | G=%u | B=%u\n",
                  leerHallMv(0), leerHallMv(1), leerHallMv(2));
    char mensaje[96];
    const char* nombreEstado = estado == HOMING_TODOS ? "HOMING" :
                               estado == DOSIFICANDO ? "DOSIS" :
                               estado == ESPERA_TAPA ? "ESPERA_TAPA" :
                               estado == MEZCLANDO ? "MEZCLA_DC" :
                               estado == FALLO ? "FALLO" : "IDLE";
    snprintf(mensaje, sizeof(mensaje), "EST;%s;C%u;HR=%u;HG=%u;HB=%u",
             nombreEstado, codigoSeleccionado,
             hallActivo(0) ? 1 : 0, hallActivo(1) ? 1 : 0, hallActivo(2) ? 1 : 0);
    responder(mensaje);
  } else {
    responder("ERR;COMANDO");
  }
}

void leerBluetooth() {
  while (SerialBT.available()) {
    const char c = static_cast<char>(SerialBT.read());
    if (c == '\r') continue;
    if (c == '\n') {
      procesarLinea();
      largoLinea = 0;
    } else if (largoLinea < sizeof(linea) - 1) {
      linea[largoLinea++] = c;
    } else {
      largoLinea = 0;
      responder("ERR;LINEA_LARGA");
    }
  }
}

void ejecutarMaquina() {
  if (estado == IDLE || estado == FALLO) return;

  if (estado == ESPERA_TAPA) {
    if (millis() - inicioTemporizadorMs >= TIEMPO_TAPA_MS) {
      iniciarFaseMezclaDC();
    }
    return;
  }

  if (estado == MEZCLANDO) {
    if (millis() - inicioTemporizadorMs >= TIEMPO_MEZCLA_MS) {
      detenerTodo();
      Serial.println("PROCESO_COMPLETO: Mezcla finalizada.");
      responder("EST;PRUEBA;FIN");
      sonarBuzzer(2, 600);
    }
    return;
  }

  if (static_cast<uint32_t>(micros() - ultimoPasoUs) < INTERVALO_PASO_US) return;
  ultimoPasoUs = micros();

  escribirMotorActual();
  fase = (fase + 1) & 0x07;

  if (estado == HOMING_TODOS) {
    pasosHome++;
    if (pasosHome > MIN_PASOS_DESPEGUE) {
      if (hallActivo(canalActual)) {
        contadorDeteccionIman++;
      } else {
        contadorDeteccionIman = 0;
      }

      if (contadorDeteccionIman >= LECTURAS_CONFIRMACION) {
        escribir595(0, 0);
        Serial.printf("HOME;%s;IMAN_CONFIRMADO en paso %u (%u mV)\n",
                      NOMBRE_COLOR[canalActual], pasosHome, leerHallMv(canalActual));
        canalActual++;
        prepararSiguienteMotorHome();
        return;
      }
    }

    // Si cumple 1 vuelta (4096 pasos) sin detectar el imán, salta al siguiente color
    if (pasosHome >= MAX_PASOS_HOME) {
      saltarCanalPorTimeoutHome();
    }
    return;
  }

  if (estado == DOSIFICANDO) {
    pasos++;
    if (pasos >= pasosObjetivo) {
      escribir595(0, 0);
      Serial.printf("FIN_CANAL;%s (%lu pasos)\n", NOMBRE_COLOR[canalActual], static_cast<unsigned long>(pasos));
      canalActual++;
      iniciarSiguienteCanalDosis();
    }
  }
}

void setup() {
  Serial.begin(115200);
  
  pinMode(DATA_595, OUTPUT);
  pinMode(CLOCK_595, OUTPUT);
  pinMode(LATCH_595, OUTPUT);
  escribir595(0, 0);

  pinMode(PIN_DC_ENABLE, OUTPUT);
  pinMode(PIN_DC_IN1, OUTPUT);
  pinMode(PIN_DC_IN2, OUTPUT);
  apagarMotorDC();

  pinMode(PIN_BUZZER, OUTPUT);
  digitalWrite(PIN_BUZZER, LOW);

  for (uint8_t i = 0; i < 3; i++) {
    pinMode(PIN_HALL[i], INPUT);
    analogSetPinAttenuation(PIN_HALL[i], ADC_11db);
    hallEstado[i] = false;
    hallAnterior[i] = hallActivo(i);
  }

  if (!SerialBT.begin("MEZCLADORA_RGB")) {
    Serial.println("ERR;BLUETOOTH_NO_INICIA");
  } else {
    Serial.println("Listo: Sistema completo con salto automatico a 1 vuelta.");
  }
}

void loop() {
  leerBluetooth();
  reportarCambiosHall();
  ejecutarMaquina();
}