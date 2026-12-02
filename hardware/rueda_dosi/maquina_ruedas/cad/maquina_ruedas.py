# -*- coding: utf-8 -*-
# Mezcladora de pepitas - VERSION DE RUEDAS (la del modelo animado): 3 tubos, 3 compuertas con SG90,
# 3 ruedas dosificadoras de 50 alveolos sobre motores NEMA 17, aspa enrasadora movida por engranes,
# sensor IR a la salida de cada rueda, embudo colector, vaso de mezcla con servo 4 (bloque inferior de la v3)
# y boquilla para una manguera hasta un vaso comercial.
#
# Unidades mm. Mundo: z = 0 es la cara de arriba de la base de MDF, z hacia arriba.
# Marco local de cada modulo de rueda: centro de la rueda en el origen, X radial hacia afuera,
# Y = eje de la rueda (+Y hacia la tapa frontal), Z hacia arriba. theta se mide en el plano XZ desde +X hacia +Z;
# la rueda gira con theta decreciente: boca de llenado arriba (90), aspa (80), salida abajo (-90).
import math, os
import cadquery as cq
import maquina_v3 as M

V = cq.Vector


def W(s):
    return cq.Workplane("XY").add(s)


def caja(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cilZ(r, z0, z1, x=0.0, y=0.0):
    return W(cq.Solid.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1)))


def cilY(r, y0, y1, x=0.0, z=0.0):
    return W(cq.Solid.makeCylinder(r, y1 - y0, V(x, y0, z), V(0, 1, 0)))


def prisma_XZ(puntos, y0, y1):
    """Poligono en el plano XZ (lista de (x, z)) extruido a lo largo de Y entre y0 e y1."""
    w = cq.Wire.makePolygon([V(x, y0, z) for x, z in puntos], close=True)
    return W(cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), V(0, y1 - y0, 0)))


def engrane(m, z, y0, y1, cx=0.0, cz=0.0, fase=0.0):
    """Engrane recto de modulo m y z dientes (perfil trapezoidal aproximado al evolvente), eje paralelo a Y."""
    r, ra, rf = m * z / 2, m * z / 2 + m, m * z / 2 - 1.25 * m
    paso = 2 * math.pi / z
    pts = []
    for k in range(z):
        a = fase + k * paso
        for ang, rr in ((a - paso * 0.30, rf), (a - paso * 0.16, ra), (a + paso * 0.16, ra), (a + paso * 0.30, rf)):
            pts.append((cx + rr * math.cos(ang), cz + rr * math.sin(ang)))
    return prisma_XZ(pts, y0, y1)


