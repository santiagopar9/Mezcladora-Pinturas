# Diagnostico: recrea la union prismatica de compuerta_1 y mide hacia donde se mueve de verdad al cambiar la dimension.
import math
E = ENS
n = "compuerta_1"
E.poner(n, E.esperada[n])
ok = E.prismatica(n, "carcasa_1", "Right", "Top", "Front", "Dist_compuerta_1")
print("prismatica", ok)
f = open("diag_gate.txt", "w")
def w(*a):
    f.write(" ".join(str(x) for x in a) + "\n"); f.flush()
w("ok", ok, "base", E.base.get("Dist_compuerta_1"), "uniones", E.nombres_union[-6:])
p0 = E.leer(n)
w("carcasa_1", [round(x, 5) for x in E.leer("carcasa_1")])
w("gate ini", [round(x, 5) for x in p0])
for v in (0.002, -0.002, 0.004, 0.0):
    d = E.asm.Parameter("D1@Dist_compuerta_1")
    d.SystemValue = v
    E.rebuild()
    p = E.leer(n)
    w("dim", v, "leida", d.SystemValue, "delta t", [round((p[9 + k] - p0[9 + k]) * 1e3, 4) for k in range(3)], "rot igual", all(abs(p[k] - p0[k]) < 1e-6 for k in range(9)))
f.close()
print("FIN diag_gate")
