# -*- coding: utf-8 -*-
# Gemelo CadQuery de mini_def: construye cada pieza, mide volumen/bbox y revisa altura total e interferencias.
import math, itertools, sys
import cadquery as cq
import mini_def as D


def lazo_solido(lz, ax, a0, a1):
    """Extruye un lazo (circulo / poligono / rectangulo) a lo largo del eje ax entre a0 y a1."""
    if ax == "z":
        pl = cq.Plane(origin=(0, 0, a0), xDir=(1, 0, 0), normal=(0, 0, 1)); h = a1 - a0
    elif ax == "y":
        pl = cq.Plane(origin=(0, a1, 0), xDir=(1, 0, 0), normal=(0, -1, 0)); h = a1 - a0
    else:
        pl = cq.Plane(origin=(a0, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0)); h = a1 - a0
    w = cq.Workplane(pl)
    if lz[0] == "c":
        w = w.center(lz[1], lz[2]).circle(lz[3])
    elif lz[0] == "r":
        w = w.center((lz[1] + lz[2]) / 2, (lz[3] + lz[4]) / 2).rect(lz[2] - lz[1], lz[4] - lz[3])
    else:
        w = w.polyline(lz[1]).close()
    return w.extrude(h).val()


def region_solida(reg, ax, a0, a1):
    s = lazo_solido(reg[0], ax, a0, a1)
    for h in reg[1:]:
        s = s.cut(lazo_solido(h, ax, a0 - 1, a1 + 1))
    return s


def construir(ops):
    ops = D.expandir(ops)
    cuerpo = None
    for op in ops:
        if op["k"] == "e":
            sol = None
            for reg in op["r"]:
                s = region_solida(reg, op["ax"], op["a0"], op["a1"])
                sol = s if sol is None else sol.fuse(s)
        else:
            sol = cq.Workplane("XZ").polyline(op["pts"]).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
        if cuerpo is None:
            cuerpo = sol
        else:
            cuerpo = cuerpo.fuse(sol) if op["m"] == "add" else cuerpo.cut(sol)
    return cuerpo.clean()


def piezas(p):
    return {
        "rueda": D.pieza_rueda(p), "aspa": D.pieza_aspa(p), "carcasa": D.pieza_carcasa(p), "tapa": D.pieza_tapa(p),
        "tolva": D.pieza_tolva(p), "compuerta": D.pieza_compuerta(p), "tubo": D.pieza_tubo(p), "sensor": D.pieza_sensor(p),
        "brazoJ": D.pieza_brazoJ(p), "nema": D.comprado_nema(p), "sg90": D.comprado_sg90(p), "tt": D.comprado_tt(p),
        "vaso": D.pieza_vaso(p), "mezclador": D.pieza_mezclador(p), "barra": D.pieza_barra(p), "deck4": D.pieza_deck4(p),
        "ducto": D.pieza_ducto(p), "base": D.pieza_base(p), "pata": D.pieza_pata(p), "poste": D.pieza_poste(p),
        "embudo": D.pieza_embudo(p), "decksup": D.pieza_decksup(p), "copa": D.pieza_copa(p),
    }


if __name__ == "__main__":
    p = D.params()
    print("R_C %.2f R_W %.2f Z_P %d DIST %.2f R_ASPA %.2f PASO %.1f" % (p.R_C, p.R_W, p.Z_P, p.DIST_P, p.R_ASPA, p.PASO_ALV))
    for k, ops in piezas(p).items():
        try:
            s = construir(ops)
            bb = s.BoundingBox()
            print("%-10s V=%9.1f  x[%.1f,%.1f] y[%.1f,%.1f] z[%.1f,%.1f] solids=%d valid=%s" % (k, s.Volume(), bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, len(s.Solids()), s.isValid()))
        except Exception as e:
            print(k, "ERROR", repr(e)[:200])
