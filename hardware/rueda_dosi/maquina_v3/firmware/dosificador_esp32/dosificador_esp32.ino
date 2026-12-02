// dosificador_esp32.ino
// Mezcladora de pepitas, maquina v3 (Practica 6, Digitales y Laboratorio, UMNG 2026-II).
// Hardware: Heltec WiFi LoRa 32 (V3 por defecto, V2 opcional), 4 servos SG90 (3 correderas + compuerta),
// 3 sensores IR de haz (LED IR 3 mm + fototransistor 3 mm, con comparador LM393), teclado matricial,
// motor DC de mezcla con MOSFET, LED de alarma y pulsador de PARO.
// La logica (FSM de Moore) esta en mezcladora_core.h y se probo en computador (test_host/test_core.cpp).
//
// Bibliotecas (Gestor de bibliotecas del IDE de Arduino):
//   - ESP32Servo (Kevin Harrington)       - Keypad (Mark Stanley, Alexander Brevig)
//   - U8g2 (olikraus), solo si USAR_OLED = 1
// Placa: "Heltec WiFi LoRa 32(V3)" o "ESP32S3 Dev Module" (V3); "Heltec WiFi LoRa 32(V2)" (V2).
//
// Teclado: digitos = codigo 1..10, '#' = START, '*' = borrar / RESET, 'D' = PARO (si el teclado es 4x4).
// Puerto serie (115200): "S <servo 0..3> <grados>" mueve un servo para calibrar; "T" imprime el estado.
//
// NO compilado en placa real todavia: revisar los pines con la placa en la mano antes de conectar.

#include <ESP32Servo.h>
#include <Keypad.h>
#include "mezcladora_core.h"

// ======================= 1. Seleccion de placa =======================
#define PLACA_V3 1        // 1 = Heltec WiFi LoRa 32 V3 (ESP32-S3), 0 = V2 (ESP32 clasico)
#define USAR_OLED 1       // pantalla integrada 128x64

#if PLACA_V3
// Pines libres de la V3 (los de LoRa 8..14, OLED 17/18/21, Vext 36, LED 35 y bateria 1/37 no se usan)
const int PIN_SERVO[4] = {4, 5, 6, 7};          // R, G, B, compuerta
const int PIN_IR[3] = {2, 38, 33};              // salida del comparador de cada sensor
const int PIN_MOTOR = 34;                       // compuerta del MOSFET del motor (con 220 ohm en serie)
const int PIN_ALARMA = 26;                      // LED de alarma externo (con 220 ohm)
const int PIN_LED_PLACA = 35;                   // LED blanco de la placa: repite la alarma
const int PIN_PARO = 0;                         // boton PRG de la placa (y pulsador externo en paralelo a GND)
const byte FILAS = 4, COLUMNAS = 4;
byte pinesFilas[FILAS] = {39, 40, 41, 42};
byte pinesColumnas[COLUMNAS] = {47, 48, 19, 20};
const int OLED_SDA = 17, OLED_SCL = 18, OLED_RST = 21, PIN_VEXT = 36;
#else
// V2: OLED 4/15/16 y LoRa 5/14/18/19/26/27 ocupados. Se usa la radio apagada (NSS 18 en alto) para liberar el 27.
const int PIN_SERVO[4] = {13, 17, 22, 23};
const int PIN_IR[3] = {34, 35, 39};             // solo entrada, sin pull-up interno: el modulo LM393 trae la suya
const int PIN_MOTOR = 32;
const int PIN_ALARMA = 25;                      // es tambien el LED de la placa
const int PIN_LED_PLACA = -1;
const int PIN_PARO = 0;
const byte FILAS = 4, COLUMNAS = 3;             // con 4x4 se conectan solo las 3 primeras columnas
byte pinesFilas[FILAS] = {33, 2, 12, 27};
byte pinesColumnas[COLUMNAS] = {36, 37, 38};    // solo entrada: poner 10 k a 3.3 V en cada una
const int OLED_SDA = 4, OLED_SCL = 15, OLED_RST = 16, PIN_VEXT = 21;
const int PIN_LORA_NSS = 18;
#endif

#if PLACA_V3
char teclas[4][4] = {{'1', '2', '3', 'A'}, {'4', '5', '6', 'B'}, {'7', '8', '9', 'C'}, {'*', '0', '#', 'D'}};
#else
char teclas[4][3] = {{'1', '2', '3'}, {'4', '5', '6'}, {'7', '8', '9'}, {'*', '0', '#'}};   // 3 columnas
#endif
Keypad teclado(makeKeymap(teclas), pinesFilas, pinesColumnas, FILAS, COLUMNAS);

#if USAR_OLED
#include <U8g2lib.h>
#include <Wire.h>
U8G2_SSD1306_128X64_NONAME_F_HW_I2C pantalla(U8G2_R0, OLED_RST, OLED_SCL, OLED_SDA);
#endif