# ====================================================================== parametros
# pepita y rueda
D_PEP = 4.05
N_ALV = 50
R_W, E_W = 56.0, 6.0                  # rueda D112 x 6 (y -3..3)
R_C_ALV = 53.75                       # centro de la pepita en el alveolo
A_ALV = 4.5                           # ancho del alveolo (cabe una de 4.05, dos no)
# engranes (modulo 1): rueda 100 dientes (r 50), pinon del aspa 24 dientes (r 12), distancia 62
M_G, Z_G, Z_P = 1.0, 100, 24
DIST_P = M_G * (Z_G + Z_P) / 2        # 62
TH_P = 70.0                           # angulo del eje del aspa: su lobulo no invade la columna de llenado (x > 5.7)
PX, PZ = DIST_P * math.cos(math.radians(TH_P)), DIST_P * math.sin(math.radians(TH_P))
R_ASPA = DIST_P - R_W - 0.3           # 5.7: la punta del aspa pasa a 0.3 mm del canto de la rueda
Y_G0, Y_G1 = -7.5, -3.0               # engrane pegado a la cara trasera de la rueda
# motor NEMA 17 y carcasa
NEMA, NEMA_L, NEMA_BOSS, NEMA_TOR = 42.3, 40.0, 22.0, 31.0
Y_PLACA0, Y_PLACA1 = -16.0, -12.0     # placa trasera (el motor atornillado detras)
R_ARO_I, R_ARO_E = 56.5, 61.5         # aro: 0.5 mm de luz con el canto de la rueda (no cabe media pepita)
Y_TAPA0, Y_TAPA1 = 3.5, 7.5
R_LOBULO = 16.0                       # lobulo de la carcasa que encierra pinon y aspa
# boca de llenado (arriba) y salida (abajo)
VENT_X = 4.5                          # ventana de llenado x en [-4.5, 4.5] (un alveolo y medio)
VENT_Y = 3.5
D_SAL = 7.0
# compuerta deslizante (se mueve en Y), justo encima del canto de la rueda
Z_COMP0, Z_COMP1 = 56.75, 58.25       # placa de 1.5 mm
COMP_X0, COMP_X1 = -7.0, 4.8          # no invade el barrido del aspa (x > 5.07)
CARRERA_C = 9.0                       # abierta: 9 mm hacia el frente
Y_COMP_ATA = -3.3                     # borde de ataque con la compuerta cerrada (justo detras de la ventana; el pinon esta en y < -3.5)
R_HORN_C = 10.0
PHI_C = math.degrees(math.asin(CARRERA_C / 2 / R_HORN_C))   # 26.7 grados
# tolva (bloque de llenado) y tubo
TUBO_OD, TUBO_ID, TUBO_L = 16.0, 12.0, 70.0
TORN_TOLVA_X, TORN_TOLVA_Y = -12.0, (-9.0, 0.0)   # dos M3 del lado -x (el +x es del pinon)
Z_BLQ1 = 90.0
# servo de la compuerta (invertido: eje hacia abajo) sobre una mensula al frente del bloque
X_SRV, Y_SRV, Z_OREJA = -9.5, 30.0, 94.0
# pie del modulo (apoya en la placa intermedia)
FOOT_X0, FOOT_X1, Z_PIE = 38.0, 58.0, -80.0
# modulos en el mundo
ANG_MOD = [90.0, 210.0, 330.0]        # R, G, B
R_MOD = 85.0
# placa intermedia (MDF) y embudo
DECK_Z0, DECK_E = 315.0, 6.0
DECK_TOP = DECK_Z0 + DECK_E
Z_EJE = DECK_TOP - Z_PIE              # altura del eje de las ruedas
R_EMB_TOP, E_EMB = 97.0, 2.0
Z_EMB_SAL = 227.0                     # fondo del cono (pico de 10 mm encima del vaso)
# bloque inferior: el de la v3 con patas de 140 mm (la mesa de la v3 queda en z = 0)
M.LEGS_H = 140.0
M.Z_TABLE = M.Z_BASE_TOP - M.E_BASE - M.LEGS_H     # -225
OFF = -M.Z_TABLE                                    # 225: se suma a todo lo de la v3
# vaso comercial final (supuesto: vaso plastico D70 x 80) y manguera ID 8
VASO_POS = (0.0, -128.0)
VASO_D, VASO_H = 70.0, 80.0
MANG_ID, MANG_OD = 8.0, 11.0


# ====================================================================== piezas de cada modulo (marco local)
def rueda(fase=0.0):
    """R1_rueda: disco D112 x 6 con 50 alveolos abiertos en el canto, engrane de 100 dientes atras y cubo con
    agujero en D para el eje del NEMA 17 (5 mm, plano a 4.5) y prisionero M3."""
    disco = cilY(R_W, -E_W / 2, E_W / 2)
    for k in range(N_ALV):
        t = math.radians(90 + k * 360.0 / N_ALV + fase)
        c, s = math.cos(t), math.sin(t)
        # alveolo: fondo redondo en R_C_ALV y canal radial abierto hacia el canto
        disco = disco.cut(cilY(A_ALV / 2, -E_W, E_W, R_C_ALV * c, R_C_ALV * s))
        pts = [(R_C_ALV * c - A_ALV / 2 * s, R_C_ALV * s + A_ALV / 2 * c), ((R_W + 2) * c - A_ALV / 2 * s, (R_W + 2) * s + A_ALV / 2 * c),
               ((R_W + 2) * c + A_ALV / 2 * s, (R_W + 2) * s - A_ALV / 2 * c), (R_C_ALV * c + A_ALV / 2 * s, R_C_ALV * s - A_ALV / 2 * c)]
        disco = disco.cut(prisma_XZ(pts, -E_W, E_W))
    # engrane (fase: un hueco mira al pinon en theta = TH_P)
    paso = 360.0 / Z_G
    g = engrane(M_G, Z_G, Y_G0, Y_G1, fase=math.radians(TH_P + paso / 2 + fase))
    cubo = cilY(8.0, -11.5, Y_G0)
    pieza = disco.union(g).union(cubo)
    # agujero en D (5.1 con plano a 4.6) a todo lo largo + prisionero
    d = cilY(2.55, -12, 4).intersect(caja(-2.55, 2.55 - 0.5, -12, 4, -2.55, 2.55))
    pieza = pieza.cut(d).cut(cilZ(1.25, 0, 9, 0, -9.5))
    return pieza


