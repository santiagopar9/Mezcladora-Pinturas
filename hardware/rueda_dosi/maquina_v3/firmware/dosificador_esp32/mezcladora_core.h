// mezcladora_core.h
// Logica pura (sin Arduino) de la mezcladora de pepitas, maquina v2:
//   3 correderas con servo SG90 (una pepita por ciclo), 3 sensores IR de haz, compuerta final con un 4.o SG90,
//   motor DC de mezcla y LED de alarma. Se prueba en el computador con test_host/test_core.cpp.
//
// Maquina de estados de Moore: las salidas (angulos de los servos, motor, LED) dependen solo del estado
// y de la fase interna del ciclo, nunca directamente de las entradas. Asi nunca hay dos correderas
// abiertas a la vez (requisito de la guia: dosificacion secuencial, sin solapamiento).
//
// Estados:
//   S0_ESPERA    : el usuario escribe el codigo (1..10) en el teclado. '#' = START, '*' = borrar.
//   S1_DOS_R     : dosifica las pepitas rojas (ciclos de la corredera R, cuenta con el sensor IR R).
//   S2_DOS_G     : igual para verde.
//   S3_DOS_B     : igual para azul.
//   S4_MEZCLA    : motor DC encendido 5 s, compuerta cerrada.
//   S5_VACIADO   : abre la compuerta despacio, el mezclador gira LENTO y lleva las pepitas al orificio, espera y cierra.
//   S6_FIN       : LED de alarma encendido fijo hasta RESET ('*').
//   S7_FALLA     : PARO o falla (tolva vacia / atasco). Todo cerrado, LED parpadeando hasta RESET ('*').
#pragma once
#include <stdint.h>