// ======================= 2. Calibracion de los servos =======================
// Grados de servo = CENTRO + SIGNO * phi (phi = angulo del brazo, ver mezcladora_core.h).
// Con el brazo perpendicular a la corredera (centro de carrera) el servo debe estar en CENTRO.
// SIGNO depende de como quedo montado el servo: si la corredera va al reves, cambiar a -1.
int CENTRO[4] = {90, 90, 90, 90};
int SIGNO[4] = {+1, +1, +1, +1};

// Flanco del comparador cuando una pepita corta el haz (haz cortado -> fototransistor apagado).
// Con el modulo LM393 tipico la salida SUBE al cortar el haz: RISING. Si cuenta mal, probar FALLING.
const int FLANCO_PEPITA = RISING;
const uint32_t REBOTE_US = 8000;   // una pepita tarda ~5 ms en cruzar el haz; se ignoran flancos a menos de 8 ms

// ======================= 3. Conteo por interrupcion =======================
volatile uint8_t cuentaIR[3] = {0, 0, 0};
volatile uint32_t ultimoIR[3] = {0, 0, 0};

void IRAM_ATTR isrIR(int c) {
  uint32_t t = micros();
  if (t - ultimoIR[c] > REBOTE_US) { cuentaIR[c]++; ultimoIR[c] = t; }
}
void IRAM_ATTR isrR() { isrIR(0); }
void IRAM_ATTR isrG() { isrIR(1); }
void IRAM_ATTR isrB() { isrIR(2); }

// ======================= 4. Objetos =======================
Servo servos[4];

// PWM del motor (1 kHz, 8 bits) con el periferico LEDC. La API cambio en el core 3.x de Arduino-ESP32.
const int CANAL_MOTOR = 7;          // solo core 2.x: canal alto para no chocar con los de los servos
void motorIniciar() {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcAttach(PIN_MOTOR, 1000, 8);
#else
  ledcSetup(CANAL_MOTOR, 1000, 8);
  ledcAttachPin(PIN_MOTOR, CANAL_MOTOR);
#endif
}
void motorPWM(float f) {             // f = 0..1
  uint32_t duty = (uint32_t)lroundf(constrain(f, 0.0f, 1.0f) * 255.0f);
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWrite(PIN_MOTOR, duty);
#else
  ledcWrite(CANAL_MOTOR, duty);
#endif
}
mz::Mezcladora maquina;
int ultimoGrado[4] = {-1, -1, -1, -1};
bool calibrando = false;          // con "S i g" por serie se manejan los servos a mano; "C" vuelve al control normal

int gradosServo(int i, float phi) {
  int g = (int)lroundf(CENTRO[i] + SIGNO[i] * phi);
  return constrain(g, 0, 180);
}

const char *NOMBRE_ESTADO[] = {"ESPERA", "DOSIF R", "DOSIF G", "DOSIF B", "MEZCLA", "VACIADO", "FIN", "FALLA"};
const char *NOMBRE_COLOR[] = {"", "Rojo", "Verde", "Azul", "Amarillo", "Cian", "Magenta", "Naranja", "Morado", "Verde claro", "Gris"};

void setup() {
  Serial.begin(115200);
#if !PLACA_V3
  pinMode(PIN_LORA_NSS, OUTPUT);
  digitalWrite(PIN_LORA_NSS, HIGH);           // radio LoRa deseleccionada: no responde al pin 27
#endif
  pinMode(PIN_MOTOR, OUTPUT);  digitalWrite(PIN_MOTOR, LOW);   // apagado mientras arranca
  pinMode(PIN_ALARMA, OUTPUT); digitalWrite(PIN_ALARMA, LOW);
  if (PIN_LED_PLACA >= 0) { pinMode(PIN_LED_PLACA, OUTPUT); digitalWrite(PIN_LED_PLACA, LOW); }
  pinMode(PIN_PARO, INPUT_PULLUP);
  for (int c = 0; c < 3; c++) pinMode(PIN_IR[c], INPUT);
  attachInterrupt(digitalPinToInterrupt(PIN_IR[0]), isrR, FLANCO_PEPITA);
  attachInterrupt(digitalPinToInterrupt(PIN_IR[1]), isrG, FLANCO_PEPITA);
  attachInterrupt(digitalPinToInterrupt(PIN_IR[2]), isrB, FLANCO_PEPITA);

  // Servos: pulso de 500 a 2400 us (SG90). Se fijan en la posicion cerrada antes de todo.
  ESP32PWM::allocateTimer(0);
  ESP32PWM::allocateTimer(1);
  mz::Salidas s0 = maquina.salidas();
  for (int i = 0; i < 4; i++) {
    servos[i].setPeriodHertz(50);
    servos[i].attach(PIN_SERVO[i], 500, 2400);
    ultimoGrado[i] = gradosServo(i, s0.phi[i]);
    servos[i].write(ultimoGrado[i]);
  }
  motorIniciar();
  motorPWM(0.0f);
  teclado.setDebounceTime(30);

#if USAR_OLED
  pinMode(PIN_VEXT, OUTPUT);
  digitalWrite(PIN_VEXT, LOW);                 // LOW enciende Vext (alimenta la pantalla)
  delay(50);
  pantalla.begin();
#endif
  Serial.println("Mezcladora v3 lista. Escriba el codigo (1..10) y # para iniciar.");
}