def aspa(fase=0.0):
    """R4_aspa: pinon de 24 dientes + aspa de 4 palas (punta R5.7) en el plano de la rueda; gira sobre un tornillo M3.
    fase = giro del pinon en grados (cuando la rueda gira d, el pinon gira -d * 100 / 24)."""
    p = engrane(M_G, Z_P, Y_G0, Y_G1 - 0.5, PX, PZ, fase=math.radians(TH_P + 180 + fase))
    eje = cilY(3.0, Y_G1 - 0.5, -2.8, PX, PZ)
    palas = cilY(2.6, -2.8, 2.8, PX, PZ)
    for i in range(4):
        a = math.radians(45 + 90 * i + fase)
        c, s = math.cos(a), math.sin(a)
        pts = [(PX - 0.8 * s, PZ + 0.8 * c), (PX + R_ASPA * c - 0.8 * s, PZ + R_ASPA * s + 0.8 * c),
               (PX + R_ASPA * c + 0.8 * s, PZ + R_ASPA * s - 0.8 * c), (PX + 0.8 * s, PZ - 0.8 * c)]
        palas = palas.union(prisma_XZ(pts, -2.8, 2.8))
    return p.union(eje).union(palas).cut(cilY(1.65, -20, 10, PX, PZ))


def _contorno_carcasa(r):
    """Circulo de la carcasa + lobulo alrededor del pinon/aspa (como solido de prueba en Y amplio)."""
    return cilY(r, -40, 40).union(cilY(R_LOBULO, -40, 40, PX, PZ))


def carcasa():
    """R2_carcasa: placa trasera (monta el NEMA 17), aro alrededor de la rueda con ventana de llenado arriba,
    salida abajo con boquilla para el sensor, ranura de la compuerta, lobulo del pinon y pie a la placa intermedia."""
    placa = cilY(63.0, Y_PLACA0, Y_PLACA1).union(cilY(R_LOBULO, Y_PLACA0, Y_PLACA1, PX, PZ))
    placa = placa.cut(cilY(NEMA_BOSS / 2 + 0.25, Y_PLACA0 - 1, Y_PLACA1 + 1))
    for sx in (-1, 1):
        for sz in (-1, 1):
            placa = placa.cut(cilY(1.6, Y_PLACA0 - 1, Y_PLACA1 + 1, sx * NEMA_TOR / 2, sz * NEMA_TOR / 2))
    placa = placa.cut(cilY(1.6, Y_PLACA0 - 1, Y_PLACA1 + 1, PX, PZ))          # tornillo-eje M3 del aspa
    aro = cilY(R_ARO_E, Y_PLACA1, Y_TAPA0).union(cilY(R_LOBULO, Y_PLACA1, Y_TAPA0, PX, PZ))
    # pie: bloque bajo el aro, del lado de afuera (la salida queda sobre el hueco de la placa intermedia)
    pie = caja(FOOT_X0, FOOT_X1, Y_PLACA0, Y_TAPA0, Z_PIE, -25.0)
    cuerpo = placa.union(aro).union(pie)
    # cavidades: rueda + engrane, pinon, aspa
    cuerpo = cuerpo.cut(cilY(R_ARO_I, Y_PLACA1, Y_TAPA0 + 1))
    cuerpo = cuerpo.cut(cilY(M_G * Z_P / 2 + M_G + 0.6, Y_PLACA1, Y_G1 + 0.3, PX, PZ))
    cuerpo = cuerpo.cut(cilY(R_ASPA + 0.6, Y_G1 - 0.5, Y_TAPA0 + 1, PX, PZ))
    # ventana de llenado (arriba) y salida (abajo)
    cuerpo = cuerpo.cut(caja(-VENT_X, VENT_X, -VENT_Y, VENT_Y, 50.0, 70.0))
    cuerpo = cuerpo.cut(cilZ(D_SAL / 2, -75.0, -50.0))
    boq = cilZ(5.5, -67.5, -R_ARO_E + 1).cut(cilZ(D_SAL / 2, -80, -50)).intersect(caja(-10, 10, Y_PLACA0, Y_TAPA0, -80, -50))
    cuerpo = cuerpo.union(boq)
    # ranura de la compuerta a traves del aro (la compuerta entra desde el frente)
    cuerpo = cuerpo.cut(caja(COMP_X0 - 0.3, COMP_X1 + 0.3, Y_COMP_ATA - 0.3, Y_TAPA0 + 1, Z_COMP0 - 0.15, Z_COMP1 + 0.15))
    # agujeros roscados (M3 rosca directa 2.5) para la tapa y para la tolva
    for a in (45, 135, 225, 315, 0, 180):
        x, z = 59.0 * math.cos(math.radians(a)), 59.0 * math.sin(math.radians(a))
        cuerpo = cuerpo.cut(cilY(1.25, Y_TAPA0 - 8, Y_TAPA0 + 1, x, z))
    for yy in TORN_TOLVA_Y:
        cuerpo = cuerpo.cut(cilZ(1.25, 50, 64, TORN_TOLVA_X, yy))
    # agujeros pasantes M3 del pie a la placa intermedia
    for x in (44.0, 52.0):
        cuerpo = cuerpo.cut(cilZ(1.6, Z_PIE - 1, -20, x, -6.0))
    return cuerpo


