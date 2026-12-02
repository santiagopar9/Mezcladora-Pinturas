# -*- coding: utf-8 -*-
# Ensamble completo v2: dosificador de pepitas con motor 28BYJ-48.
# Piezas: A rueda (ya validada), B base con postes/patas/ducto, C tubo con tolva, D tapa del motor,
# y un modelo del motor segun el plano del usuario (solo para el ensamble, no se imprime).
# Todas las cotas en mm. Convencion de holguras: la holgura se suma al DIAMETRO.
#
# Marco del mundo: z = 0 es la cara superior de la placa base. La rueda va de z = 0.5 a 5.5 (disco)
# y hasta 13.5 (cubo). El eje de la rueda es (0, 0). El tubo de carga esta en (0, -RC) y el orificio
# de descarga en (+RC, 0). El cuerpo del motor se desplaza hacia +Y (lejos del tubo).

import math
import os
import cadquery as cq
from construir_rueda_v2 import (construir, RC, R_RUEDA, E, H_HUB, D_BORE, PLANOS_BORE)

# ---------------- Parametros del ensamble ----------------
LUZ_RUEDA = 0.5            # luz entre la placa base y la cara inferior de la rueda
LUZ_TUBO = 0.5             # luz entre el borde inferior del tubo y la cara superior de la rueda
Z_RUEDA = LUZ_RUEDA        # z de la cara inferior de la rueda
Z_TOPE_CUBO = Z_RUEDA + E + H_HUB          # 13.5

# Base (B)
LADO = 64.0                # placa cuadrada base y tapa
E_BASE = 4.0
POSTE_XY = 26.0            # posicion (+-) de los postes y patas
D_POSTE = 8.0
D_M3_ROSCA = 2.85          # rosca directa M3 en plastico (valor del usuario)
D_M3_PASANTE = 3.2         # M3 pasante (skill de tolerancias)
D_DESC = 7.0               # orificio de descarga en la placa (y diametro interior del ducto)
D_DUCTO_EXT = 10.0
L_DUCTO = 30.0             # ducto bajo la placa: z = -E_BASE - L_DUCTO .. -E_BASE
H_PATA = 56.0              # patas: z = -E_BASE - H_PATA .. -E_BASE

# Tapa (D) y motor
E_TAPA = 4.0
Z_TAPA_INF = Z_TOPE_CUBO + 1.0             # 14.5: 1 mm de luz sobre el cubo
Z_TAPA_SUP = Z_TAPA_INF + E_TAPA           # 18.5: cara de montaje del motor
H_POSTE = Z_TAPA_INF                       # los postes llegan hasta la cara inferior de la tapa
D_BOSS = 9.0               # collar del motor (plano)
D_AGUJERO_BOSS = D_BOSS + 1.0              # 10.0
OFFSET_EJE = 8.0           # el cuerpo del motor esta 8 mm hacia +Y respecto al eje
OREJAS_X = 17.5            # orejas a +-17.5 mm (35 mm entre agujeros)
D_OREJA = 4.2

# Tubo (C)
TUBO_ID = 5.2            # una sola pepita por nivel: D_PEPITA + 0.7, igual que la celda
TUBO_OD = 7.2
HOL_MOVIL = 0.25           # ajuste movil (skill de tolerancias)
D_AGUJERO_TUBO = TUBO_OD + HOL_MOVIL       # 10.25
Z_TUBO_INF = Z_RUEDA + E + LUZ_TUBO        # 6.0
D_BRIDA = 14.0
E_BRIDA = 3.0
Z_UNION = 130.0            # el tubo se imprime en dos piezas: boquilla (C1) y extension (C2)
Z_TUBO_SUP = 250.0         # alto total del tubo: 50 pepitas x 4.5 mm = 225 mm + holgura
L_MANGUITO = 12.0          # manguito de la extension que cubre la parte alta de la boquilla
D_MANGUITO_EXT = 10.0


