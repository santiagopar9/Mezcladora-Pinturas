# -*- coding: utf-8 -*-
# Maquina completa v3: mezcladora de pepitas con 3 dosificadores de corredera (1 servo SG90 por color),
# v3: modelo del SG90 con torre de engranes y eje real, brazo propio J_brazo con pasador hacia ARRIBA y orejeta
#     de la corredera por encima del brazo (no pasa sobre la torre), radio del pasador 10 mm, chaflan en el bolsillo,
#     aspas del mezclador a R 20.5 (luz de 1.5 mm con la pared: una pepita no se acuña).
# vaso central, mezclador de motor DC desde abajo y bandeja para la ESP32 (Heltec WiFi LoRa 32).
# Unidades mm. z = 0 es la cara superior de la cubierta. La holgura se suma al DIAMETRO.
# Marco de cada modulo (local): +X radial hacia afuera, +Y tangencial, el modulo se rota 120 grados.
import math, os
import cadquery as cq

# ------------------------------------------------------------------ parametros
D_PEP = 4.05               # pepita medida por el usuario: 4.05 mm, 0.10 g
D_BOLSILLO = 4.5            # bolsillo = pepita + 0.45 (propuesto; validar con la tira de prueba)
# (la v3 con alimentacion en fila no lleva chaflan: la pepita llega centrada por el tubo)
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
E_COR = 4.4                        # v3: barra de 4.4: la pepita del bolsillo (4.05) queda 0.35 bajo la cara; la de encima casi no entra
E_BG = 5.0                         # barra de la compuerta (5 mm, sin cambios)
W_COR = 12.0
X_COR0, X_COR1 = 19.0, 62.0       # extremos de la corredera en posicion de carga
X_PIN0 = 49.0                      # x del pasador en el centro de la carrera
# tolva (bloque + tubo)
W_BLQ = 20.0
X_BLQ0, X_BLQ1 = 19.0, 37.0
H_TECHO = 2.0
ALTO_BLQ = E_COR + 0.5 + H_TECHO   # 6.9
# alimentacion en fila (v3): tubo D5.0 de una sola fila sobre el bolsillo, en dos tramos + embudo de carga
D_FILA = 5.0                       # interior del tubo de fila = agujero del techo = tubo del sensor (sin escalones)
FILA_OD = 9.0
H_BOQ = 6.0                        # profundidad de la boquilla de la tolva y del manguito de union
L_FILA_INF, L_FILA_SUP = 110.0, 105.0
EMB_D, EMB_H = 16.0, 9.5           # embudo de carga: de D5 a D16 en 9.5 mm (60 grados)
D_PIN_C, H_PIN_C = 2.0, 2.5        # pines de centrado (cubierta -> tolva, apoyos -> vaso, base -> cubierta inferior)
PINES_TOLVA = [(23.0, 8.1), (23.0, -8.1), (33.0, 8.1), (33.0, -8.1)]   # en las paredes del canal (y 6.25..10)

# servo SG90 (cuerpo y orejas del plano del usuario; torre, eje y brazo de serie son SUPUESTOS tipicos, medir)
SV_L, SV_W, SV_H = 22.4, 12.0, 22.8
SV_OREJA_L, SV_OREJA_E = 31.8, 2.5
SV_EJE_X = 5.9                     # eje en el centro de la torre redonda (ancho / 2), SUPUESTO
SV_Y = 18.5                        # y del eje del servo en el marco del modulo
Z_TORRE = 10.8                     # tope de la torre de engranes (D11.8) sobre la cara de las orejas, SUPUESTO
Z_EJE = 14.5                       # tope del eje estriado sobre la cara inferior de las orejas, SUPUESTO (si es menor, calzar con arandelas)
Z_HORN_TOP = Z_EJE + 1.5           # cara superior del brazo de serie
E_BRAZO = 2.5                      # espesor de J_brazo por encima del brazo de serie
R_HORN = 10.0                      # radio del pasador en J_brazo
D_PIN, L_PIN = 3.0, 5.0            # pasador integral de J_brazo (hacia arriba)
L_HORN_SERIE = 11.0                # el brazo simple de serie se RECORTA a 11 mm del centro (con alicate de corte)
R_BRAZO_PUNTA = 12.0               # punta de J_brazo: 1 mm antes del montante de la corredera (y 5.5)
Z_BRAZO_TOP = Z_HORN_TOP + E_BRAZO            # 18.5
Z_OREJA0 = Z_BRAZO_TOP + 1.0                   # 19.5: 1 mm de luz sobre J_brazo
Z_OREJA1 = Z_BRAZO_TOP + L_PIN                 # 23.5: el pasador entra 4 mm en la ranura
PHI_MAX = math.degrees(math.asin(6.0 / R_HORN))   # 36.87 grados para 12 mm de carrera