def tapa():
    """R3_tapa: tapa frontal (imprimir en PETG transparente o cortar en acrilico de 4 mm) con ranura para la compuerta."""
    t = cilY(R_ARO_E, Y_TAPA0, Y_TAPA1).union(cilY(R_LOBULO, Y_TAPA0, Y_TAPA1, PX, PZ))
    t = t.cut(cilY(5.0, Y_TAPA0 - 1, Y_TAPA1 + 1))                                 # punta del eje del motor
    t = t.cut(cilY(1.6, Y_TAPA0 - 1, Y_TAPA1 + 1, PX, PZ))                         # tornillo-eje del aspa
    for a in (45, 135, 225, 315, 0, 180):
        t = t.cut(cilY(1.6, Y_TAPA0 - 1, Y_TAPA1 + 1, 59.0 * math.cos(math.radians(a)), 59.0 * math.sin(math.radians(a))))
    t = t.cut(caja(COMP_X0 - 0.3, COMP_X1 + 0.3, Y_TAPA0 - 1, Y_TAPA1 + 1, Z_COMP0 - 0.15, Z_COMP1 + 0.15))
    return t


def tolva():
    """R5_tolva: bloque de llenado sobre la ventana: alojamiento del tubo D16, cono D12 -> D7 (deja caer de a una),
    hueco del aspa, ranura de la compuerta y mensula del servo al frente."""
    b = caja(-16, 16, Y_PLACA1, Y_TAPA1, 50.0, Z_BLQ1)
    b = b.cut(_contorno_carcasa(R_ARO_E))                                    # asiento sobre el aro (y el lobulo)
    b = b.cut(cilY(R_LOBULO + 0.4, -40, 40, PX, PZ))
    # paso de pepitas: alojamiento del tubo, cono y canal hasta la ventana
    b = b.cut(cilZ(TUBO_OD / 2 + 0.15, Z_BLQ1 - 8, Z_BLQ1 + 1))
    b = b.cut(cilZ(TUBO_ID / 2, 70.0, Z_BLQ1))
    b = b.cut(W(cq.Solid.makeCone(3.5, TUBO_ID / 2, 6.0, V(0, 0, 64.0), V(0, 0, 1))))
    b = b.cut(cilZ(3.5, 55.0, 64.5))
    # ranura de la compuerta y agujeros de los tornillos al aro
    b = b.cut(caja(COMP_X0 - 0.3, COMP_X1 + 0.3, Y_COMP_ATA - 0.3, Y_TAPA1 + 1, Z_COMP0 - 0.15, Z_COMP1 + 0.15))
    for yy in TORN_TOLVA_Y:
        b = b.cut(cilZ(1.6, 50, Z_BLQ1 + 1, TORN_TOLVA_X, yy))
    # mensula del servo: placa horizontal al frente, a la altura de las orejas, con ventana para el cuerpo
    mensula = caja(-20.0, 12.0, Y_TAPA1, Y_SRV + 12.0, Z_OREJA, Z_OREJA + 3.0)
    brazo = caja(-2.0, 12.0, Y_TAPA1, Y_TAPA1 + 4.0, 64.0, Z_OREJA + 3.0)                  # bajada que la une al bloque (al lado del servo)
    b = b.union(mensula).union(brazo).cut(cilZ(TUBO_OD / 2 + 0.3, Z_BLQ1 - 8.0, 200.0))    # paso del tubo por la mensula
    # el SG90 queda con el cuerpo largo en Y: de Y_SRV - 16.5 a Y_SRV + 5.9, ancho 12 en X
    yb0, yb1 = Y_SRV - (M.SV_L - M.SV_EJE_X), Y_SRV + M.SV_EJE_X
    b = b.cut(caja(X_SRV - 6.2, X_SRV + 6.2, yb0 - 0.2, yb1 + 0.2, Z_OREJA - 1, Z_OREJA + 4))
    for s in (-1, 1):
        b = b.cut(cilZ(0.9, Z_OREJA - 1, Z_OREJA + 4, X_SRV, (yb0 + yb1) / 2 + s * 13.85))
    return b


