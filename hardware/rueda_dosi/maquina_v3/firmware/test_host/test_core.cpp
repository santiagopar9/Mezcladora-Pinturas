// Pruebas en computador de mezcladora_core.h (g++ -std=c++17 -Wall -Wextra).
// Se simula la maquina: cuando la corredera de un color llega a la descarga, con probabilidad P_LLENO
// habia una pepita en el bolsillo y el sensor IR la ve 60 ms despues. Se revisa cada milisegundo
// que nunca haya dos correderas fuera de carga, que el motor y la compuerta solo actuen cuando toca
// y que al final las pepitas contadas sean exactamente las pedidas.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <random>
#include "../dosificador_esp32/mezcladora_core.h"

using namespace mz;
static int fallos = 0;
#define CHECK(cond, ...) do { if (!(cond)) { fallos++; printf("  FALLA: " __VA_ARGS__); printf("\n"); } } while (0)

// Tabla esperada (mayor resto sobre las proporciones de la guia, 50 pepitas)
const int ESPERADO[11][3] = {{0,0,0},{50,0,0},{0,50,0},{0,0,50},{25,25,0},{0,25,25},{25,0,25},{38,12,0},{12,0,38},{12,38,0},{17,17,16}};

struct Resultado { uint32_t t_ms; int contadas[3]; Estado final; Falla falla; };

// Corre una receta completa. p_lleno = probabilidad de que el bolsillo llegue lleno.
// paro_en_ms > 0 pulsa PARO en ese instante. tolva_vacia_color = color cuya tolva esta vacia (-1 ninguno).
Resultado correr(int codigo, double p_lleno, uint32_t seed, uint32_t paro_en_ms = 0, int tolva_vacia_color = -1, bool verbose = false) {
  Mezcladora m;
  std::mt19937 rng(seed);
  std::uniform_real_distribution<double> U(0, 1);
  uint32_t t = 0;
  auto paso = [&](char tecla, bool paro, const uint8_t nuevas[3]) {
    Entradas e; e.tecla = tecla; e.paro = paro;
    for (int c = 0; c < 3; c++) e.pepitas_nuevas[c] = nuevas[c];
    m.tick(t, e);
    t++;
  };
  uint8_t cero[3] = {0, 0, 0};
  // teclear el codigo y START
  char buf[4]; snprintf(buf, sizeof buf, "%d", codigo);
  for (char *p = buf; *p; p++) { paso(*p, false, cero); paso(0, false, cero); }
  paso('#', false, cero);
  // estado de la maquina virtual
  float phi_ant[3] = {PHI_CARGA, PHI_CARGA, PHI_CARGA};
  int pendiente_color = -1; uint32_t pendiente_t = 0;
  while (t < 400000) {
    Salidas s = m.salidas();
    // 1) nunca dos correderas fuera de carga a la vez
    int abiertas = 0;
    for (int c = 0; c < 3; c++) if (s.phi[c] != PHI_CARGA) abiertas++;
    CHECK(abiertas <= 1, "solapamiento de correderas en t=%u", t);
    // 2) motor solo en mezcla o vaciado; compuerta solo se mueve en vaciado
    if (s.motor) CHECK(m.estado() == S4_MEZCLA || m.estado() == S5_VACIADO, "motor fuera de mezcla en t=%u", t);
    if (s.phi[3] != PHI_G_CERRADA) CHECK(m.estado() == S5_VACIADO, "compuerta abierta fuera de vaciado en t=%u", t);
    // 3) ninguna corredera abierta mientras la compuerta no esta cerrada
    if (s.phi[3] != PHI_G_CERRADA) CHECK(abiertas == 0, "corredera abierta con la compuerta abierta t=%u", t);
    // maquina virtual: al llegar a la descarga quizas cae una pepita
    for (int c = 0; c < 3; c++) {
      if (s.phi[c] == PHI_DESCARGA && phi_ant[c] != PHI_DESCARGA) {
        bool lleno = (c != tolva_vacia_color) && (U(rng) < p_lleno);
        if (lleno) { pendiente_color = c; pendiente_t = t + 200 + 60; }   // 200 ms de viaje del servo + 60 ms de caida
      }
      phi_ant[c] = s.phi[c];
    }
    uint8_t nuevas[3] = {0, 0, 0};
    if (pendiente_color >= 0 && t >= pendiente_t) { nuevas[pendiente_color] = 1; pendiente_color = -1; }
    bool paro = (paro_en_ms > 0 && t >= paro_en_ms && t < paro_en_ms + 50);
    paso(0, paro, nuevas);
    if (m.estado() == S6_FIN || m.estado() == S7_FALLA) break;
  }
  Resultado r{t, {m.contadas(0), m.contadas(1), m.contadas(2)}, m.estado(), m.falla()};
  if (verbose) printf("  codigo %2d: %6.1f s, contadas R%d G%d B%d, ciclos R%u G%u B%u\n", codigo, t / 1000.0,
                      r.contadas[0], r.contadas[1], r.contadas[2], m.ciclos(0), m.ciclos(1), m.ciclos(2));
  // el LED queda encendido hasta RESET
  if (r.final == S6_FIN) {
    for (int k = 0; k < 3000; k++) { Entradas e; m.tick(t++, e); CHECK(m.salidas().alarma, "LED apagado antes de RESET"); }
    Entradas e; e.tecla = '*'; m.tick(t++, e);
    CHECK(m.estado() == S0_ESPERA && !m.salidas().alarma, "RESET no vuelve a S0");
  }
  return r;
}

