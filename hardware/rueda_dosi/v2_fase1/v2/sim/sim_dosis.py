# -*- coding: utf-8 -*-
"""
Simulacion cinematica de una dosis de N pepitas (y del caso N+1) en un modulo dosificador.
Clasificacion: ESTIMADO POR CALCULO / SIMULACION CON SUPUESTOS DECLARADOS. No sustituye la prueba con la rueda impresa.

Modelo:
 - La rueda gira a velocidad constante w = f_hs * (360/4096) grados/s (28BYJ-48 en medios pasos, reduccion nominal 1/64).
 - Cada alveolo empieza a liberar su pepita cuando su centro entra en el intervalo de descarga (a 'pitch' grados del anterior).
 - La pepita tarda tau en caer hasta el sensor de paso G_in (media y dispersion supuestas, calculadas desde la altura de caida).
 - El controlador cuenta cada deteccion; al llegar a N emite la orden de parada; la rueda sigue girando durante la latencia del
   controlador y los pasos que ya estaban en la cola del motor (cola + rampa).
 - Excedente = pepitas liberadas - N. Una pepita N+1 se libera si su inicio de liberacion ocurre antes de la parada.
 - Errores de conteo: no detectada (p_miss) o contada dos veces (p_extra).
"""
import math, os, sys
import numpy as np

PITCH = 9.0
STEP_DEG = 360.0 / 4096.0                  # medio paso, reduccion nominal (la real puede diferir ~0,5 %)
G = 9.81


def tau_caida(h_mm):
    return math.sqrt(2.0 * h_mm * 1e-3 / G)


# geometria del cupon A (R_C=38,8; w=4,9; D=4,25): asiento a R_C - w/2 + D/2, sensor 10 mm bajo la pared exterior del aro
R_C, W, D = 38.8, 4.9, 4.25
R_O = (R_C - W / 2 + D + 0.45) + 0.25 + 4.0
SEAT = R_C - W / 2 + D / 2
H_CAIDA = (R_O + 10.0) - SEAT
TAU_MED = tau_caida(H_CAIDA)               # s
TAU_SIG = 0.015                            # s: dispersion supuesta (rebote en la ventana, salida del alveolo)
T_LAT = 0.001                              # s: latencia sensor + controlador (supuesta, 1 ms)

MARGEN_SEG = 2.0                           # grados de margen de seguridad en el aparcamiento (juego del acople + tolerancia de pasos)


def margen_N1(f_hs, pasos_cola, tau=None, t_lat=T_LAT):
    """Margen angular (grados) entre la parada y el inicio de liberacion de la pepita N+1. Debe ser > MARGEN_SEG."""
    tau = TAU_MED if tau is None else tau
    w = f_hs * STEP_DEG
    avance = w * (tau + t_lat) + pasos_cola * STEP_DEG
    return PITCH - avance, avance


def mc(N, f_hs, pasos_cola, p_miss=0.0, p_extra=0.0, trials=20000, seed=1, tau_sig=TAU_SIG, t_lat=T_LAT, masa=0.01):
    rng = np.random.default_rng(seed)
    w = f_hs * STEP_DEG
    dt = PITCH / w                                           # s entre liberaciones de alveolos consecutivos
    K = N + 8
    k = np.arange(K)
    t_rel = k[None, :] * dt                                  # inicio de liberacion del alveolo k
    tau = np.clip(rng.normal(TAU_MED, tau_sig, size=(trials, K)), 0.02, None)
    det = t_rel + tau
    miss = rng.random((trials, K)) < p_miss
    extra = rng.random((trials, K)) < p_extra
    inc = (~miss).astype(int) + extra.astype(int)
    C = np.cumsum(inc, axis=1)
    alcanzo = C >= N
    kstar = np.argmax(alcanzo, axis=1)                        # primer evento que llega al conteo N
    ok = alcanzo[np.arange(trials), kstar]
    d_stop = det[np.arange(trials), kstar] + t_lat + pasos_cola / f_hs
    liberadas = np.sum(t_rel <= d_stop[:, None], axis=1)
    s = liberadas - N
    s[~ok] = 999
    return dict(N=N, f=f_hs, cola=pasos_cola, p_miss=p_miss, p_extra=p_extra,
                P0=float(np.mean(s == 0)), P1=float(np.mean(np.abs(s) <= 1)), Pmasa=float(np.mean(np.abs(s * masa) <= 0.10)),
                media=float(np.mean(s[ok])), max=int(np.max(s[ok])), min=int(np.min(s[ok])), w=w, dt=dt, t_dosis=N * dt)


if __name__ == "__main__":
    print("altura de caida hasta el sensor: %.1f mm -> tau medio %.1f ms (dispersion supuesta %.0f ms)" % (H_CAIDA, TAU_MED * 1e3, TAU_SIG * 1e3))
    print()
    print("## A. Margen angular hasta que se libere la pepita N+1 (grados). Necesita > %.1f para aparcar con seguridad" % MARGEN_SEG)
    print("| medios pasos/s | pepitas/s | velocidad (deg/s) | pasos en cola | margen nominal | margen con tau + 3 sigma + 30 ms | estado |")
    print("|---|---|---|---|---|---|---|")
    tau_peor = TAU_MED + 3 * TAU_SIG + 0.030
    for f in (100, 200, 300, 500, 800, 1000):
        for cola in (2, 10, 50):
            mn, av = margen_N1(f, cola)
            mp, _ = margen_N1(f, cola, tau=tau_peor)
            est = "ok" if mp > MARGEN_SEG else ("justo" if mp > 0 else "LIBERA N+1")
            print("| %d | %.2f | %.1f | %d | %.2f | %.2f | %s |" % (f, f * STEP_DEG / PITCH, f * STEP_DEG, cola, mn, mp, est))
    print()
    print("## B. Monte Carlo (20000 dosis por fila): excedente = pepitas liberadas - N")
    print("| N | medios pasos/s | cola | p_no_detect | p_doble_cuenta | P(exacto N) | P(|exc|<=1) | P(masa dentro de +-0,10 g, m=0,01) | media | min | max | tiempo de dosis (s) |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for N in (125, 500):
        masa = 5.0 / N
        for f in (200, 500, 800):
            for cola in (2, 10, 50):
                for pm, pe in ((0.0, 0.0), (0.005, 0.002)):
                    r = mc(N, f, cola, p_miss=pm, p_extra=pe, masa=masa)
                    print("| %d | %d | %d | %.3f | %.3f | %.3f | %.3f | %.3f | %+.2f | %+d | %+d | %.0f |" % (
                        N, f, cola, pm, pe, r["P0"], r["P1"], r["Pmasa"], r["media"], r["min"], r["max"], r["t_dosis"]))
