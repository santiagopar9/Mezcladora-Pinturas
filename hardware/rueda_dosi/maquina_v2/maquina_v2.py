# -*- coding: utf-8 -*-
# Maquina completa v1: mezcladora de pepitas con 3 dosificadores de corredera (1 servo SG90 por color),
# vaso central, mezclador de motor DC desde abajo y bandeja para la ESP32 (Heltec WiFi LoRa 32).
# Unidades mm. z = 0 es la cara superior de la cubierta. La holgura se suma al DIAMETRO.
# Marco de cada modulo (local): +X radial hacia afuera, +Y tangencial, el modulo se rota 120 grados.
import math, os
import cadquery as cq

# ------------------------------------------------------------------ parametros
D_PEP = 4.05               # pepita medida por el usuario: 4.05 mm, 0.10 g
D_BOLSILLO = 4.5            # bolsillo = pepita + 0.45 (propuesto; validar con la tira de prueba)
H_MOVIL = 0.25              # holgura deslizante por lado
H_PRES = 0.075              # ajuste a presion
ANG = [90.0, 210.0, 330.0]  # posicion angular de los tres modulos R, G, B

# cubierta
E_CUB = 5.0
R_CUB = 70.0
R_DESC = 16.0               # radio del orificio de descarga (cae dentro del vaso)
D_DESC = 7.0
X_CARGA = R_DESC + 12.0     # 28: eje de la tolva
CARRERA = 12.0

# corredera
E_COR = 5.0
W_COR = 12.0
X_COR0, X_COR1 = 19.0, 62.0       # extremos de la corredera en posicion de carga
X_PIN0 = 49.0                      # x del pasador en el centro de la carrera
# tolva (bloque + tubo)
W_BLQ = 20.0
X_BLQ0, X_BLQ1 = 19.0, 37.0
H_TECHO = 2.0
ALTO_BLQ = E_COR + 0.5 + H_TECHO   # 7.5
TUB_ID, TUB_OD, TUB_L = 12.0, 14.0, 80.0   # ~88 pepitas segun la simulacion del tubo de ID 12

# servo SG90 (del plano del usuario; eje a 5.6 del extremo es SUPUESTO, medir)
SV_L, SV_W, SV_H = 22.4, 12.0, 22.8
SV_OREJA_L, SV_OREJA_E = 31.8, 2.5
SV_EJE_X = 5.6
SV_Y = 18.5                        # y del eje del servo en el marco del modulo
R_HORN = 8.0
D_PIN = 2.5

# vaso y mezclador
V_ID, V_OD, V_H, V_FONDO = 44.0, 50.0, 40.0, 3.0
Z_VASO_TOP = -6.0
Z_VASO_BOT = Z_VASO_TOP - V_H - V_FONDO       # -49
D_HUECO_FONDO = 9.0
D_HUB = 8.0
# motor DC amarillo (TT): dimensiones SUPUESTAS, el usuario debe medirlas
M_L, M_W, M_H = 65.0, 18.5, 22.5
M_EJE_X = 11.0                      # eje a 11 del extremo del reductor
M_D_EJE, M_PLANOS, M_L_EJE = 5.4, 3.7, 8.5
Z_BASE_TOP = -80.0
Z_MOTOR_BOT = Z_BASE_TOP + 3.0
Z_MOTOR_TOP = Z_MOTOR_BOT + M_H               # -54.5
# base y columnas
E_BASE = 5.0
BASE = 150.0
R_COL, D_COL = 62.0, 8.0
ANG_COL = [30.0, 150.0, 255.0]
ANG_APOYO = [45.0, 135.0, 225.0, 315.0]      # apoyos del vaso, lejos del motor y de la compuerta
# ESP32 (Heltec WiFi LoRa 32): 50.2 x 25.5, alto total 9.74 con pines (plano del usuario)
ESP_L, ESP_W, ESP_H = 50.2, 25.5, 9.74
ESP_C = (-45.0, -35.0)