int main() {
  printf("Prueba 1: calculo de pepitas por receta (suma 50)\n");
  for (int k = 1; k <= 10; k++) {
    uint8_t n[3];
    CHECK(calcularPepitas(k, n), "codigo %d rechazado", k);
    CHECK(n[0] + n[1] + n[2] == N_TOTAL, "codigo %d suma %d", k, n[0] + n[1] + n[2]);
    for (int c = 0; c < 3; c++) CHECK(n[c] == ESPERADO[k][c], "codigo %d color %d: %d (esperado %d)", k, c, n[c], ESPERADO[k][c]);
    // error contra la proporcion ideal, en pepitas
    double suma = PROPORCION[k][0] + PROPORCION[k][1] + PROPORCION[k][2];
    for (int c = 0; c < 3; c++) CHECK(std::fabs(n[c] - N_TOTAL * PROPORCION[k][c] / suma) < 1.0, "codigo %d error >= 1 pepita", k);
    printf("  %2d -> R%2d G%2d B%2d\n", k, n[0], n[1], n[2]);
  }
  uint8_t n[3];
  CHECK(!calcularPepitas(0, n) && !calcularPepitas(11, n), "acepta codigos invalidos");

  printf("Prueba 2: las 10 recetas con 10%% de ciclos vacios (margen: la simulacion fisica dio 0%%)\n");
  for (int k = 1; k <= 10; k++) {
    Resultado r = correr(k, 0.90, 100 + k, 0, -1, true);
    CHECK(r.final == S6_FIN, "codigo %d no llega a FIN (estado %d, falla %d)", k, r.final, r.falla);
    for (int c = 0; c < 3; c++) CHECK(r.contadas[c] == ESPERADO[k][c], "codigo %d color %d contadas %d", k, c, r.contadas[c]);
  }

  printf("Prueba 3: 200 lotes aleatorios con llenado del 70%% (nunca se pasa ni se queda corto)\n");
  int ok = 0;
  for (int i = 0; i < 200; i++) {
    int k = 1 + i % 10;
    Resultado r = correr(k, 0.70, 1000 + i);
    bool bien = r.final == S6_FIN;
    for (int c = 0; c < 3; c++) bien = bien && r.contadas[c] == ESPERADO[k][c];
    ok += bien;
  }
  CHECK(ok == 200, "solo %d de 200 lotes exactos", ok);
  printf("  %d de 200 lotes exactos\n", ok);

  printf("Prueba 4: PARO a mitad de la dosificacion\n");
  Resultado r = correr(10, 0.9, 7, 15000);
  CHECK(r.final == S7_FALLA && r.falla == FALLA_PARO, "PARO no lleva a FALLA");

  printf("Prueba 5: tolva verde vacia en el amarillo (codigo 4)\n");
  r = correr(4, 0.9, 8, 0, 1);
  CHECK(r.final == S7_FALLA && r.falla == FALLA_TOLVA_VACIA, "no detecta la tolva vacia");
  CHECK(r.contadas[0] == 25 && r.contadas[1] == 0, "conteos raros con tolva vacia");

  printf("Prueba 6: codigo invalido (0, 11, 99) no arranca\n");
  for (const char *cod : {"0", "11", "99"}) {
    Mezcladora m; uint32_t t = 0;
    for (const char *p = cod; *p; p++) { Entradas e; e.tecla = *p; m.tick(t++, e); }
    Entradas e; e.tecla = '#'; m.tick(t++, e);
    CHECK(m.estado() == S0_ESPERA, "arranca con codigo %s", cod);
  }

  printf("Prueba 7: PARO mantenido impide START\n");
  {
    Mezcladora m; uint32_t t = 0;
    Entradas e; e.tecla = '4'; m.tick(t++, e);
    Entradas e2; e2.tecla = '#'; e2.paro = true; m.tick(t++, e2);
    CHECK(m.estado() == S0_ESPERA, "arranca con PARO pulsado");
  }

  printf(fallos ? "\nRESULTADO: %d FALLAS\n" : "\nRESULTADO: todas las pruebas pasan\n", fallos);
  return fallos ? 1 : 0;
}