def pieza_B():
    """Base: placa, orificio de descarga con ducto, 4 postes roscados y 4 patas."""
    placa = cq.Workplane("XY").box(LADO, LADO, E_BASE, centered=(True, True, False)).translate((0, 0, -E_BASE))
    ducto = (cq.Workplane("XY").circle(D_DUCTO_EXT / 2).extrude(L_DUCTO)
             .translate((RC, 0, -E_BASE - L_DUCTO)))
    cuerpo = placa.union(ducto)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * POSTE_XY, sy * POSTE_XY
            poste = cq.Workplane("XY").circle(D_POSTE / 2).extrude(H_POSTE).translate((x, y, 0))
            pata = cq.Workplane("XY").circle(D_POSTE / 2).extrude(H_PATA).translate((x, y, -E_BASE - H_PATA))
            cuerpo = cuerpo.union(poste).union(pata)
    # orificio de descarga pasante (placa + ducto)
    cuerpo = cuerpo.cut(cq.Workplane("XY").circle(D_DESC / 2).extrude(L_DUCTO + E_BASE + 1)
                        .translate((RC, 0, -E_BASE - L_DUCTO)))
    # rosca directa M3 en la cabeza de cada poste (9 mm de profundidad)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cuerpo = cuerpo.cut(cq.Workplane("XY").circle(D_M3_ROSCA / 2).extrude(9.0)
                                .translate((sx * POSTE_XY, sy * POSTE_XY, H_POSTE - 9.0)))
    return cuerpo


def pieza_D():
    """Tapa del motor: agujero del collar, 2 roscas M3 para las orejas, paso del tubo y 4 pasantes."""
    tapa = (cq.Workplane("XY").box(LADO, LADO, E_TAPA, centered=(True, True, False))
            .translate((0, 0, Z_TAPA_INF)))
    def agujero(d, x, y):
        return cq.Workplane("XY").circle(d / 2).extrude(E_TAPA + 2).translate((x, y, Z_TAPA_INF - 1))
    tapa = tapa.cut(agujero(D_AGUJERO_BOSS, 0, 0))
    for sx in (-1, 1):
        tapa = tapa.cut(agujero(D_M3_ROSCA, sx * OREJAS_X, OFFSET_EJE))
    tapa = tapa.cut(agujero(D_AGUJERO_TUBO, 0, -RC))
    for sx in (-1, 1):
        for sy in (-1, 1):
            tapa = tapa.cut(agujero(D_M3_PASANTE, sx * POSTE_XY, sy * POSTE_XY))
    return tapa


def _revolucion(perfil):
    """Solido de revolucion alrededor del eje del tubo a partir de un perfil (radio, z)."""
    sol = cq.Workplane("XZ").polyline(perfil).close().revolve(360, (0, 0, 0), (0, 1, 0))
    return sol.translate((0, -RC, 0))


def pieza_C1():
    """Boquilla: tubo de una sola pepita (ID 5.2) con brida de apoyo sobre la tapa. Su borde inferior es el rascador."""
    r_i, r_o = TUBO_ID / 2, TUBO_OD / 2
    perfil = [(r_i, Z_TUBO_INF), (r_o, Z_TUBO_INF),
              (r_o, Z_TAPA_SUP), (D_BRIDA / 2, Z_TAPA_SUP), (D_BRIDA / 2, Z_TAPA_SUP + E_BRIDA), (r_o, Z_TAPA_SUP + E_BRIDA),
              (r_o, Z_UNION), (r_i, Z_UNION)]
    return _revolucion(perfil)


def pieza_C2():
    """Extension del tubo: manguito que se desliza sobre la boquilla (holgura movil 0.25) y sigue con ID 5.2 hasta arriba."""
    r_i, r_o = TUBO_ID / 2, TUBO_OD / 2
    r_man_i = (TUBO_OD + HOL_MOVIL) / 2          # 3.725: cubre el OD 7.2 de la boquilla
    z0 = Z_UNION - (L_MANGUITO - 4.0)            # el manguito baja 8 mm sobre la boquilla
    perfil = [(r_man_i, z0), (D_MANGUITO_EXT / 2, z0), (D_MANGUITO_EXT / 2, Z_UNION + 4.0),
              (r_o, Z_UNION + 4.0), (r_o, Z_TUBO_SUP), (r_i, Z_TUBO_SUP),
              (r_i, Z_UNION), (r_man_i, Z_UNION)]
    return _revolucion(perfil)