# sensor infrarrojo (haz de ranura) bajo cada orificio de descarga
SEN_TUBO_ID = 5.0           # tubo de una sola pepita: 4.05 + 0.95
SEN_OD = 11.0
SEN_Z_BOT = -23.0
SEN_Z_HAZ = -14.0
D_LED = 3.2                 # LED IR y fototransistor de 3 mm
# compuerta final (4.o servo): mismo mecanismo de corredera, bajo el piso del vaso
ANG_GATE = 270.0
D_GATE = 7.0
Z_PISO_INF = Z_VASO_BOT                  # cara inferior del piso del vaso: -49
Z_GATE_DECK = Z_PISO_INF - 0.5 - E_COR   # cara superior de la cubierta inferior: -54.5 (la corredera queda 0.5 bajo el piso)
E_GATE_DECK = 5.0
DUCTO_OD = 9.8
LEGS_H = 100.0               # patas bajo la base para que quepa el vaso de recoleccion
CUP_OD, CUP_ID, CUP_H = 70.0, 66.0, 90.0   # vaso normal: dimensiones SUPUESTAS, medir el tuyo
Z_TABLE = Z_BASE_TOP - E_BASE - LEGS_H


def rot_z(w, ang):
    return w.rotate((0, 0, 0), (0, 0, 1), ang)


