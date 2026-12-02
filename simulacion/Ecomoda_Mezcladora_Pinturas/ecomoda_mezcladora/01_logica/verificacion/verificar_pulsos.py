#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verificar_pulsos.py - Verificación numérica de la Fase 2 (Nicolás Mora).

Validaciones independientes (todas deben pasar):
  V1. Tabla de pulsos: cada una de las 10 filas suma 20 pulsos = 5.00 ml, y la
      tabla de specs/00_PROYECTO_ECOMODA.md coincide con RECETAS de fsm_core.h.
  V2. Simulación de la FSM REAL (fsm_core.h compilado con g++): pulsos por
      canal, anchos, periodos, cero solapamiento, orden R-G-B, motor y alarma.
  V3. Fórmulas analíticas de tiempo contra los tiempos simulados.
Uso:  python3 verificar_pulsos.py   (desde cualquier carpeta)
No modifica ningún archivo del proyecto. Todo el tiempo es SIMULADO.
"""
import os, re, subprocess, sys, tempfile
from collections import defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
HDR = os.path.join(RAIZ, "03_electronica", "firmware", "fsm_core.h")
SPEC = os.path.join(RAIZ, "specs", "00_PROYECTO_ECOMODA.md")
CPP = os.path.join(AQUI, "sim_tiempos.cpp")
NOMBRES = {1:"Rojo",2:"Verde",3:"Azul",4:"Amarillo",5:"Cian",6:"Magenta",
           7:"Naranja",8:"Morado",9:"Verde claro",10:"Gris"}
fallos = []
def chk(cond, msg):
    if not cond: fallos.append(msg); print("  FALLO:", msg)

# ---------- V1: tabla de pulsos ------------------------------------------
txt = open(HDR, encoding="utf-8").read()
filas = re.findall(r"\{(\d+),\s*(\d+),\s*(\d+)\},\s*//\s*(\d+)", txt)
rec_h = {int(c): tuple(int(x) for x in f[:3]) for f in filas for c in [f[3]] if int(c) >= 1}
chk(len(rec_h) == 10, "fsm_core.h no tiene 10 recetas")
T_ON = int(re.search(r"T_ON_MS\s*=\s*(\d+)", txt).group(1))
T_OFF = int(re.search(r"T_OFF_MS\s*=\s*(\d+)", txt).group(1))
T_MIX = int(re.search(r"T_MEZCLA_MS\s*=\s*(\d+)", txt).group(1))
PUL = int(re.search(r"PULSOS_POR_LOTE\s*=\s*(\d+)", txt).group(1))

rec_s = {}
for ln in open(SPEC, encoding="utf-8"):
    m = re.match(r"\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|"
                 r"\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|", ln)
    if m:
        c = int(m.group(1)); p = tuple(int(m.group(i)) for i in (3,4,5))
        ml = tuple(float(m.group(i)) for i in (6,7,8)); tot = float(m.group(9))
        rec_s[c] = (p, ml, tot)
chk(len(rec_s) == 10, "la tabla de specs no tiene 10 filas")
print("V1. Tabla de pulsos (PULSOS_POR_LOTE = %d)" % PUL)
print(" cod | color       |  R  G  B | suma | ml (0.25/pulso) | specs=header")
for c in range(1, 11):
    r = rec_h[c]; s = sum(r)
    ml = tuple(x*0.25 for x in r)
    chk(s == 20, "codigo %d: suma %d != 20" % (c, s))
    chk(abs(sum(ml) - 5.0) < 1e-9, "codigo %d: ml != 5.00" % c)
    chk(rec_s[c][0] == r, "codigo %d: specs distinto de header" % c)
    chk(all(abs(a-b) < 1e-9 for a, b in zip(rec_s[c][1], ml)), "codigo %d: ml de specs no cuadra" % c)
    chk(abs(rec_s[c][2]-5.0) < 1e-9, "codigo %d: total specs != 5.00" % c)
    print(" %3d | %-11s | %2d %2d %2d |  %2d  | %.2f %.2f %.2f   | %s" %
          (c, NOMBRES[c], r[0], r[1], r[2], s, ml[0], ml[1], ml[2], "OK" if rec_s[c][0]==r else "NO"))
tot_col = [sum(rec_h[c][i] for c in rec_h) for i in range(3)]
print(" Suma por columna (10 recetas, una vez cada una): R=%d G=%d B=%d total=%d (esperado 200)"
      % (tot_col[0], tot_col[1], tot_col[2], sum(tot_col)))
chk(sum(tot_col) == 200, "suma de columnas != 200")
print(" Parametros leidos de fsm_core.h: T_ON=%d ms, T_OFF=%d ms, T_MEZCLA=%d ms" % (T_ON, T_OFF, T_MIX))

# ---------- V2: simulación de la FSM real ---------------------------------
exe = os.path.join(tempfile.mkdtemp(), "sim_tiempos")
r = subprocess.run(["g++", "-std=c++17", "-Wall", "-Wextra", "-o", exe, CPP],
                   capture_output=True, text=True)
if r.returncode != 0:
    print(r.stderr); sys.exit("no compila sim_tiempos.cpp")
out = subprocess.run([exe], capture_output=True, text=True).stdout.strip().splitlines()[1:]
ev = defaultdict(list)
for ln in out:
    a = [int(x) for x in ln.split(",")]
    ev[a[0]].append(a[1:])          # t, estado, r, g, b, motor, alarma
CAN = ["R", "G", "B"]
print("\nV2. Simulación de la FSM real (paso 1 ms, START en t = 1 ms)")
resumen = {}
for c in range(1, 11):
    e = ev[c]
    ints = {k: [] for k in ["R","G","B","M","A"]}     # intervalos (subida, bajada)
    abierto = {}
    for t, est, *sal in e:
        for k, v in zip(["R","G","B","M","A"], sal):
            if v and k not in abierto: abierto[k] = t
            if (not v) and k in abierto: ints[k].append((abierto.pop(k), t))
    for k, t0 in abierto.items(): ints[k].append((t0, None))   # sigue en 1 al final
    estados = []
    for t, est, *_ in e:
        if not estados or estados[-1] != est: estados.append(est)
    t_s1 = [t for t, est, *_ in e if est == 1][0]
    for i, k in enumerate(CAN):
        chk(len(ints[k]) == rec_h[c][i], "cod %d canal %s: pulsos %d != %d" % (c, k, len(ints[k]), rec_h[c][i]))
        for (a, b) in ints[k]:
            chk(b - a == T_ON, "cod %d canal %s: ancho %s != T_ON" % (c, k, b - a))
        for (a1, _), (a2, _) in zip(ints[k], ints[k][1:]):
            chk(a2 - a1 == T_ON + T_OFF, "cod %d canal %s: periodo != T_ON+T_OFF" % (c, k))
    # solapamiento: ningún instante con dos canales en 1 (comparación de intervalos)
    todos = sorted([(a, b, k) for k in CAN for (a, b) in ints[k]])
    for (a1, b1, k1), (a2, b2, k2) in zip(todos, todos[1:]):
        chk(b1 <= a2, "cod %d: solapamiento %s/%s" % (c, k1, k2))
    # orden R -> G -> B y separación mínima entre canales distintos
    orden = [k for _, _, k in todos]
    chk(orden == sorted(orden, key="RGB".index), "cod %d: orden de canales no es R-G-B" % c)
    sep = min([a2 - b1 for (a1,b1,k1),(a2,b2,k2) in zip(todos,todos[1:]) if k1 != k2] or [None]) \
          if any(k1 != k2 for (_,_,k1),(_,_,k2) in zip(todos,todos[1:])) else None
    if sep is not None: chk(sep == T_OFF, "cod %d: separación entre canales != T_OFF" % c)
    t_ini = todos[0][0]                       # primera subida de un dosificador
    t_fin_dos = todos[-1][1] + T_OFF          # última bajada + pausa final
    (m0, m1) = ints["M"][0]; (a0, _) = ints["A"][0]
    chk(m0 == t_fin_dos, "cod %d: motor no arranca al terminar dosificación" % c)
    chk(m1 - m0 == T_MIX, "cod %d: motor != T_MEZCLA" % c)
    chk(a0 == m1, "cod %d: alarma no sigue al motor" % c)
    chk(ints["A"][0][1] is None, "cod %d: alarma no permanece" % c)
    # V3: fórmula analítica
    chk(t_fin_dos - t_ini == PUL * (T_ON + T_OFF), "cod %d: t_dosif != 20*(T_ON+T_OFF)" % c)
    chk(a0 - t_ini == PUL * (T_ON + T_OFF) + T_MIX, "cod %d: t_total != 20*(T_ON+T_OFF)+T_MIX" % c)
    resumen[c] = (t_s1, t_ini, t_fin_dos, m0, m1, a0, estados, sep)
print(" cod | t(S1) | 1a subida | fin dosif | motor ON  | motor OFF | alarma ON | separación | ruta de estados")
for c in range(1, 11):
    t_s1, t_ini, fd, m0, m1, a0, est, sep = resumen[c]
    print(" %3d | %5d | %9d | %9d | %9d | %9d | %9d | %10s | %s" %
          (c, t_s1, t_ini, fd, m0, m1, a0, "-" if sep is None else "%d ms" % sep,
           "S0>" + ">".join("S%d" % s for s in est[1:])))

# ---------- V3: tiempos analíticos y tiempo abierto por color --------------
print("\nV3. Formulas: t_dosif = 20*(T_ON+T_OFF) = %d ms; t_lote = t_dosif + T_MEZCLA = %d ms"
      % (PUL*(T_ON+T_OFF), PUL*(T_ON+T_OFF)+T_MIX))
print(" Tiempo ABIERTO por color (n*T_ON, con T_ON supuesto) y pulsos acumulados:")
for c in range(1, 11):
    r_ = rec_h[c]
    print("  cod %2d: " % c + "  ".join("%s %2d pulsos = %5d ms" % (CAN[i], r_[i], r_[i]*T_ON) for i in range(3)))
print(" Peor caso por canal en un lote: %d pulsos = %d ms abierto" %
      (max(max(v) for v in rec_h.values()), max(max(v) for v in rec_h.values())*T_ON))

print("\nRESULTADO:", "TODAS LAS VERIFICACIONES PASARON" if not fallos else "%d FALLO(S)" % len(fallos))
sys.exit(1 if fallos else 0)