# vaso y mezclador
V_ID, V_OD, V_H, V_FONDO = 44.0, 50.0, 40.0, 3.0
Z_VASO_TOP = -6.0
Z_VASO_BOT = Z_VASO_TOP - V_H - V_FONDO       # -49
D_HUECO_FONDO = 10.0                # 1 mm de luz radial con el cubo D8 del mezclador
D_HUB = 8.0
R_ASPA = 20.5                       # luz con la pared del vaso (R22) de 1.5 mm < 0.4 pepita: no se acuña
# motor DC amarillo (TT): dimensiones SUPUESTAS, el usuario debe medirlas
M_L, M_W, M_H = 65.0, 18.5, 22.5
M_EJE_X = 11.0                      # eje a 11 del extremo del reductor
M_D_EJE, M_PLANOS, M_L_EJE = 5.4, 3.7, 8.5
Z_BASE_TOP = -80.0
Z_MOTOR_BOT = Z_BASE_TOP                     # v3: el motor apoya en la base: su tapa queda 3 mm bajo la barra de la compuerta
Z_MOTOR_TOP = Z_MOTOR_BOT + M_H               # -57.5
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
R_GATE = 18.5               # v3: orificio de salida del vaso pegado a la pared (borde del D7 a 0 mm de la pared R22)
D_GATE = 7.0
Z_PISO_INF = Z_VASO_BOT                  # cara inferior del piso del vaso: -49
Z_GATE_DECK = Z_PISO_INF - 0.5 - E_BG   # cara superior de la cubierta inferior: -54.5 (la barra queda 0.5 bajo el piso)
E_GATE_DECK = 5.0
DUCTO_OD = 9.8
LEGS_H = 100.0               # patas bajo la base para que quepa el vaso de recoleccion
PATAS = [(66.0, 66.0), (-66.0, 66.0), (66.0, -66.0), (-66.0, -66.0)]
D_PATA, D_PIN_PATA = 10.0, 5.0
APOYOS_H = [(64.0, 4.0), (64.0, 34.0)]     # apoyos de la cubierta inferior (marco local de la compuerta)
CUP_OD, CUP_ID, CUP_H = 70.0, 66.0, 90.0   # vaso normal: dimensiones SUPUESTAS, medir el tuyo
Z_TABLE = Z_BASE_TOP - E_BASE - LEGS_H


def rot_xy(x, y, ang):
    a = math.radians(ang)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def rot_z(w, ang):
    return w.rotate((0, 0, 0), (0, 0, 1), ang)