def caja(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cil(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").circle(r).extrude(z1 - z0).translate((x, y, z0))


# ------------------------------------------------------------------ piezas del modulo (marco local)
def tolva_local():
    """Bloque con canal para la corredera + tubo integral. Se imprime vertical, 3 copias."""
    bloque = caja(X_BLQ0, X_BLQ1, -W_BLQ / 2, W_BLQ / 2, 0.0, ALTO_BLQ)
    canal = caja(X_BLQ0 - 1, X_BLQ1 + 1, -(W_COR + 2 * H_MOVIL) / 2, (W_COR + 2 * H_MOVIL) / 2, -1.0, E_COR + 0.5)
    tubo = cil(TUB_OD / 2, ALTO_BLQ, ALTO_BLQ + TUB_L, X_CARGA, 0)
    cuerpo = bloque.cut(canal).union(tubo)
    return cuerpo.cut(cil(TUB_ID / 2, E_COR + 0.5, ALTO_BLQ + TUB_L + 1, X_CARGA, 0))


def corredera_local(desplazamiento=0.0):
    """Corredera: barra con bolsillo D4.7, montante y orejeta con ranura (yugo escoces)."""
    barra = caja(X_COR0, X_COR1, -W_COR / 2, W_COR / 2, 0.0, E_COR)
    barra = barra.cut(cil(D_BOLSILLO / 2, -1.0, E_COR + 1.0, X_CARGA, 0))
    # montante + orejeta: x en [xr-5, xr+5], y en [-3, 15.5]; z 5..11 sobre la barra, z 8..11 mas alla
    xr = X_PIN0 + CARRERA / 2
    montante = caja(xr - 5, xr + 5, -3.0, 6.0, E_COR, 11.0)
    oreja = caja(xr - 5, xr + 5, 6.0, SV_Y - 2.5 - 0.5, 8.0, 11.0)
    ranura_ancho = D_PIN + 0.4
    y_c = SV_Y - R_HORN * (1 + math.cos(math.radians(48.6))) / 2     # centro del recorrido en y del pasador
    ranura = caja(xr - ranura_ancho / 2, xr + ranura_ancho / 2, y_c - 3.6, y_c + 3.6, 7.0, 12.0)
    pieza = barra.union(montante).union(oreja).cut(ranura)
    return pieza.translate((desplazamiento, 0, 0))


def servo_local(phi=0.0):
    """Modelo de referencia del SG90 (no se imprime): cuerpo bajo la cubierta, orejas sobre ella."""
    y0 = SV_Y - SV_EJE_X
    xs = X_PIN0
    cuerpo = caja(xs - SV_W / 2, xs + SV_W / 2, y0, y0 + SV_L, -16.0, SV_H - 16.0)
    yc = y0 + SV_L / 2
    oreja = caja(xs - SV_W / 2, xs + SV_W / 2, yc - SV_OREJA_L / 2, yc + SV_OREJA_L / 2, 0.0, SV_OREJA_E)
    eje = cil(2.5, SV_H - 16.0, 11.5, xs, SV_Y)
    horn = caja(xs - 2.0, xs + 2.0, SV_Y - R_HORN - 2.0, SV_Y + 2.0, 11.5, 13.0)
    pasador = cil(D_PIN / 2, 7.8, 11.5, xs, SV_Y - R_HORN)
    brazo = horn.union(pasador).rotate((X_PIN0, SV_Y, 0), (X_PIN0, SV_Y, 1), phi)   # el brazo gira con el servo
    return cuerpo.union(oreja).union(eje).union(brazo)


# ------------------------------------------------------------------ cubierta, vaso, mezclador, base
def cubierta():
    disco = cil(R_CUB, -E_CUB, 0.0)
    for a in ANG:
        # orificio de descarga
        x, y = R_DESC * math.cos(math.radians(a)), R_DESC * math.sin(math.radians(a))
        disco = disco.cut(cil(D_DESC / 2, -E_CUB - 1, 1.0, x, y))
        # ventana para el cuerpo del servo (con 0.4 de holgura)
        y0 = SV_Y - SV_EJE_X
        v = caja(X_PIN0 - SV_W / 2 - 0.2, X_PIN0 + SV_W / 2 + 0.2, y0 - 0.2, y0 + SV_L + 0.2, -E_CUB - 1, 1.0)
        disco = disco.cut(rot_z(v, a))
        # dos agujeros piloto de las orejas (rosca directa M2 ~1.8)
        yc = y0 + SV_L / 2
        for s in (-1, 1):
            h = cil(0.9, -E_CUB, 1.0, X_PIN0, yc + s * 13.85)
            disco = disco.cut(rot_z(h, a))
    for a in ANG_COL:
        x, y = R_COL * math.cos(math.radians(a)), R_COL * math.sin(math.radians(a))
        disco = disco.cut(cil(1.4, -E_CUB, 1.0, x, y))      # M3 en rosca directa 2.85 -> D2.85/2 ~1.4
    return disco


def vaso():
    ext = cil(V_OD / 2, Z_VASO_BOT, Z_VASO_TOP)
    v = ext.cut(cil(V_ID / 2, Z_VASO_BOT + V_FONDO, Z_VASO_TOP + 1)).cut(cil(D_HUECO_FONDO / 2, Z_VASO_BOT - 1, Z_VASO_BOT + V_FONDO + 1))
    # orificio de salida (compuerta) a R_DESC sobre el eje del modulo de la compuerta
    gx, gy = R_DESC * math.cos(math.radians(ANG_GATE)), R_DESC * math.sin(math.radians(ANG_GATE))
    return v.cut(cil(D_GATE / 2, Z_VASO_BOT - 1, Z_VASO_BOT + V_FONDO + 1, gx, gy))


def mezclador():
    """Cubo con bolsillo en D para el eje del motor + vastago D8 + dos aspas."""
    z0 = Z_MOTOR_TOP + 0.5
    cubo = cil(D_HUB / 2, z0, -24.0)
    bolsillo = cil((M_D_EJE + 0.2) / 2, z0 - 1, z0 + M_L_EJE + 1.0).intersect(
        caja(-4, 4, -(M_PLANOS + 0.2) / 2, (M_PLANOS + 0.2) / 2, z0 - 1, z0 + M_L_EJE + 1.0))
    cubo = cubo.cut(bolsillo.rotate((0, 0, 0), (0, 0, 1), 90))
    for s in (0, 90):
        aspa = caja(-18.5, 18.5, -1.5, 1.5, -44.0, -26.0)
        cubo = cubo.union(aspa.rotate((0, 0, 0), (0, 0, 1), s))
    return cubo


def motor_dc():
    """Modelo de referencia del motor TT amarillo; eje vertical hacia arriba (dimensiones supuestas)."""
    cuerpo = caja(-M_EJE_X, M_L - M_EJE_X, -M_W / 2, M_W / 2, Z_MOTOR_BOT, Z_MOTOR_TOP)
    eje = cil(M_D_EJE / 2, Z_MOTOR_TOP, Z_MOTOR_TOP + M_L_EJE).intersect(
        caja(-4, 4, -M_PLANOS / 2, M_PLANOS / 2, Z_MOTOR_TOP, Z_MOTOR_TOP + M_L_EJE))
    return cuerpo.union(eje).rotate((0, 0, 0), (0, 0, 1), 90)   # motor hacia +Y


def esp32():
    return caja(-ESP_L / 2, ESP_L / 2, -ESP_W / 2, ESP_W / 2, Z_BASE_TOP + 3.0, Z_BASE_TOP + 3.0 + ESP_H).translate((ESP_C[0], ESP_C[1], 0))


def base():
    placa = caja(-BASE / 2, BASE / 2, -BASE / 2, BASE / 2, Z_BASE_TOP - E_BASE, Z_BASE_TOP)
    for a in ANG_COL:   # columnas
        x, y = R_COL * math.cos(math.radians(a)), R_COL * math.sin(math.radians(a))
        placa = placa.union(cil(D_COL / 2, Z_BASE_TOP, -E_CUB, x, y))
        placa = placa.cut(cil(1.4, -E_CUB - 9.0, -E_CUB + 1, x, y))
    for a in ANG_APOYO:  # apoyos del vaso
        x, y = 23.5 * math.cos(math.radians(a)), 23.5 * math.sin(math.radians(a))
        placa = placa.union(cil(3.0, Z_BASE_TOP, Z_VASO_BOT, x, y))
    # soportes laterales del motor (dos tacos de 3 mm bajo el cuerpo + dos topes)
    for s in (-1, 1):
        placa = placa.union(caja(-M_W / 2 - 2.0 if s < 0 else M_W / 2, -M_W / 2 if s < 0 else M_W / 2 + 2.0, -M_EJE_X, M_L - M_EJE_X, Z_BASE_TOP, Z_MOTOR_TOP - 5.0))
    # bandeja de la ESP32: 4 paredes con holgura 0.3 por lado
    bx0, bx1 = ESP_C[0] - ESP_L / 2 - 0.3, ESP_C[0] + ESP_L / 2 + 0.3
    by0, by1 = ESP_C[1] - ESP_W / 2 - 0.3, ESP_C[1] + ESP_W / 2 + 0.3
    marco = caja(bx0 - 2, bx1 + 2, by0 - 2, by1 + 2, Z_BASE_TOP, Z_BASE_TOP + 6.0).cut(caja(bx0, bx1, by0, by1, Z_BASE_TOP - 1, Z_BASE_TOP + 7.0))
    # patas bajo la base y orificio para el ducto de la compuerta
    for sx in (-1, 1):
        for sy in (-1, 1):
            placa = placa.union(cil(D_COL / 2, Z_TABLE, Z_BASE_TOP - E_BASE, sx * 66.0, sy * 66.0))
    gx, gy = R_DESC * math.cos(math.radians(ANG_GATE)), R_DESC * math.sin(math.radians(ANG_GATE))
    placa = placa.cut(cil(DUCTO_OD / 2 + 1.0, Z_BASE_TOP - E_BASE - 1, Z_BASE_TOP + 1, gx, gy))
    return placa.union(marco)


# ------------------------------------------------------------------ sensor, compuerta, vaso de recoleccion
def sensor_local():
    """Bloque bajo el orificio de descarga: tubo de una pepita D5.0 con dos agujeros D3.2 enfrentados (LED IR y fototransistor)."""
    vastago = cil((D_DESC - 2 * 0.0375) / 2, -E_CUB + 0.0, -0.5, R_DESC, 0)           # entra en el orificio D7.0 con ajuste a presion 0.075
    bloque = cil(SEN_OD / 2, SEN_Z_BOT, -E_CUB, R_DESC, 0)
    pieza = bloque.union(vastago).cut(cil(SEN_TUBO_ID / 2, SEN_Z_BOT - 1, 1.0, R_DESC, 0))
    haz = cq.Workplane("XZ").circle(D_LED / 2).extrude(SEN_OD + 2).translate((R_DESC, SEN_OD / 2 + 1, SEN_Z_HAZ))
    return pieza.cut(haz)


CARRERA_G = 8.0                 # carrera de la compuerta: orificio D7 + 1 mm; el servo gira +-30 grados (R_HORN 8)
XG_HUECO_CERRADO = R_DESC + CARRERA_G      # 24: con la compuerta cerrada el orificio queda fuera del paso
XG0_CERRADO = 12.4             # extremo interior de la barra cerrada: tapa el paso (R_DESC +- 3.5 = 12.5) y, abierta, queda a 4.4 del eje (cubo del mezclador R4)
XG1_CERRADO = 60.0
XG_PIN_CERRADO = X_PIN0 + CARRERA_G / 2    # 53: x de la orejeta en posicion cerrada


def barra_compuerta_local(desplazamiento=0.0):
    """Barra de la compuerta (desplazamiento 0 = cerrada, -CARRERA_G = abierta). Misma idea que la corredera pero con orificio D7 y carrera 8."""
    barra = caja(XG0_CERRADO, XG1_CERRADO, -W_COR / 2, W_COR / 2, 0.0, E_COR)
    barra = barra.cut(cil(D_GATE / 2, -1.0, E_COR + 1.0, XG_HUECO_CERRADO, 0))
    xr = XG_PIN_CERRADO
    montante = caja(xr - 5, xr + 5, -3.0, 6.0, E_COR, 11.0)
    oreja = caja(xr - 5, xr + 5, 6.0, SV_Y - 2.5 - 0.5, 8.0, 11.0)
    y_c = SV_Y - R_HORN * (1 + math.cos(math.radians(30.0))) / 2
    ancho = D_PIN + 0.4
    ranura = caja(xr - ancho / 2, xr + ancho / 2, y_c - 2.4, y_c + 2.4, 7.0, 12.0)
    return barra.union(montante).union(oreja).cut(ranura).translate((desplazamiento, 0, 0))


def cubierta_inferior_local():
    """Cubierta inferior de la compuerta (marco local 270 grados) + 2 rieles + 2 apoyos a la base + ducto hasta el vaso."""
    z1 = Z_GATE_DECK
    placa = caja(11.3, 70.0, -10.0, 42.0, z1 - E_GATE_DECK, z1)   # empieza a 11.3 del eje: 0.3 mm de luz con el motor
    y0 = SV_Y - SV_EJE_X
    v = caja(X_PIN0 - SV_W / 2 - 0.2, X_PIN0 + SV_W / 2 + 0.2, y0 - 0.2, y0 + SV_L + 0.2, z1 - E_GATE_DECK - 1, z1 + 1)
    placa = placa.cut(v)
    yc = y0 + SV_L / 2
    for s in (-1, 1):
        placa = placa.cut(cil(0.9, z1 - E_GATE_DECK, z1 + 1, X_PIN0, yc + s * 13.85))
    # rieles laterales (altura 5.5) que guian la barra; el piso del vaso hace de techo
    for s in (-1, 1):
        y_in = (W_COR + 2 * H_MOVIL) / 2
        y0r, y1r = (y_in, y_in + 3.25) if s > 0 else (-y_in - 3.25, -y_in)
        placa = placa.union(caja(X_BLQ0, X_BLQ1, y0r, y1r, z1, z1 + E_COR + 0.5))
    # ducto D10.5 / D7.5 desde la placa hasta dentro del vaso de recoleccion
    z_ducto_fin = Z_TABLE + CUP_H - 20.0
    placa = placa.union(cil(DUCTO_OD / 2, z_ducto_fin, z1 - E_GATE_DECK, R_DESC, 0))
    # paso para el apoyo del vaso que atraviesa la cubierta (apoyo a 315 grados, en marco local 16.6, 16.6)
    placa = placa.cut(cil(3.5, z1 - E_GATE_DECK - 1, z1 + 1, 16.6, 16.6))
    # apoyos a la base (se pegan a la placa base)
    for y in (4.0, 34.0):
        placa = placa.union(cil(4.0, Z_BASE_TOP, z1 - E_GATE_DECK, 64.0, y))
    placa = placa.cut(cil(D_GATE / 2, z_ducto_fin - 1, z1 + 1, R_DESC, 0))
    return placa


def vaso_recoleccion():
    """Vaso final (referencia, no se imprime): debajo del ducto, sobre la mesa."""
    gx, gy = R_DESC * math.cos(math.radians(ANG_GATE)), R_DESC * math.sin(math.radians(ANG_GATE))
    return cil(CUP_OD / 2, Z_TABLE, Z_TABLE + CUP_H, gx, gy).cut(cil(CUP_ID / 2, Z_TABLE + 2.0, Z_TABLE + CUP_H + 1, gx, gy))


# ------------------------------------------------------------------ ensamble
def piezas():
    p = {"A_cubierta": cubierta(), "B_base_columnas": base(), "C_vaso": vaso(), "D_mezclador": mezclador(),
         "motor_DC": motor_dc(), "ESP32": esp32()}
    for i, a in enumerate(ANG):
        n = "RGB"[i]
        p["E_tolva_" + n] = rot_z(tolva_local(), a)
        p["F_corredera_" + n] = rot_z(corredera_local(-CARRERA / 2), a)   # posicion media de la carrera (servo en 90 grados)
        p["servo_SG90_" + n] = rot_z(servo_local(), a)
        p["G_sensor_" + n] = rot_z(sensor_local(), a)
    # compuerta de salida: en posicion cerrada (la barra a medio recorrido en el ensamble, como los demas)
    p["H_cubierta_inferior"] = rot_z(cubierta_inferior_local(), ANG_GATE)
    p["I_barra_compuerta"] = rot_z(barra_compuerta_local(-CARRERA_G / 2).translate((0, 0, Z_GATE_DECK)), ANG_GATE)
    p["servo_SG90_compuerta"] = rot_z(servo_local().translate((0, 0, Z_GATE_DECK)), ANG_GATE)
    p["vaso_recoleccion"] = vaso_recoleccion()
    return p


def inter(a, b):
    try:
        return a.val().intersect(b.val()).Volume()
    except Exception:
        return 0.0


def barrido():
    """Barrido del servo: para phi = -48.6, 0, +48.6 grados mueve la corredera y mide choques y alineaciones (modulo R en marco local)."""
    tol, cub = tolva_local(), cubierta()
    for phi in (-48.6, -24.0, 0.0, 24.0, 48.6):
        d = -CARRERA / 2 + R_HORN * math.sin(math.radians(phi))      # desplazamiento de la corredera respecto a la carga
        cor = corredera_local(d)
        serv = servo_local(phi)
        ypin = SV_Y - R_HORN * math.cos(math.radians(phi))
        y_c = SV_Y - R_HORN * (1 + math.cos(math.radians(48.6))) / 2
        dentro = (y_c - 3.6 + 1.45) <= ypin <= (y_c + 3.6 - 1.45)
        print("phi %6.1f | desplaz %6.2f | bolsillo en x=%.2f | pasador y=%.2f dentro de la ranura: %s | choque tolva %.3f servo %.3f cubierta %.3f" %
              (phi, d, X_CARGA + d, ypin, dentro, inter(cor, tol), inter(cor, serv), inter(cor, cub.cut(cq.Workplane("XY").box(1, 1, 1)))))


if __name__ == "__main__":
    if os.environ.get("BARRIDO"):
        barrido(); raise SystemExit
    salida = os.environ.get("SALIDA", "out_maquina")
    os.makedirs(salida, exist_ok=True)
    P = piezas()
    print("=== piezas ===")
    zmin, zmax, rmax = 1e9, -1e9, 0.0
    for n, s in P.items():
        bb = s.val().BoundingBox()
        zmin, zmax = min(zmin, bb.zmin), max(zmax, bb.zmax)
        rmax = max(rmax, max(abs(bb.xmin), abs(bb.xmax), abs(bb.ymin), abs(bb.ymax)))
        print("%-16s vol %9.1f | z %.1f..%.1f | x %.1f..%.1f | y %.1f..%.1f" % (n, s.val().Volume(), bb.zmin, bb.zmax, bb.xmin, bb.xmax, bb.ymin, bb.ymax))
    print("ALTO TOTAL %.1f mm | semiancho max %.1f mm" % (zmax - zmin, rmax))
    print("=== interferencias (mm3), solo pares > 0.01 ===")
    nombres = list(P)
    malos = 0
    for i in range(len(nombres)):
        for j in range(i + 1, len(nombres)):
            v = inter(P[nombres[i]], P[nombres[j]])
            if v > 0.01:
                malos += 1
                print("%-16s x %-16s : %10.3f" % (nombres[i], nombres[j], v))
    print("pares con interferencia:", malos)


def exportar(salida="out_maquina"):
    """STL de cada pieza imprimible (tolva y corredera una sola vez, en su marco local) y STEP del ensamble."""
    os.makedirs(salida, exist_ok=True)
    P = piezas()
    imprimibles = {"A_cubierta": P["A_cubierta"], "B_base_columnas": P["B_base_columnas"], "C_vaso": P["C_vaso"], "D_mezclador": P["D_mezclador"],
                   "E_tolva_x3": tolva_local(), "F_corredera_x3": corredera_local(0.0),
                   "G_sensor_x3": sensor_local(), "H_cubierta_inferior": cubierta_inferior_local(), "I_barra_compuerta": barra_compuerta_local(0.0)}
    for n, s in imprimibles.items():
        cq.exporters.export(s, os.path.join(salida, n + ".stl"), tolerance=0.01, angularTolerance=0.1)
    ens = cq.Assembly(name="maquina_v2")
    col = {"A": (0.75, 0.78, 0.82), "B": (0.6, 0.63, 0.68), "C": (0.7, 0.85, 0.95), "D": (0.93, 0.55, 0.15), "E": (0.65, 0.82, 0.95),
           "F": (0.93, 0.55, 0.15), "m": (0.25, 0.25, 0.28), "E_": (0.1, 0.5, 0.3), "s": (0.1, 0.2, 0.8)}
    for n, s in P.items():
        k = n[0] if n[0] in "ABCDEF" else ("s" if n.startswith("servo") else ("E_" if n == "ESP32" else "m"))
        ens.add(s, name=n, color=cq.Color(*col[k]))
    ens.save(os.path.join(salida, "maquina_v2.step"))
    print("exportado en", salida)


if os.environ.get("EXPORTAR"):
    exportar()