// Comandos de calibracion por el puerto serie
void leerSerie() {
  if (!Serial.available()) return;
  String linea = Serial.readStringUntil('\n');
  linea.trim();
  if (linea.startsWith("S ") && maquina.estado() == mz::S0_ESPERA) {
    int i = -1, g = -1;
    sscanf(linea.c_str() + 2, "%d %d", &i, &g);
    if (i >= 0 && i < 4 && g >= 0 && g <= 180) {
      calibrando = true;
      servos[i].write(g);
      Serial.printf("servo %d -> %d grados (C = terminar calibracion)\n", i, g);
    }
  } else if (linea == "C") {
    calibrando = false;
    for (int i = 0; i < 4; i++) ultimoGrado[i] = -1;   // obliga a reescribir la posicion cerrada
    Serial.println("calibracion terminada");
  } else if (linea == "T") {
    Serial.printf("estado %s | codigo %d | R %d/%d G %d/%d B %d/%d | exceso %d %d %d\n",
                  NOMBRE_ESTADO[maquina.estado()], maquina.codigo(),
                  maquina.contadas(0), maquina.objetivo(0), maquina.contadas(1), maquina.objetivo(1),
                  maquina.contadas(2), maquina.objetivo(2), maquina.exceso(0), maquina.exceso(1), maquina.exceso(2));
  }
}

void dibujar() {
#if USAR_OLED
  static uint32_t ultimo = 0;
  if (millis() - ultimo < 150) return;          // 6 cuadros por segundo bastan
  ultimo = millis();
  char l[32];
  pantalla.clearBuffer();
  pantalla.setFont(u8g2_font_6x12_tf);
  snprintf(l, sizeof l, "Estado: %s", NOMBRE_ESTADO[maquina.estado()]);
  pantalla.drawStr(0, 11, l);
  int k = maquina.codigo();
  if (maquina.estado() == mz::S0_ESPERA) {
    snprintf(l, sizeof l, "Codigo: %d  (# inicia)", k);
    pantalla.drawStr(0, 26, maquina.digitos() ? l : "Codigo: _  (# inicia)");
  } else {
    snprintf(l, sizeof l, "%d %s", k, (k >= 1 && k <= 10) ? NOMBRE_COLOR[k] : "");
    pantalla.drawStr(0, 26, l);
  }
  snprintf(l, sizeof l, "R %2d/%2d G %2d/%2d", maquina.contadas(0), maquina.objetivo(0), maquina.contadas(1), maquina.objetivo(1));
  pantalla.drawStr(0, 41, l);
  snprintf(l, sizeof l, "B %2d/%2d", maquina.contadas(2), maquina.objetivo(2));
  pantalla.drawStr(0, 54, l);
  if (maquina.estado() == mz::S7_FALLA)
    pantalla.drawStr(60, 54, maquina.falla() == mz::FALLA_PARO ? "PARO  *=RESET" : "TOLVA? *=RES");
  if (maquina.estado() == mz::S6_FIN) pantalla.drawStr(60, 54, "LISTO *=RESET");
  pantalla.sendBuffer();
#endif
}

void loop() {
  // --- entradas del instante ---
  mz::Entradas e;
  char t = teclado.getKey();
  if (t == 'D') e.paro = true;                  // PARO desde el teclado 4x4
  else if (t) e.tecla = t;
  if (calibrando) e.tecla = 0;                   // no se arranca un lote mientras se calibra
  if (digitalRead(PIN_PARO) == LOW) e.paro = true;
  noInterrupts();
  for (int c = 0; c < 3; c++) { e.pepitas_nuevas[c] = cuentaIR[c]; cuentaIR[c] = 0; }
  interrupts();

  // --- maquina de estados ---
  mz::Estado antes = maquina.estado();
  maquina.tick(millis(), e);

  // --- salidas de Moore ---
  mz::Salidas s = maquina.salidas();
  for (int i = 0; i < 4 && !calibrando; i++) {
    int g = gradosServo(i, s.phi[i]);
    if (g != ultimoGrado[i]) { servos[i].write(g); ultimoGrado[i] = g; }   // solo se escribe cuando cambia
  }
  static float pwmAnterior = -1.0f;
  if (s.motor_pwm != pwmAnterior) { motorPWM(s.motor_pwm); pwmAnterior = s.motor_pwm; }
  digitalWrite(PIN_ALARMA, s.alarma ? HIGH : LOW);
  if (PIN_LED_PLACA >= 0) digitalWrite(PIN_LED_PLACA, s.alarma ? HIGH : LOW);

  if (maquina.estado() != antes) {
    Serial.printf("[%lu ms] %s -> %s | R %d/%d G %d/%d B %d/%d\n", millis(), NOMBRE_ESTADO[antes], NOMBRE_ESTADO[maquina.estado()],
                  maquina.contadas(0), maquina.objetivo(0), maquina.contadas(1), maquina.objetivo(1),
                  maquina.contadas(2), maquina.objetivo(2));
  }
  leerSerie();
  dibujar();
}