namespace mz {

// ------------------------------------------------------------------ parametros del lote
const int N_TOTAL = 50;          // 5 g por lote / 0.10 g por pepita = 50 pepitas (dato del usuario)
const int N_CODIGOS = 10;

// Proporciones RGB de la guia (seccion 11, tabla "Colores para implementar"), en porcentaje.
// El gris es 33-33-33: se reparte por mayor resto, asi que suma exacto N_TOTAL.
const uint8_t PROPORCION[N_CODIGOS + 1][3] = {
    {0, 0, 0},
    {100, 0, 0},   // 1 Rojo
    {0, 100, 0},   // 2 Verde
    {0, 0, 100},   // 3 Azul
    {50, 50, 0},   // 4 Amarillo
    {0, 50, 50},   // 5 Cian
    {50, 0, 50},   // 6 Magenta
    {75, 25, 0},   // 7 Naranja
    {25, 0, 75},   // 8 Morado
    {25, 75, 0},   // 9 Verde claro
    {33, 33, 33},  // 10 Gris
};

// Calcula cuantas pepitas aporta cada color (la guia pide que el sistema lo calcule automaticamente).
// Metodo de mayor resto: parte entera de N_TOTAL * p / suma, y las pepitas que faltan se dan a los
// colores con mayor parte fraccionaria (empate: el de mayor proporcion, luego el orden R, G, B).
// Resultado: la suma es siempre exactamente N_TOTAL y el error por color es menor que 1 pepita.
inline bool calcularPepitas(int codigo, uint8_t n[3]) {
  if (codigo < 1 || codigo > N_CODIGOS) return false;
  const uint8_t *p = PROPORCION[codigo];
  int suma = p[0] + p[1] + p[2];
  int resto[3];
  int asignadas = 0;
  for (int c = 0; c < 3; c++) {
    int num = N_TOTAL * p[c];               // numerador entero: evita errores de punto flotante
    n[c] = (uint8_t)(num / suma);
    resto[c] = num % suma;
    asignadas += n[c];
  }
  int faltan = N_TOTAL - asignadas;          // 0, 1 o 2
  bool usado[3] = {false, false, false};
  while (faltan > 0) {
    int mejor = -1;
    for (int c = 0; c < 3; c++) {
      if (usado[c] || p[c] == 0) continue;
      if (mejor < 0 || resto[c] > resto[mejor] || (resto[c] == resto[mejor] && p[c] > p[mejor])) mejor = c;
    }
    if (mejor < 0) break;
    n[mejor]++;
    usado[mejor] = true;
    faltan--;
  }
  return true;
}

// ------------------------------------------------------------------ geometria del yugo escoces (maquina v3)
// Pasador de J_brazo a R = 10 mm. Bolsillo de la corredera: x = 22 + 10 sin(phi) mm
// (phi = angulo del brazo respecto al centro de carrera; phi = 0 es el brazo perpendicular a la corredera).
// Carga: x = 28 -> phi = asin(0.6) = +36.87.   Descarga: x = 16 -> phi = -36.87.
// La pepita llega por un tubo de una sola fila (D5) justo sobre el bolsillo: no hace falta barrido de llenado.
const float PHI_CARGA = 36.87f;
const float PHI_DESCARGA = -36.87f;
// Compuerta: carrera 8 mm con R 10 -> asin(0.4) = 23.58 grados. Cerrada +23.58, abierta (orificio alineado) -23.58.
const float PHI_G_CERRADA = 23.58f;
const float PHI_G_ABIERTA = -23.58f;

// ------------------------------------------------------------------ tiempos (ms), por calibrar en la maquina
struct Tiempos {
  uint16_t llenado = 80;         // espera en carga: la pepita de abajo de la fila cae 4 mm al bolsillo (~30 ms)
  uint16_t viaje = 200;          // carga -> descarga y vuelta (SG90: ~0.16 s para 97 grados sin carga)
  uint16_t caida_max = 350;      // espera maxima a que la pepita cruce el haz IR
  uint16_t tras_deteccion = 40;  // margen despues de ver la pepita, antes de volver
  uint32_t mezcla = 5000;        // 5 s de agitacion (guia)
  uint32_t vaciado_mezclador = 6000;  // motor LENTO con la compuerta abierta: las aspas arrastran las pepitas por la pared hasta el orificio
  float pwm_mezcla = 1.0f;            // mezcla a toda velocidad
  float pwm_vaciado = 0.40f;          // vaciado a ~80 rpm (calibrar: a 150 rpm las pepitas saltan por encima del orificio)
  uint32_t vaciado_espera = 1500;     // motor apagado, compuerta abierta: terminan de caer
  uint16_t paso_compuerta = 20;       // la compuerta se abre/cierra 1.5 grados cada 20 ms (~0.6 s, suave)
};
const int MAX_VACIOS_SEGUIDOS = 8;   // ciclos seguidos sin pepita antes de declarar tolva vacia o atasco

enum Estado : uint8_t { S0_ESPERA, S1_DOS_R, S2_DOS_G, S3_DOS_B, S4_MEZCLA, S5_VACIADO, S6_FIN, S7_FALLA };
enum Falla : uint8_t { SIN_FALLA, FALLA_PARO, FALLA_TOLVA_VACIA };

// Entradas de un instante: tecla nueva (0 si no hay), PARO y pepitas contadas por cada sensor desde el tick anterior.
struct Entradas {
  char tecla = 0;
  bool paro = false;
  uint8_t pepitas_nuevas[3] = {0, 0, 0};
};

// Salidas de Moore.
struct Salidas {
  float phi[4];        // R, G, B, compuerta (grados de brazo; el .ino los pasa a grados de servo con la calibracion)
  bool motor;          // motor encendido
  float motor_pwm;     // 0..1 (mezcla rapida o vaciado lento)
  bool alarma;         // LED encendido
};

class Mezcladora {
 public:
  Tiempos T;

  Mezcladora() { reiniciar(); }

