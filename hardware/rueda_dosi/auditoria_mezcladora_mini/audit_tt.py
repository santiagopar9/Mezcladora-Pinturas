# Holguras alrededor del motor TT (envolvente del CAD) y de otras zonas criticas: distancia minima entre solidos.
import math, cadquery as cq, mini_def as D, build_cq as B, ens_cq as E
p = D.params(); S = {k: B.construir(v) for k, v in B.piezas(p).items()}
L = dict(E.mundo(p, S))
print("TT envolvente CAD: L=%.1f W=%.1f H=%.1f, eje a %.1f del extremo, eje D%.1f planos %.1f largo %.1f; tapa del motor z=%.1f, fondo del vaso z=%.1f" % (
    p.M_L, p.M_W, p.M_H, p.M_EJE_X, p.M_D_EJE, p.M_PLANOS, p.M_L_EJE, p.Z_MT, p.Z_VB))
for k in ("vaso", "base", "ducto", "deck4", "barra", "sg90_barra", "copa", "pata_0", "pata_1", "pata_2", "pata_3", "poste_0", "poste_1", "poste_2", "poste_3"):
    print("  TT - %-12s distancia minima %.2f mm" % (k, L["tt"].distance(L[k])))
for a, b in (("mezclador", "vaso"), ("mezclador", "embudo"), ("embudo", "vaso"), ("sensor_0", "embudo"), ("barra", "vaso"), ("sg90_barra", "deck4")):
    print("  %s - %s: %.2f mm" % (a, b, L[a].distance(L[b])))