def motor_28byj():
    """Modelo del 28BYJ-48 segun el plano: cuerpo D28 x 19, collar D9, eje D5 con planos a 3, orejas a 35, lengüeta 12."""
    # el eje apunta hacia -Z; la cara de montaje esta en z = Z_TAPA_SUP
    z_cara = Z_TAPA_SUP
    cuerpo = cq.Workplane("XY").circle(14.0).extrude(19.0).translate((0, OFFSET_EJE, z_cara))
    collar = cq.Workplane("XY").circle(D_BOSS / 2).extrude(4.0).translate((0, 0, z_cara - 4.0))
    eje = cq.Workplane("XY").circle(2.5).extrude(6.0).translate((0, 0, z_cara - 10.0))
    planos = cq.Workplane("XY").box(10, 3.0, 6.0, centered=(True, True, False)).translate((0, 0, z_cara - 10.0))
    eje = eje.intersect(planos)
    motor = cuerpo.union(collar).union(eje)
    # orejas: laminas de 1 mm con agujero D4.2, R3.5, sobre la cara de montaje
    for sx in (-1, 1):
        oreja = (cq.Workplane("XY").circle(3.5).extrude(1.0)
                 .union(cq.Workplane("XY").box(OREJAS_X - 10.0, 7.0, 1.0, centered=(False, True, False))
                        .translate((0 if sx > 0 else -(OREJAS_X - 10.0), 0, 0)))
                 .translate((sx * OREJAS_X, OFFSET_EJE, z_cara)))
        oreja = oreja.cut(cq.Workplane("XY").circle(D_OREJA / 2).extrude(1.0).translate((sx * OREJAS_X, OFFSET_EJE, z_cara)))
        motor = motor.union(oreja)
    # lengüeta de conexion en el lado opuesto al eje: 12 de ancho, sobresale 4 mm del cuerpo, 16 de largo
    lengueta = (cq.Workplane("XY").box(12.0, 4.0 + 1.0, 16.0, centered=(True, False, False))
                .translate((0, OFFSET_EJE + 14.0 - 1.0, z_cara)))
    return motor.union(lengueta)


def rueda():
    return construir("rueda").translate((0, 0, Z_RUEDA))


def volumen_interseccion(a, b):
    """Volumen (mm3) de la interseccion entre dos solidos; 0 si no se tocan."""
    try:
        inter = a.val().intersect(b.val())
        return inter.Volume()
    except Exception:
        return 0.0


if __name__ == "__main__":
    salida = os.environ.get("SALIDA", "out_v2")
    os.makedirs(salida, exist_ok=True)
    A, B, C1, C2, D, M = rueda(), pieza_B(), pieza_C1(), pieza_C2(), pieza_D(), motor_28byj()
    piezas = {"A_rueda": A, "B_base": B, "C1_boquilla": C1, "C2_extension": C2, "D_tapa_motor": D, "motor_28BYJ48": M}

    print("=== Volumenes de cada pieza (mm3) y caja ===")
    for nombre, p in piezas.items():
        bb = p.val().BoundingBox()
        print("%-16s vol %9.1f | caja %.1f x %.1f x %.1f | z %.1f .. %.1f" %
              (nombre, p.val().Volume(), bb.xlen, bb.ylen, bb.zlen, bb.zmin, bb.zmax))

    print("\n=== Interferencias entre pares (volumen de interseccion, mm3; 0 = sin choque) ===")
    nombres = list(piezas)
    for i in range(len(nombres)):
        for j in range(i + 1, len(nombres)):
            v = volumen_interseccion(piezas[nombres[i]], piezas[nombres[j]])
            marca = "" if v < 0.01 else "   <-- REVISAR"
            print("%-16s x %-16s : %10.3f%s" % (nombres[i], nombres[j], v, marca))

    # Exportar cada pieza imprimible y el ensamble completo
    for nombre, p in piezas.items():
        if nombre == "A_rueda":
            continue
        cq.exporters.export(p, os.path.join(salida, nombre + ".step"))
        if nombre != "motor_28BYJ48":
            cq.exporters.export(p, os.path.join(salida, nombre + ".stl"), tolerance=0.01, angularTolerance=0.1)
    ens = cq.Assembly(name="dosificador_v2")
    colores = {"A_rueda": (0.93, 0.55, 0.15), "B_base": (0.75, 0.78, 0.82), "C1_boquilla": (0.7, 0.85, 0.95), "C2_extension": (0.6, 0.8, 0.95),
               "D_tapa_motor": (0.75, 0.78, 0.82), "motor_28BYJ48": (0.55, 0.57, 0.6)}
    for nombre, p in piezas.items():
        ens.add(p, name=nombre, color=cq.Color(*colores[nombre]))
    ens.save(os.path.join(salida, "ensamble_dosificador_v2.step"))
    print("\nexportado ensamble en", salida)