def compuerta(desp=0.0):
    """R6_compuerta: placa de 1.5 mm que corre en Y por la ranura del aro (cerrada = desp 0, abierta = +9),
    con chaflan en el borde de ataque, montante y orejeta con ranura para el pasador del brazo J."""
    y_ata = Y_COMP_ATA
    p = caja(COMP_X0, COMP_X1, y_ata, Y_SRV + 2.0, Z_COMP0, Z_COMP1)
    montante = caja(-6.0, 4.8, Y_SRV - 2.0, Y_SRV + 2.0, Z_COMP1, 74.5)
    orejeta = caja(-6.0, 4.8, Y_SRV - 10.0, Y_SRV + 2.0, 71.0, 74.5)
    # ranura en X para el pasador (pasador a R10 del eje del servo; y = Y_SRV + 10 sin(phi) - 4.5 en coordenadas de la placa cerrada)
    y_ran = Y_SRV - CARRERA_C / 2
    xs = [X_SRV + R_HORN_C * math.cos(math.radians(a)) for a in (-PHI_C - 3, 0, PHI_C + 3)]
    ran = caja(min(xs) - 1.9, max(xs) + 1.9, y_ran - 1.7, y_ran + 1.7, 70.0, 76.0)
    pieza = p.union(montante).union(orejeta).cut(ran)
    # chaflan de 45 grados arriba del borde de ataque: levanta la pepita de encima en vez de cizallarla
    cuna = W(cq.Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.makePolygon(
        [V(COMP_X0 - 1, y_ata - 0.01, Z_COMP1 + 0.01), V(COMP_X0 - 1, y_ata + 1.2, Z_COMP1 + 0.01), V(COMP_X0 - 1, y_ata - 0.01, Z_COMP1 - 1.2)], close=True)),
        V(COMP_X1 - COMP_X0 + 2, 0, 0)))
    pieza = pieza.cut(cuna)
    return pieza.translate((0, desp, 0))


def servo_inv(phi=0.0):
    """SG90 invertido (eje hacia abajo) colgado de la mensula; el brazo de serie apunta igual que J (angulo phi desde +X)."""
    sv = M.servo_local(90.0 - phi).rotate((0, 0, 0), (1, 0, 0), 180)
    # en servo_local el eje esta en (X_PIN0, SV_Y); al invertir pasa a (X_PIN0, -SV_Y); las orejas quedan bajo la mensula
    return sv.translate((X_SRV - M.X_PIN0, Y_SRV + M.SV_Y, Z_OREJA))


def brazo_c(phi=0.0):
    """J_brazo de la compuerta (misma pieza J de la v3), invertido; el pasador baja a la ranura de la orejeta."""
    j = M.brazo_local(0.0).rotate((0, 0, 0), (1, 0, 0), 180)
    j = j.translate((X_SRV - M.X_PIN0, Y_SRV + M.SV_Y, Z_OREJA))
    # el pasador de J queda en la direccion -Y local de la v3; se gira para que apunte a +X (perpendicular a la carrera)
    return j.rotate((X_SRV, Y_SRV, 0), (X_SRV, Y_SRV, 1), -90 + phi)


def sensor():
    """G_sensor de la v3 (tubo D5 con LED IR y fototransistor) bajo la boquilla de salida."""
    s = M.sensor_local().translate((-M.R_DESC, 0, 0))
    return s.translate((0, 0, -67.5 + 5.0))       # la cara superior del bloque (z -5 en la v3) toca la boca de la boquilla


def nema():
    """Motor NEMA 17 (referencia): cuerpo 42.3 x 42.3 x 40, resalte D22 x 2 y eje D5 x 24 hasta la rueda."""
    cuerpo = caja(-NEMA / 2, NEMA / 2, Y_PLACA0 - NEMA_L, Y_PLACA0, -NEMA / 2, NEMA / 2)
    boss = cilY(NEMA_BOSS / 2, Y_PLACA0, Y_PLACA0 + 2.0)
    eje = cilY(2.5, Y_PLACA0, Y_PLACA0 + 24.0).intersect(caja(-2.5, 2.0, Y_PLACA0, Y_PLACA0 + 24, -2.5, 2.5))
    return cuerpo.union(boss).union(eje)


def tubo():
    """R7_tubo: tubo D16/D12 x 70 (acrilico comprado o impreso en PETG transparente); entra 8 mm en la tolva."""
    z0 = Z_BLQ1 - 8.0
    return cilZ(TUBO_OD / 2, z0, z0 + TUBO_L).cut(cilZ(TUBO_ID / 2, z0 - 1, z0 + TUBO_L + 1))


def tornillo_aspa():
    """Tornillo M3 x 25 que hace de eje del aspa (referencia)."""
    return cilY(1.5, Y_PLACA0 - 2.0, Y_TAPA1 + 2.0, PX, PZ)


def phi_compuerta(desp):
    """Angulo del brazo J (desde +X) para un desplazamiento de la compuerta: 0 = cerrada (-26.7), 9 = abierta (+26.7)."""
    return math.degrees(math.asin(max(-1.0, min(1.0, (desp - CARRERA_C / 2) / R_HORN_C))))