  void reiniciar() {
    estado_ = S0_ESPERA;
    falla_ = SIN_FALLA;
    codigo_ = 0;
    digitos_ = 0;
    for (int c = 0; c < 3; c++) { objetivo_[c] = 0; contadas_[c] = 0; exceso_[c] = 0; }
    fase_ = 0;
    vacios_ = 0;
    phi_g_ = PHI_G_CERRADA;
  }

  // Avanza la maquina con el tiempo actual (ms) y las entradas del instante.
  void tick(uint32_t ahora, const Entradas &e) {
    ahora_ = ahora;
    // Las pepitas que cruzan el haz se suman al color de su sensor en cualquier estado (si cae una
    // fuera de la dosificacion se registra como exceso, para que se vea).
    for (int c = 0; c < 3; c++) {
      if (e.pepitas_nuevas[c] == 0) continue;
      if (estado_ == S1_DOS_R + c) { contadas_[c] += e.pepitas_nuevas[c]; pepita_en_ciclo_ = true; }
      else exceso_[c] += e.pepitas_nuevas[c];
    }
    // PARO tiene prioridad sobre todo, salvo en FIN/FALLA/ESPERA
    if (e.paro && estado_ != S0_ESPERA && estado_ != S6_FIN && estado_ != S7_FALLA) {
      irFalla(FALLA_PARO);
      return;
    }
    switch (estado_) {
      case S0_ESPERA: esperaCodigo(e); break;
      case S1_DOS_R: case S2_DOS_G: case S3_DOS_B: dosificar(estado_ - S1_DOS_R); break;
      case S4_MEZCLA:
        if (transcurrido() >= T.mezcla) entrar(S5_VACIADO);
        break;
      case S5_VACIADO: vaciar(); break;
      case S6_FIN: case S7_FALLA:
        if (e.tecla == '*') reiniciar();          // RESET
        break;
    }
  }

  Salidas salidas() const {
    Salidas s;
    for (int c = 0; c < 3; c++) s.phi[c] = PHI_CARGA;     // en carga la corredera tapa el orificio
    s.phi[3] = PHI_G_CERRADA;
    s.motor = false;
    s.motor_pwm = 0.0f;
    s.alarma = false;
    if (estado_ >= S1_DOS_R && estado_ <= S3_DOS_B) s.phi[estado_ - S1_DOS_R] = phiCiclo();
    if (estado_ == S4_MEZCLA) { s.motor = true; s.motor_pwm = T.pwm_mezcla; }
    if (estado_ == S5_VACIADO) { s.phi[3] = phi_g_; s.motor = (fase_ == 1); s.motor_pwm = s.motor ? T.pwm_vaciado : 0.0f; }
    if (estado_ == S6_FIN) s.alarma = true;
    if (estado_ == S7_FALLA) s.alarma = ((ahora_ / 250) % 2) == 0;   // parpadeo 2 Hz
    return s;
  }

  // Consultas para la pantalla / el puerto serie
  Estado estado() const { return estado_; }
  Falla falla() const { return falla_; }
  int codigo() const { return codigo_; }
  int digitos() const { return digitos_; }
  int objetivo(int c) const { return objetivo_[c]; }
  int contadas(int c) const { return contadas_[c]; }
  int exceso(int c) const { return exceso_[c]; }
  uint32_t ciclos(int c) const { return ciclos_[c]; }

 private:
  Estado estado_;
  Falla falla_;
  int codigo_, digitos_;
  uint8_t objetivo_[3];
  int contadas_[3], exceso_[3];
  uint32_t ciclos_[3] = {0, 0, 0};
  uint32_t ahora_ = 0, t_estado_ = 0, t_fase_ = 0;
  int fase_;
  int vacios_;
  bool pepita_en_ciclo_ = false;
  float phi_g_;

  uint32_t transcurrido() const { return ahora_ - t_estado_; }
  uint32_t enFase() const { return ahora_ - t_fase_; }