def caja(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cil(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").circle(r).extrude(z1 - z0).translate((x, y, z0))


# ------------------------------------------------------------------ piezas del modulo (marco local)
def tolva_local():
    """E_tolva (x3): bloque con canal para la corredera, techo con agujero D5.0 (igual al tubo, sin escalon) y boquilla
    con alojamiento para el tubo de fila E2. Va sobre los 4 pines de la cubierta."""
    bloque = caja(X_BLQ0, X_BLQ1, -W_BLQ / 2, W_BLQ / 2, 0.0, ALTO_BLQ)
    canal = caja(X_BLQ0 - 1, X_BLQ1 + 1, -(W_COR + 2 * H_MOVIL) / 2, (W_COR + 2 * H_MOVIL) / 2, -1.0, E_COR + 0.5)
    boquilla = cil(FILA_OD / 2 + 2.0, ALTO_BLQ, ALTO_BLQ + H_BOQ, X_CARGA, 0)
    cuerpo = bloque.cut(canal).union(boquilla)
    for (px, py) in PINES_TOLVA:      # agujeros de centrado: la tolva se encaja en 4 pines de la cubierta (y se pega)
        cuerpo = cuerpo.cut(cil((D_PIN_C + 0.25) / 2, -1.0, H_PIN_C + 0.5, px, py))
    cuerpo = cuerpo.cut(cil(FILA_OD / 2, ALTO_BLQ, ALTO_BLQ + H_BOQ + 1, X_CARGA, 0))           # alojamiento del tubo
    return cuerpo.cut(cil(D_FILA / 2, E_COR, ALTO_BLQ + 1, X_CARGA, 0))                      # paso de la fila por el techo


def tubo_fila_inf():
    """E2_fila_inferior (x3): tubo de una sola fila, interior D5.0, exterior D9 (-0.075, a presion en la boquilla)."""
    z0 = ALTO_BLQ
    t = cil(FILA_OD / 2 - 0.0375, z0, z0 + L_FILA_INF, X_CARGA, 0)
    return t.cut(cil(D_FILA / 2, z0 - 1, z0 + L_FILA_INF + 1, X_CARGA, 0))


def tubo_fila_sup():
    """E3_fila_superior (x3): segundo tramo con manguito de union (se calza sobre E2) y embudo de carga arriba."""
    z0 = ALTO_BLQ + L_FILA_INF
    manguito = cil(FILA_OD / 2 + 2.0, z0 - H_BOQ, z0 + 4.0, X_CARGA, 0).cut(cil(FILA_OD / 2, z0 - H_BOQ - 1, z0, X_CARGA, 0))
    tubo = cil(FILA_OD / 2, z0, z0 + L_FILA_SUP, X_CARGA, 0)
    z1 = z0 + L_FILA_SUP
    embudo_ext = cq.Workplane("XY").add(cq.Solid.makeCone(FILA_OD / 2, EMB_D / 2 + 2.0, EMB_H, cq.Vector(X_CARGA, 0, z1), cq.Vector(0, 0, 1)))
    pieza = manguito.union(tubo).union(embudo_ext)
    pieza = pieza.cut(cil(D_FILA / 2, z0 - 0.5, z1 + 0.01, X_CARGA, 0))
    pieza = pieza.cut(cq.Workplane("XY").add(cq.Solid.makeCone(D_FILA / 2, EMB_D / 2, EMB_H + 0.01, cq.Vector(X_CARGA, 0, z1), cq.Vector(0, 0, 1))))
    return pieza


def corredera_local(desplazamiento=0.0):
    """Corredera: barra de 4.4 con bolsillo D4.5 recto, montante y orejeta con ranura (yugo escoces) por encima de J_brazo."""
    barra = caja(X_COR0, X_COR1, -W_COR / 2, W_COR / 2, 0.0, E_COR)
    barra = barra.cut(cil(D_BOLSILLO / 2, -1.0, E_COR + 1.0, X_CARGA, 0))
    xr = X_PIN0 + CARRERA / 2              # x del pasador con la corredera en carga
    return _montante_y_orejeta(barra, xr, -PHI_MAX, 55.0).translate((desplazamiento, 0, 0))


def _montante_y_orejeta(barra, xr, phi_min, phi_max, e_barra=None):
    """Montante (sobre la barra) + orejeta horizontal a z 19.5..23.5 con ranura en y para el pasador de J_brazo."""
    montante = caja(xr - 5, xr + 5, -W_COR / 2, 5.5, E_COR if e_barra is None else e_barra, Z_OREJA1)
    ys = [SV_Y - R_HORN * math.cos(math.radians(p)) for p in (phi_min, 0.0, phi_max)]
    y0, y1 = min(ys) - D_PIN / 2 - 0.5, max(ys) + D_PIN / 2 + 0.5
    oreja = caja(xr - 5, xr + 5, 5.5, y1 + 2.0, Z_OREJA0, Z_OREJA1)
    ancho = D_PIN + 0.4
    ranura = caja(xr - ancho / 2, xr + ancho / 2, y0, y1, Z_OREJA0 - 1, Z_OREJA1 + 1)
    return barra.union(montante).union(oreja).cut(ranura)


def servo_local(phi=0.0):
    """Modelo de referencia del SG90 con su brazo simple de serie (no se imprime): cuerpo bajo la cubierta,
    orejas sobre ella, torre redonda D11.8, eje estriado y brazo simple de serie RECORTADO a 11 mm del centro (hub D7, brazo 6 de ancho)."""
    y0 = SV_Y - SV_EJE_X
    xs = X_PIN0
    cuerpo = caja(xs - SV_W / 2, xs + SV_W / 2, y0, y0 + SV_L, -16.0, SV_H - 16.0)
    yc = y0 + SV_L / 2
    oreja = caja(xs - SV_W / 2, xs + SV_W / 2, yc - SV_OREJA_L / 2, yc + SV_OREJA_L / 2, 0.0, SV_OREJA_E)
    torre = cil(SV_W / 2 - 0.1, SV_H - 16.0, Z_TORRE, xs, SV_Y)
    eje = cil(2.4, Z_TORRE, Z_EJE, xs, SV_Y)
    hub = cil(3.5, Z_TORRE + 0.3, Z_HORN_TOP, xs, SV_Y)
    horn = caja(xs - 3.0, xs + 3.0, SV_Y - L_HORN_SERIE, SV_Y, Z_EJE, Z_HORN_TOP)
    brazo = hub.union(horn).rotate((X_PIN0, SV_Y, 0), (X_PIN0, SV_Y, 1), phi)   # el brazo gira con el servo
    return cuerpo.union(oreja).union(torre).union(eje).union(brazo)


def brazo_local(phi=0.0):
    """J_brazo (se imprime, x4): tapa que encaja sobre el brazo simple de serie del SG90 recortado (rebaje 6.4 x 11.5 + hub D7.4),
    se fija con el tornillo central del servo y una gota de pegamento, y lleva el pasador D3 hacia arriba a R 10."""
    xs = X_PIN0
    cuerpo = cil(5.0, Z_EJE, Z_BRAZO_TOP, xs, SV_Y).union(caja(xs - 4.5, xs + 4.5, SV_Y - R_BRAZO_PUNTA, SV_Y, Z_EJE, Z_BRAZO_TOP))
    rebaje = cil(3.7, Z_EJE - 1, Z_HORN_TOP + 0.2, xs, SV_Y).union(caja(xs - 3.2, xs + 3.2, SV_Y - L_HORN_SERIE - 0.5, SV_Y, Z_EJE - 1, Z_HORN_TOP + 0.2))
    tornillo = cil(1.2, Z_EJE - 1, Z_BRAZO_TOP + 1, xs, SV_Y)           # paso del tornillo central M2
    pasador = cil(D_PIN / 2, Z_BRAZO_TOP - 0.5, Z_BRAZO_TOP + L_PIN, xs, SV_Y - R_HORN)
    pieza = cuerpo.cut(rebaje).cut(tornillo).union(pasador)
    return pieza.rotate((X_PIN0, SV_Y, 0), (X_PIN0, SV_Y, 1), phi)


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
        disco = disco.cut(cil(1.6, -E_CUB - 1, 1.0, x, y))      # M3 pasante D3.2 (rosca directa D2.85 en la columna)
    for a in ANG:
        for (px, py) in PINES_TOLVA:
            disco = disco.union(rot_z(cil(D_PIN_C / 2, 0.0, H_PIN_C, px, py), a))
    return disco


def vaso():
    ext = cil(V_OD / 2, Z_VASO_BOT, Z_VASO_TOP)
    v = ext.cut(cil(V_ID / 2, Z_VASO_BOT + V_FONDO, Z_VASO_TOP + 1)).cut(cil(D_HUECO_FONDO / 2, Z_VASO_BOT - 1, Z_VASO_BOT + V_FONDO + 1))
    # orificio de salida (compuerta) a R_GATE (pegado a la pared: las pepitas giran junto a la pared) sobre el eje del modulo de la compuerta
    gx, gy = R_GATE * math.cos(math.radians(ANG_GATE)), R_GATE * math.sin(math.radians(ANG_GATE))
    v = v.cut(cil(D_GATE / 2, Z_VASO_BOT - 1, Z_VASO_BOT + V_FONDO + 1, gx, gy))
    for a in ANG_APOYO:   # agujeros ciegos D2.25 x 2.5 para los pines de los apoyos: el orificio de salida queda alineado con la compuerta
        v = v.cut(cil((D_PIN_C + 0.25) / 2, Z_VASO_BOT - 1, Z_VASO_BOT + H_PIN_C + 0.5, 23.5 * math.cos(math.radians(a)), 23.5 * math.sin(math.radians(a))))
    return v


def mezclador():
    """Cubo con bolsillo en D para el eje del motor + vastago D8 + dos aspas."""
    z0 = Z_MOTOR_TOP + 0.5
    cubo = cil(D_HUB / 2, z0, -24.0)
    bolsillo = cil((M_D_EJE + 0.2) / 2, z0 - 1, z0 + M_L_EJE + 1.0).intersect(
        caja(-4, 4, -(M_PLANOS + 0.2) / 2, (M_PLANOS + 0.2) / 2, z0 - 1, z0 + M_L_EJE + 1.0))
    cubo = cubo.cut(bolsillo.rotate((0, 0, 0), (0, 0, 1), 90))
    for s in (0, 90):
        aspa = caja(-R_ASPA, R_ASPA, -1.5, 1.5, -44.0, -26.0)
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
        placa = placa.union(cil(3.0, Z_BASE_TOP, Z_VASO_BOT, x, y)).union(cil(D_PIN_C / 2, Z_VASO_BOT, Z_VASO_BOT + H_PIN_C, x, y))
    # soportes laterales del motor (dos tacos de 3 mm bajo el cuerpo + dos topes)
    for s in (-1, 1):
        placa = placa.union(caja(-M_W / 2 - 2.0 if s < 0 else M_W / 2, -M_W / 2 if s < 0 else M_W / 2 + 2.0, -M_EJE_X, M_L - M_EJE_X, Z_BASE_TOP, Z_MOTOR_TOP - 5.0))
    # bandeja de la ESP32: 4 paredes con holgura 0.3 por lado
    bx0, bx1 = ESP_C[0] - ESP_L / 2 - 0.3, ESP_C[0] + ESP_L / 2 + 0.3
    by0, by1 = ESP_C[1] - ESP_W / 2 - 0.3, ESP_C[1] + ESP_W / 2 + 0.3
    marco = caja(bx0 - 2, bx1 + 2, by0 - 2, by1 + 2, Z_BASE_TOP, Z_BASE_TOP + 6.0).cut(caja(bx0, bx1, by0, by1, Z_BASE_TOP - 1, Z_BASE_TOP + 7.0))
    # agujeros ciegos para las 4 patas L (pin D5 x 4 a presion), por debajo
    for (px, py) in PATAS:
        placa = placa.cut(cil(D_PIN_PATA / 2, Z_BASE_TOP - E_BASE - 1, Z_BASE_TOP - E_BASE + 4.5, px, py))
    # 2 apoyos de la cubierta inferior (marco local de la compuerta), con pin de centrado arriba
    z_inf = Z_GATE_DECK - E_GATE_DECK
    for (lx, ly) in APOYOS_H:
        ax, ay = rot_xy(lx, ly, ANG_GATE)
        placa = placa.union(cil(4.0, Z_BASE_TOP, z_inf, ax, ay)).union(cil(D_PIN_C / 2, z_inf, z_inf + H_PIN_C, ax, ay))
    gx, gy = R_GATE * math.cos(math.radians(ANG_GATE)), R_GATE * math.sin(math.radians(ANG_GATE))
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


CARRERA_G = 8.0                 # carrera de la compuerta: orificio D7 + 1 mm
PHI_G = math.degrees(math.asin(CARRERA_G / 2 / R_HORN))   # +-23.6 grados con R 10
XG_HUECO_CERRADO = R_GATE + CARRERA_G      # 26.5: con la compuerta cerrada el orificio queda fuera del paso
XG0_CERRADO = R_GATE - D_GATE / 2 - 0.1   # 14.9: la barra cerrada tapa el paso; abierta queda a 6.9 del eje (cubo del mezclador R4)
XG1_CERRADO = 60.0
XG_PIN_CERRADO = X_PIN0 + CARRERA_G / 2    # 53: x de la orejeta en posicion cerrada


def barra_compuerta_local(desplazamiento=0.0):
    """Barra de la compuerta (desplazamiento 0 = cerrada, -CARRERA_G = abierta). Misma idea que la corredera pero con orificio D7 y carrera 8."""
    barra = caja(XG0_CERRADO, XG1_CERRADO, -W_COR / 2, W_COR / 2, 0.0, E_BG)
    barra = barra.cut(cil(D_GATE / 2, -1.0, E_BG + 1.0, XG_HUECO_CERRADO, 0))
    return _montante_y_orejeta(barra, XG_PIN_CERRADO, -PHI_G, PHI_G, E_BG).translate((desplazamiento, 0, 0))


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
        placa = placa.union(caja(X_BLQ0, X_BLQ1, y0r, y1r, z1, z1 + E_BG + 0.5))
    # alojamiento del ducto H2 (a presion): D9.8 pasante
    placa = placa.cut(cil(DUCTO_OD / 2, z1 - E_GATE_DECK - 1, z1 + 1, R_GATE, 0))
    # paso para el apoyo del vaso que atraviesa la cubierta (apoyo a 315 grados, en marco local 16.6, 16.6)
    placa = placa.cut(cil(3.5, z1 - E_GATE_DECK - 1, z1 + 1, 16.6, 16.6))
    # agujeros ciegos para los pines de los apoyos de la base
    for (lx, ly) in APOYOS_H:
        placa = placa.cut(cil((D_PIN_C + 0.25) / 2, z1 - E_GATE_DECK - 1, z1 - E_GATE_DECK + H_PIN_C + 0.5, lx, ly))
    return placa


def ducto_local():
    """H2_ducto: tubo D7 interior que va de la cubierta inferior hasta dentro del vaso final. Entra 5 mm a presion
    en la cubierta inferior (D9.8 - 0.075) y tiene un medio collar de 2 mm (hacia afuera) que marca la profundidad."""
    z1 = Z_GATE_DECK
    z_fin = Z_TABLE + CUP_H - 20.0           # termina 20 mm bajo el borde del vaso final: las pepitas no rebotan afuera
    tubo = cil((DUCTO_OD - 0.075) / 2, z1 - E_GATE_DECK, z1, R_GATE, 0)
    tubo = tubo.union(cil(DUCTO_OD / 2, z_fin, z1 - E_GATE_DECK - 2.0, R_GATE, 0))
    # collar de tope solo hacia afuera (x > R_DESC): del lado del centro esta el motor del mezclador
    tubo = tubo.union(cil(6.5, z1 - E_GATE_DECK - 2.0, z1 - E_GATE_DECK, R_GATE, 0).intersect(caja(R_GATE + 1.0, R_GATE + 7.0, -7.0, 7.0, z1 - 20, z1)))
    return tubo.cut(cil(D_GATE / 2, z_fin - 1, z1 + 1, R_GATE, 0))


def pata(px, py):
    """L_pata (x4): pata D10 de la mesa a la base, con pin D5 - 0.075 x 4 a presion en la base."""
    zb = Z_BASE_TOP - E_BASE
    return cil(D_PATA / 2, Z_TABLE, zb, px, py).union(cil((D_PIN_PATA - 0.075) / 2, zb, zb + 4.0, px, py))


def vaso_recoleccion():
    """Vaso final (referencia, no se imprime): debajo del ducto, sobre la mesa."""
    gx, gy = R_GATE * math.cos(math.radians(ANG_GATE)), R_GATE * math.sin(math.radians(ANG_GATE))
    return cil(CUP_OD / 2, Z_TABLE, Z_TABLE + CUP_H, gx, gy).cut(cil(CUP_ID / 2, Z_TABLE + 2.0, Z_TABLE + CUP_H + 1, gx, gy))


# ------------------------------------------------------------------ ensamble
def piezas():
    p = {"A_cubierta": cubierta(), "B_base_columnas": base(), "C_vaso": vaso(), "D_mezclador": mezclador(),
         "motor_DC": motor_dc(), "ESP32": esp32()}
    for i, a in enumerate(ANG):
        n = "RGB"[i]
        p["E_tolva_" + n] = rot_z(tolva_local(), a)
        p["E2_fila_inf_" + n] = rot_z(tubo_fila_inf(), a)
        p["E3_fila_sup_" + n] = rot_z(tubo_fila_sup(), a)
        p["F_corredera_" + n] = rot_z(corredera_local(-CARRERA / 2), a)   # posicion media de la carrera (servo en 90 grados)
        p["servo_SG90_" + n] = rot_z(servo_local(), a)
        p["J_brazo_" + n] = rot_z(brazo_local(), a)
        p["G_sensor_" + n] = rot_z(sensor_local(), a)
    # compuerta de salida: en posicion cerrada (la barra a medio recorrido en el ensamble, como los demas)
    p["H_cubierta_inferior"] = rot_z(cubierta_inferior_local(), ANG_GATE)
    p["H2_ducto"] = rot_z(ducto_local(), ANG_GATE)
    for k, (px, py) in enumerate(PATAS):
        p["L_pata_%d" % (k + 1)] = pata(px, py)
    p["I_barra_compuerta"] = rot_z(barra_compuerta_local(-CARRERA_G / 2).translate((0, 0, Z_GATE_DECK)), ANG_GATE)
    p["servo_SG90_compuerta"] = rot_z(servo_local().translate((0, 0, Z_GATE_DECK)), ANG_GATE)
    p["J_brazo_compuerta"] = rot_z(brazo_local().translate((0, 0, Z_GATE_DECK)), ANG_GATE)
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
    for phi in (-PHI_MAX, -18.0, 0.0, PHI_MAX, 53.13, 60.0):
        d = -CARRERA / 2 + R_HORN * math.sin(math.radians(phi))      # desplazamiento de la corredera respecto a la carga (x bolsillo = 22 + 10 sin phi)
        cor = corredera_local(d)
        serv = servo_local(phi)
        bra = brazo_local(phi)
        # el pasador debe quedar dentro de la ranura sin tocarla de lado (choque pasador-ranura ~0) y la orejeta libre del brazo
        print("phi %6.1f | desplaz %6.2f | bolsillo en x=%.2f | choque corredera-tolva %.3f, -servo %.3f, -brazo %.3f, -cubierta %.3f | brazo-servo %.3f brazo-tolva %.3f" %
              (phi, d, X_CARGA + d, inter(cor, tol), inter(cor, serv), inter(cor, bra), inter(cor, cub), inter(bra, serv), inter(bra, tol)))


if __name__ == "__main__":
    if os.environ.get("BARRIDO"):
        barrido(); raise SystemExit
    salida = os.environ.get("SALIDA", "out_maquina_v3")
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


def exportar(salida="out_maquina_v3"):
    """STL de cada pieza imprimible (tolva y corredera una sola vez, en su marco local) y STEP del ensamble."""
    os.makedirs(salida, exist_ok=True)
    P = piezas()
    imprimibles = {"A_cubierta": P["A_cubierta"], "B_base_columnas": P["B_base_columnas"], "C_vaso": P["C_vaso"], "D_mezclador": P["D_mezclador"],
                   "E_tolva_x3": tolva_local(), "F_corredera_x3": corredera_local(0.0),
                   "G_sensor_x3": sensor_local(), "H_cubierta_inferior": cubierta_inferior_local(), "I_barra_compuerta": barra_compuerta_local(0.0),
                   "J_brazo_x4": brazo_local(), "H2_ducto": ducto_local(), "L_pata_x4": pata(0.0, 0.0),
                   "E2_fila_inferior_x3": tubo_fila_inf(), "E3_fila_superior_x3": tubo_fila_sup()}
    for n, s in imprimibles.items():
        cq.exporters.export(s, os.path.join(salida, n + ".stl"), tolerance=0.01, angularTolerance=0.1)
    ens = cq.Assembly(name="maquina_v3")
    col = {"A": (0.75, 0.78, 0.82), "B": (0.6, 0.63, 0.68), "C": (0.7, 0.85, 0.95), "D": (0.93, 0.55, 0.15), "E": (0.65, 0.82, 0.95),
           "F": (0.93, 0.55, 0.15), "m": (0.25, 0.25, 0.28), "E_": (0.1, 0.5, 0.3), "s": (0.1, 0.2, 0.8)}
    for n, s in P.items():
        k = n[0] if n[0] in "ABCDEF" else ("s" if n.startswith("servo") else ("E_" if n == "ESP32" else ("F" if n[0] in "IJ" else ("C" if n[0] in "GH" else ("B" if n[0] == "L" else "m")))))
        ens.add(s, name=n, color=cq.Color(*col[k]))
    ens.save(os.path.join(salida, "maquina_v3.step"))
    print("exportado en", salida)


if os.environ.get("EXPORTAR"):
    exportar()
