// Dosificador de pepitas: 3 servos SG90 (corredera, una pepita por ciclo) + 3 sensores infrarrojos de haz + compuerta final (4.o servo).
// SIN COMPILAR NI PROBAR EN PLACA. Pines y ángulos son PROPUESTAS: verificar con el pinout real de la placa (Heltec WiFi LoRa 32).
// Idea: la ESP32 cuenta las pepitas que realmente cruzan el haz; la corredera solo mueve UNA pepita por ciclo,
// así nunca pueden pasar más de N, y si un ciclo sale vacío se repite.
#include <ESP32Servo.h>

// ---------------- Pines (por verificar contra la placa) ----------------
const int PIN_SERVO[3] = {13, 17, 22};     // R, G, B
const int PIN_SERVO_COMPUERTA = 23;
const int PIN_IR[3]    = {34, 35, 36};     // salida digital del comparador LM393 de cada sensor (pines solo entrada)
const int PIN_MOTOR    = 32;               // MOSFET del motor de mezcla
const int PIN_ALARMA   = 33;               // LED de alarma
const int PIN_PARO     = 39;               // pulsador de paro (con resistencia externa a 3.3 V)

// ---------------- Tabla de pepitas por receta (5 g = 50 pepitas de 0.10 g) ----------------
// pepitas = pulsos * 50 / 20 con reparto por mayor resto. Orden de columnas: R, G, B. Cada fila suma 50.
const uint8_t PEPITAS[11][3] = {
  {0, 0, 0},
  {50, 0, 0}, {0, 50, 0}, {0, 0, 50},
  {25, 25, 0}, {0, 25, 25}, {25, 0, 25},
  {38, 12, 0}, {12, 0, 38}, {12, 38, 0},
  {18, 17, 15}
};

// ---------------- Ángulos y tiempos (por calibrar en la máquina) ----------------
const int ANG_CARGA = 139;                 // bolsillo bajo el tubo (90 + 48.6)
const int ANG_DESCARGA = 41;               // bolsillo sobre el orificio (90 - 48.6)
const int ANG_G_CERRADA = 120;             // compuerta cerrada (90 + 30)
const int ANG_G_ABIERTA = 60;              // compuerta abierta (90 - 30)
const int T_VIAJE_MS = 200;                // tiempo de viaje del servo
const int T_VAIVEN_MS = 120;               // pausa del vaivén de llenado
const int T_DETECCION_MS = 300;            // ventana para ver caer la pepita tras soltarla
const int MAX_REINTENTOS = 3;              // ciclos vacíos seguidos antes de declarar falla
const unsigned long T_MEZCLA_MS = 5000;    // mezcla de 5 s (guía)
const unsigned long T_VACIADO_MS = 4000;   // tiempo con la compuerta abierta

Servo servoColor[3];
Servo servoCompuerta;

// Contador de pepitas por interrupción: una por cada interrupción del haz (flanco de bajada = haz cortado).
volatile uint16_t cuenta[3] = {0, 0, 0};
volatile uint32_t ultimoUs[3] = {0, 0, 0};
const uint32_t REBOTE_US = 8000;           // ignora cortes del haz más juntos que 8 ms (una pepita cruza en ~5 ms)

void IRAM_ATTR isrR() { uint32_t t = micros(); if (t - ultimoUs[0] > REBOTE_US) { cuenta[0]++; ultimoUs[0] = t; } }
void IRAM_ATTR isrG() { uint32_t t = micros(); if (t - ultimoUs[1] > REBOTE_US) { cuenta[1]++; ultimoUs[1] = t; } }
void IRAM_ATTR isrB() { uint32_t t = micros(); if (t - ultimoUs[2] > REBOTE_US) { cuenta[2]++; ultimoUs[2] = t; } }

void alarma(const char *motivo) {          // la alarma queda encendida hasta RESET (requisito de la guía)
  Serial.printf("ALARMA: %s\n", motivo);
  digitalWrite(PIN_ALARMA, HIGH);
  digitalWrite(PIN_MOTOR, LOW);
  while (true) delay(1000);
}

// Un ciclo: vaivén de llenado en carga, viaje al orificio, espera de caída, regreso a carga (queda cerrado).
void cicloUnaPepita(int c) {
  servoColor[c].write(ANG_CARGA - 6);  delay(T_VAIVEN_MS);     // pequeño vaivén para que la pepita caiga en el bolsillo
  servoColor[c].write(ANG_CARGA);      delay(T_VAIVEN_MS);
  servoColor[c].write(ANG_DESCARGA);   delay(T_VIAJE_MS);      // lleva la pepita al orificio
  delay(T_DETECCION_MS);                                       // la pepita cae por el tubo del sensor
  servoColor[c].write(ANG_CARGA);      delay(T_VIAJE_MS);      // vuelve a carga: el tubo vuelve a quedar tapado
}

// Dosifica exactamente 'objetivo' pepitas del color c. Devuelve cuántas se contaron.
uint16_t dosificarColor(int c, uint16_t objetivo) {
  cuenta[c] = 0;
  int vacios = 0;
  while (cuenta[c] < objetivo) {
    if (digitalRead(PIN_PARO) == LOW) { servoColor[c].write(ANG_CARGA); return cuenta[c]; }   // paro: queda cerrado
    uint16_t antes = cuenta[c];
    cicloUnaPepita(c);
    if (cuenta[c] > antes) vacios = 0;                         // el ciclo entregó una pepita
    else if (++vacios >= MAX_REINTENTOS) alarma("tolva vacia o atasco");
    // cada ciclo mueve UNA sola pepita, así que 'cuenta' nunca supera 'objetivo' por más de 0
  }
  return cuenta[c];
}

void ejecutarReceta(int codigo) {
  for (int c = 0; c < 3; c++) {                                // secuencial R, G, B: nunca dos a la vez
    uint16_t n = dosificarColor(c, PEPITAS[codigo][c]);
    Serial.printf("color %d: pedidas %d, contadas %d\n", c, PEPITAS[codigo][c], n);
  }
  digitalWrite(PIN_MOTOR, HIGH); delay(T_MEZCLA_MS); digitalWrite(PIN_MOTOR, LOW);   // mezcla 5 s
  servoCompuerta.write(ANG_G_ABIERTA); delay(T_VACIADO_MS);    // las pepitas caen por gravedad al vaso final
  servoCompuerta.write(ANG_G_CERRADA);
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_MOTOR, OUTPUT); pinMode(PIN_ALARMA, OUTPUT); pinMode(PIN_PARO, INPUT);
  for (int c = 0; c < 3; c++) { pinMode(PIN_IR[c], INPUT); servoColor[c].attach(PIN_SERVO[c]); servoColor[c].write(ANG_CARGA); }
  servoCompuerta.attach(PIN_SERVO_COMPUERTA); servoCompuerta.write(ANG_G_CERRADA);
  attachInterrupt(digitalPinToInterrupt(PIN_IR[0]), isrR, FALLING);
  attachInterrupt(digitalPinToInterrupt(PIN_IR[1]), isrG, FALLING);
  attachInterrupt(digitalPinToInterrupt(PIN_IR[2]), isrB, FALLING);
}

void loop() {
  // Aquí va la FSM de la guía (teclado matricial, START, RESET, PARO). Prueba por serie: escribir un código del 1 al 10.
  if (Serial.available()) { int codigo = Serial.parseInt(); if (codigo >= 1 && codigo <= 10) ejecutarReceta(codigo); }
}