  void entrar(Estado s) {
    estado_ = s;
    t_estado_ = ahora_;
    t_fase_ = ahora_;
    fase_ = 0;
    vacios_ = 0;
    pepita_en_ciclo_ = false;
    // Salta los colores que no aportan pepitas en esta receta
    if (estado_ >= S1_DOS_R && estado_ <= S3_DOS_B && objetivo_[estado_ - S1_DOS_R] == 0) entrar((Estado)(estado_ + 1));
  }

  void irFalla(Falla f) {
    falla_ = f;
    estado_ = S7_FALLA;
    t_estado_ = ahora_;
    fase_ = 0;
  }

  void esperaCodigo(const Entradas &e) {
    if (e.tecla >= '0' && e.tecla <= '9') {
      if (digitos_ >= 2) { codigo_ = 0; digitos_ = 0; }           // un tercer digito empieza de nuevo
      codigo_ = codigo_ * 10 + (e.tecla - '0');
      digitos_++;
    } else if (e.tecla == '*') {
      codigo_ = 0; digitos_ = 0;
    } else if (e.tecla == '#') {                                   // START
      if (!e.paro && calcularPepitas(codigo_, objetivo_)) {
        for (int c = 0; c < 3; c++) { contadas_[c] = 0; exceso_[c] = 0; ciclos_[c] = 0; }
        entrar(S1_DOS_R);
      } else {
        codigo_ = 0; digitos_ = 0;                                 // codigo invalido: se borra
      }
    }
  }

  // Ciclo de una pepita (fases):
  //   0 espera en carga: la pepita de abajo de la fila cae al bolsillo
  //   1 viaje a la descarga
  //   2 espera de caida (sale antes si el haz ya vio la pepita)
  //   3 vuelta a carga; al terminar se evalua el ciclo
  float phiCiclo() const {
    switch (fase_) {
      case 1: case 2: return PHI_DESCARGA;
      default: return PHI_CARGA;
    }
  }

  void sigFase() { fase_++; t_fase_ = ahora_; }

  void dosificar(int c) {
    switch (fase_) {
      case 0:
        if (enFase() >= T.llenado) sigFase();
        break;
      case 1:
        if (enFase() >= T.viaje) sigFase();
        break;
      case 2:
        if ((pepita_en_ciclo_ && enFase() >= T.tras_deteccion) || enFase() >= T.caida_max) sigFase();
        break;
      case 3:
        if (enFase() >= T.viaje) {
          ciclos_[c]++;
          if (pepita_en_ciclo_) vacios_ = 0;
          else if (++vacios_ >= MAX_VACIOS_SEGUIDOS) { irFalla(FALLA_TOLVA_VACIA); return; }
          pepita_en_ciclo_ = false;
          if (contadas_[c] >= objetivo_[c]) {
            entrar((Estado)(estado_ + 1));                         // color terminado: pasa al siguiente (la corredera queda en carga = cerrada)
          } else {
            fase_ = 0; t_fase_ = ahora_;                            // otro ciclo
          }
        }
        break;
    }
  }

  // Vaciado: fase 0 abre despacio, fase 1 mezclador empujando, fase 2 espera, fase 3 cierra despacio
  void vaciar() {
    switch (fase_) {
      case 0:
        if (enFase() >= T.paso_compuerta) {
          t_fase_ = ahora_;
          phi_g_ -= 1.5f;
          if (phi_g_ <= PHI_G_ABIERTA) { phi_g_ = PHI_G_ABIERTA; sigFase(); }
        }
        break;
      case 1:
        if (enFase() >= T.vaciado_mezclador) sigFase();
        break;
      case 2:
        if (enFase() >= T.vaciado_espera) sigFase();
        break;
      case 3:
        if (enFase() >= T.paso_compuerta) {
          t_fase_ = ahora_;
          phi_g_ += 1.5f;
          if (phi_g_ >= PHI_G_CERRADA) { phi_g_ = PHI_G_CERRADA; entrar(S6_FIN); }
        }
        break;
    }
  }
};

}  // namespace mz
