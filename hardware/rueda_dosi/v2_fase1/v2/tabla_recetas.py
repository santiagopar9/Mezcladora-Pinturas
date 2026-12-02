# -*- coding: utf-8 -*-
# Cantidades enteras por receta para varios escenarios de masa por pepita. Las masas NO estan medidas: son escenarios de calculo.
import params_v2 as P

ESC = [
    ("A. las tres pepitas 0,010 g (lectura puntual)", (0.010, 0.010, 0.010)),
    ("B. las tres pepitas 0,040 g (hipotetico, si la lectura fue de resolucion)", (0.040, 0.040, 0.040)),
    ("C. masas distintas por color (ilustrativo): R 0,010 / G 0,012 / B 0,009", (0.010, 0.012, 0.009)),
    ("D. pepitas pesadas (hipotetico): 0,18 g las tres", (0.18, 0.18, 0.18)),
]
for nom, m in ESC:
    print("### %s\n" % nom)
    print("| receta | proporcion R:G:B | cantidades (R,G,B) | total | masa (g) | error de masa (g) | proporcion | cumple 5,00 +-0,10 g |")
    print("|---|---|---|---|---|---|---|---|")
    for r in P.RECETAS:
        c = P.cantidades(m, r)
        print("| %s | %d:%d:%d | %s | %d | %.3f | %+.3f | %s | %s |" % (r[0], *r[1], c["n"], c["total"], c["masa"], c["err"], c["estado"], "si" if c["cumple_masa"] else "NO"))
    print()
print("Regla: con proporcion EXACTA el paso minimo de masa de una receta es (suma de sus partes) x masa media por pepita.")
print("La ventana de masa mide 0,20 g: siempre hay un conteo exacto dentro de ella si ese paso es <= 0,20 g.")
print("Las recetas 75/25, 25/75 y 25/0/75 tienen 4 partes: exigen masa media <= 0,05 g por pepita; el gris tiene 3 partes: <= 0,067 g.")