# ---------------------------------------------------------------- partes giratorias de los actuadores comprados
# El eje del NEMA, el eje estriado + brazo de serie del SG90 y el eje del motor TT giran con la pieza que mueven;
# se separan del cuerpo para que en Fusion vayan unidos (grupo rigido) a la rueda, al brazo J o al mezclador.
def zona_horn_servo():
    """Region (marco de servo_local de la v3) que ocupa lo que gira en un SG90: eje estriado, hub y brazo de serie."""
    return M.cil(M.L_HORN_SERIE + 1.0, M.Z_TORRE + 0.01, M.Z_HORN_TOP + 1.0, M.X_PIN0, M.SV_Y)


def partir(solido, zona):
    """(parte fija, parte giratoria) de un solido segun una region."""
    return solido.cut(zona), solido.intersect(zona)


def nema_partes():
    zona = cilY(2.6, Y_PLACA0 + 2.0, Y_PLACA0 + 25.0)        # eje D5 por encima del resalte
    return partir(nema(), zona)


def servo_inv_partes(phi=0.0):
    fijo, gira = partir(M.servo_local(90.0 - phi), zona_horn_servo())
    lleva = lambda w: w.rotate((0, 0, 0), (1, 0, 0), 180).translate((X_SRV - M.X_PIN0, Y_SRV + M.SV_Y, Z_OREJA))
    return lleva(fijo), lleva(gira)


def modulo_local(phi_rueda=0.0, desp_comp=0.0, phi_srv=None):
    if phi_srv is None:
        phi_srv = phi_compuerta(desp_comp)
    return {
        "R1_rueda": rueda(phi_rueda), "R2_carcasa": carcasa(), "R3_tapa": tapa(), "R4_aspa": aspa(-phi_rueda * Z_G / Z_P),
        "R5_tolva": tolva(), "R6_compuerta": compuerta(desp_comp), "R7_tubo": tubo(), "G_sensor": sensor(),
        "motor_NEMA17": nema_partes()[0], "eje_NEMA17": nema_partes()[1],
        "servo_SG90": servo_inv_partes(phi_srv)[0], "horn_SG90": servo_inv_partes(phi_srv)[1],
        "J_brazo": brazo_c(phi_srv), "tornillo_M3_aspa": tornillo_aspa(),
    }


def a_mundo(s, ang):
    """Del marco local al mundo: el eje X local apunta en la direccion radial ANG del modulo."""
    return s.rotate((0, 0, 0), (0, 0, 1), ang).translate((R_MOD * math.cos(math.radians(ang)), R_MOD * math.sin(math.radians(ang)), Z_EJE))


# ====================================================================== estructura, embudo, bloque inferior
def embudo():
    """F_embudo: cono de 45 grados de R97 (arriba) a R5 (pico), 2 mm de pared, 3 orejas que se apoyan en la placa intermedia."""
    z_top = DECK_TOP
    h = z_top - Z_EMB_SAL
    ext = W(cq.Solid.makeCone(5.0 + E_EMB, R_EMB_TOP + E_EMB, h, V(0, 0, Z_EMB_SAL), V(0, 0, 1)))
    inte = W(cq.Solid.makeCone(5.0, R_EMB_TOP, h + 0.01, V(0, 0, Z_EMB_SAL), V(0, 0, 1)))
    e = ext.cut(inte)
    pico = cilZ(5.0 + E_EMB, Z_EMB_SAL - 5.0, Z_EMB_SAL + 0.5).cut(cilZ(5.0, Z_EMB_SAL - 6, Z_EMB_SAL + 1))
    e = e.union(pico)
    for a in (30.0, 150.0, 270.0):
        oreja = caja(R_EMB_TOP, 108.0, -8, 8, z_top, z_top + 3.0).rotate((0, 0, 0), (0, 0, 1), a)
        e = e.union(oreja)
    return e


def placa_mdf_base():
    return caja(-170, 170, -170, 170, -9.0, 0.0)


def placa_mdf_intermedia():
    p = caja(-170, 170, -170, 170, DECK_Z0, DECK_TOP).cut(cilZ(100.0, DECK_Z0 - 1, DECK_TOP + 1))
    for a in ANG_MOD:                                 # agujeros M3 de los pies de los modulos
        for x in (44.0, 52.0):
            p = p.cut(a_mundo(cilZ(1.6, Z_PIE - 2, Z_PIE + 10, x, -6.0), a))
    return p


def postes():
    return [caja(sx * 155 - 10, sx * 155 + 10, sy * 155 - 10, sy * 155 + 10, 0.0, DECK_Z0) for sx in (-1, 1) for sy in (-1, 1)]


def base_inferior():
    """B_base de la v3 SIN columnas (ahora no hay cubierta encima del vaso): apoyos del vaso, del motor, de la
    cubierta inferior, bandeja de la ESP32 y agujeros de las patas."""
    placa = M.caja(-M.BASE / 2, M.BASE / 2, -M.BASE / 2, M.BASE / 2, M.Z_BASE_TOP - M.E_BASE, M.Z_BASE_TOP)
    for a in M.ANG_APOYO:
        x, y = 23.5 * math.cos(math.radians(a)), 23.5 * math.sin(math.radians(a))
        placa = placa.union(M.cil(3.0, M.Z_BASE_TOP, M.Z_VASO_BOT, x, y)).union(M.cil(M.D_PIN_C / 2, M.Z_VASO_BOT, M.Z_VASO_BOT + M.H_PIN_C, x, y))
    for s in (-1, 1):
        placa = placa.union(M.caja(-M.M_W / 2 - 2.0 if s < 0 else M.M_W / 2, -M.M_W / 2 if s < 0 else M.M_W / 2 + 2.0, -M.M_EJE_X, M.M_L - M.M_EJE_X, M.Z_BASE_TOP, M.Z_MOTOR_TOP - 5.0))
    bx0, bx1 = M.ESP_C[0] - M.ESP_L / 2 - 0.3, M.ESP_C[0] + M.ESP_L / 2 + 0.3
    by0, by1 = M.ESP_C[1] - M.ESP_W / 2 - 0.3, M.ESP_C[1] + M.ESP_W / 2 + 0.3
    marco = M.caja(bx0 - 2, bx1 + 2, by0 - 2, by1 + 2, M.Z_BASE_TOP, M.Z_BASE_TOP + 6.0).cut(M.caja(bx0, bx1, by0, by1, M.Z_BASE_TOP - 1, M.Z_BASE_TOP + 7.0))
    for (px, py) in M.PATAS:
        placa = placa.cut(M.cil(M.D_PIN_PATA / 2, M.Z_BASE_TOP - M.E_BASE - 1, M.Z_BASE_TOP - M.E_BASE + 4.5, px, py))
    z_inf = M.Z_GATE_DECK - M.E_GATE_DECK
    for (lx, ly) in M.APOYOS_H:
        ax, ay = M.rot_xy(lx, ly, M.ANG_GATE)
        placa = placa.union(M.cil(4.0, M.Z_BASE_TOP, z_inf, ax, ay)).union(M.cil(M.D_PIN_C / 2, z_inf, z_inf + M.H_PIN_C, ax, ay))
    gx, gy = M.R_GATE * math.cos(math.radians(M.ANG_GATE)), M.R_GATE * math.sin(math.radians(M.ANG_GATE))
    placa = placa.cut(M.cil(M.DUCTO_OD / 2 + 1.0, M.Z_BASE_TOP - M.E_BASE - 1, M.Z_BASE_TOP + 1, gx, gy))
    return placa.union(marco)


def boquilla_manguera():
    """H2_boquilla: reemplaza el ducto de la v3. Entra a presion en la cubierta inferior, baja por la base y termina
    en una espiga con dos dientes para la manguera de 8 mm."""
    z1 = M.Z_GATE_DECK
    z_fin = M.Z_BASE_TOP - M.E_BASE - 22.0
    t = M.cil((M.DUCTO_OD - 0.075) / 2, z1 - M.E_GATE_DECK, z1, M.R_GATE, 0)
    t = t.union(M.cil(M.DUCTO_OD / 2, M.Z_BASE_TOP - M.E_BASE - 4.0, z1 - M.E_GATE_DECK - 2.0, M.R_GATE, 0))
    t = t.union(M.cil(6.5, z1 - M.E_GATE_DECK - 2.0, z1 - M.E_GATE_DECK, M.R_GATE, 0).intersect(M.caja(M.R_GATE + 1.0, M.R_GATE + 7.0, -7.0, 7.0, z1 - 20, z1)))
    # espiga: D8.4 con dos conos de agarre
    t = t.union(M.cil(4.2, z_fin, M.Z_BASE_TOP - M.E_BASE - 4.0, M.R_GATE, 0))
    for zc in (z_fin + 3.0, z_fin + 9.0):
        t = t.union(cq.Workplane("XY").add(cq.Solid.makeCone(4.9, 4.2, 4.0, V(M.R_GATE, 0, zc), V(0, 0, 1))))
    return t.cut(M.cil(3.0, z_fin - 1, z1 + 1, M.R_GATE, 0))


def manguera():
    """Manguera de silicona ID 8 / OD 11 (comprada): de la espiga baja hasta dentro del vaso comercial."""
    gx, gy = 0.0, -M.R_GATE
    z0 = M.Z_BASE_TOP - M.E_BASE - 22.0 + OFF
    pts = [V(gx, gy, z0 + 6), V(gx, gy, z0 - 6), V(gx, gy - 22, z0 - 18), V(gx, gy - 52, z0 - 26),
           V(VASO_POS[0], VASO_POS[1] + 28, VASO_H + 6), V(VASO_POS[0], VASO_POS[1] + 8, VASO_H - 10)]
    ruta = cq.Workplane("XY").spline([p.toTuple() for p in pts], includeCurrent=False)
    plano = cq.Plane(origin=pts[0].toTuple(), xDir=(1, 0, 0), normal=(0, 0, -1))
    return cq.Workplane(plano).circle(MANG_OD / 2).circle(MANG_ID / 2).sweep(ruta, isFrenet=True)


def vaso_comercial():
    x, y = VASO_POS
    return cilZ(VASO_D / 2, 0, VASO_H, x, y).cut(cilZ(VASO_D / 2 - 1.5, 1.5, VASO_H + 1, x, y))


def inferior():
    """Bloque inferior de la v3 llevado a este mundo (+225)."""
    P = M.piezas()
    sube = lambda s: s.translate((0, 0, OFF))
    out = {"B_base_inferior": sube(base_inferior()), "C_vaso": sube(P["C_vaso"]), "D_mezclador": sube(P["D_mezclador"]),
           "ESP32": sube(P["ESP32"]), "H_cubierta_inferior": sube(P["H_cubierta_inferior"]),
           "I_barra_compuerta": sube(P["I_barra_compuerta"]),
           "J_brazo_4": sube(P["J_brazo_compuerta"]), "H2_boquilla": sube(M.rot_z(boquilla_manguera(), M.ANG_GATE))}
    for k in range(1, 5):
        out["L_pata_%d" % k] = sube(P["L_pata_%d" % k])
    # motor TT: el eje con planos gira con el mezclador
    out["motor_DC"], out["eje_motor_DC"] = (sube(w) for w in partir(M.motor_dc(), M.cil(3.2, M.Z_MOTOR_TOP + 0.01, M.Z_MOTOR_TOP + M.M_L_EJE + 1.0)))
    # servo 4: mismo modelo que en la v3, separado en cuerpo y brazo de serie
    fijo, gira = partir(M.servo_local(), zona_horn_servo())
    out["servo_SG90_4"] = sube(M.rot_z(fijo.translate((0, 0, M.Z_GATE_DECK)), M.ANG_GATE))
    out["horn_SG90_4"] = sube(M.rot_z(gira.translate((0, 0, M.Z_GATE_DECK)), M.ANG_GATE))
    return out


def piezas(phi_rueda=0.0, desp_comp=0.0):
    P = {}
    for ang, n in zip(ANG_MOD, "RGB"):
        for k, s in modulo_local(phi_rueda, desp_comp).items():
            P["%s_%s" % (k, n)] = a_mundo(s, ang)
    P["F_embudo"] = embudo()
    P["MDF_base"] = placa_mdf_base()
    P["MDF_intermedia"] = placa_mdf_intermedia()
    for k, s in enumerate(postes()):
        P["perfil_2020_%d" % (k + 1)] = s
    P.update(inferior())
    P["manguera"] = manguera()
    P["vaso_comercial"] = vaso_comercial()
    return P


def inter(a, b):
    try:
        return a.val().intersect(b.val()).Volume()
    except Exception as e:
        return -1.0


if __name__ == "__main__":
    import sys
    P = piezas()
    zmin, zmax = 1e9, -1e9
    for n, s in P.items():
        bb = s.val().BoundingBox()
        zmin, zmax = min(zmin, bb.zmin), max(zmax, bb.zmax)
    print("piezas:", len(P), "| alto total desde la mesa: %.1f mm (z %.1f a %.1f)" % (zmax + 9.0, zmin, zmax))
    nombres = list(P)
    malos = 0
    for i in range(len(nombres)):
        for j in range(i + 1, len(nombres)):
            bi, bj = P[nombres[i]].val().BoundingBox(), P[nombres[j]].val().BoundingBox()
            if bi.xmax < bj.xmin or bj.xmax < bi.xmin or bi.ymax < bj.ymin or bj.ymax < bi.ymin or bi.zmax < bj.zmin or bj.zmax < bi.zmin:
                continue
            v = inter(P[nombres[i]], P[nombres[j]])
            if v > 0.01 or v < 0:
                malos += 1
                print("  %-26s x %-26s : %9.3f" % (nombres[i], nombres[j], v))
    print("pares con interferencia:", malos)
