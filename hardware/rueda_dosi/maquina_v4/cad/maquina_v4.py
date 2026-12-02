# -*- coding: utf-8 -*-
# Maquina v4: mezcladora de pepitas con 3 RUEDAS DOSIFICADORAS (la del modelo animado aprobado por el usuario).
# Unidades mm. Z hacia arriba, z = 0 es la cara superior de la base (MDF). Holgura se suma al DIAMETRO.
#
# Cada modulo de color se dibuja en su marco LOCAL y luego se gira alrededor de Z:
#   origen = centro de la rueda, X = radial hacia afuera, Y = tangencial (Z x X), Z = arriba.
#   La rueda esta en el plano XZ (espesor en Y). +Y = cara delantera (tapa), -Y = lado del motor.
#   Angulo theta en la rueda: desde +X hacia +Z. Boca de llenado en theta = 90 (arriba), aspa en 70,
#   sensor IR en 0, salida en -90 (abajo). La rueda gira con theta decreciente.
#
# Piezas impresas: P01..P18 (ver PIEZAS_IMPRESAS). Laminas cortadas: L1 base, L2 cubierta media, L3 placa superior.
# Compradas (solo referencia): NEMA 17, acople 5-5, eje D5, rodamientos 625ZZ, SG90 x4, motor DC amarillo,
# perfiles 2020, LED IR + fototransistor 3 mm, manguera de silicona D8 x D10, frasco.
import math, os
import cadquery as cq
from generadores_mecanicos import perfil_engrane, hueco_en_d, distancia_centros

# ------------------------------------------------------------------ pepita y rueda
D_PEP = 4.05
N_ALV = 50
R_W = 50.0                 # radio de la rueda (paso en el canto 6.28 mm)
E_W = 5.0                  # espesor de la rueda (la pepita de 4.05 cabe; dos de lado no)
D_ALV = 4.5                # alveolo en U abierto al canto
R_ALV = 47.5               # centro de la pepita en el alveolo (su borde queda 0.5 bajo el canto)
H_RUEDA_CARC = 0.25        # luz axial rueda-tapas
R_ARO_I, R_ARO_E = R_W + 0.3, 53.0     # aro de la carcasa
Y_TD0 = E_W / 2 + H_RUEDA_CARC         # 2.75: cara interior de la tapa delantera
E_TAPA = 3.0
R_TAPA = 53.0
D_EJE = 5.0
TH_BOCA, TH_ASPA, TH_IR, TH_SAL = 90.0, 70.0, 3.6, -90.0    # IR y salida en multiplos de 7.2 desde la boca: en cada parada hay un alveolo centrado
R_ASPA_EJE = 59.0          # eje del aspa enrasadora (= distancia entre centros de los engranes)
R_ASPA_PUNTA = 8.7         # la punta pasa 0.3 mm sobre el canto
MOD_ENG, Z_ENG_RUEDA, Z_PINON = 1.0, 82, 36
assert abs(distancia_centros(MOD_ENG, Z_ENG_RUEDA, Z_PINON) - R_ASPA_EJE) < 1e-9
Y_ENG0, Y_ENG1 = -19.0, -14.0          # engranes detras de la tapa trasera

# boca de llenado + compuerta (servo invertido)
Z_BOCA0 = R_ARO_E + 0.3                # 53.3: base del bloque
Z_RAN0, Z_RAN1 = 54.4, 57.6            # ranura de la bandera + cuerno (la bandera levanta la 2a pepita 1.5 mm al cerrar)
Z_BAND0, Z_BAND1 = 54.6, 55.8          # bandera de 1.2 mm
Z_BOCA1 = 64.0
Z_ZOCALO = 59.0                        # alojamiento del tubo de fila
X_SERVO = -17.0                        # eje del servo (radio de la bandera 17)
Z_OREJA = Z_BAND1 + 16.0               # 71.8: cara de las orejas del SG90 invertido
D_FILA, FILA_OD = 5.0, 9.0
L_FILA1, L_FILA2, EMB_D, EMB_H = 95.0, 92.0, 16.0, 9.5

# rodamientos, motor
Y_ROD = [(-27.0, -22.0), (-43.0, -38.0)]      # 625ZZ: D16 x 5
Y_TORRE0, Y_TORRE1 = -46.0, -20.0
Y_ACOPLE0, Y_ACOPLE1 = -72.0, -47.0
Y_NEMA_CARA = -84.0
NEMA, NEMA_L = 42.3, 40.0
Z_PIE = -55.0                          # cara superior de la cubierta media (pies de todo el modulo)

# ------------------------------------------------------------------ maquina
R_MOD = 100.0
ANG = [90.0, 210.0, 330.0]             # R, G, B
Z_EJE = 340.0
Z_CUB = Z_EJE + Z_PIE                  # 285: cara superior de la cubierta media (L2)
E_CUB = 6.0
BASE = 340.0
POSTE, Z_POSTE = 20.0, 520.0
P_POSTE = 155.0
# embudo, vaso, mezclador, compuerta 4
Z_EMB1, R_EMB1, Z_EMB0, R_EMB0 = 240.0, 58.0, 196.0, 3.5
Z_VASO0, Z_VASO1, R_VASO_I, R_VASO_E, E_FONDO = 126.0, 190.0, 30.0, 32.0, 4.0
Z_FONDO = Z_VASO0 + E_FONDO            # 130: piso interior
R_ASPA_MEZ = 28.5
D_SAL = 7.0
SAL = (0.0, -(R_VASO_I - D_SAL / 2))   # orificio de salida pegado a la pared, hacia -Y
Z_REPISA0, Z_REPISA1 = 122.0, 126.0
Z_BLQ0 = 110.5
Z_BAND4_0, Z_BAND4_1 = 115.4, 116.6
Z_OREJA4 = Z_BAND4_0 - 16.0            # 99.4: servo derecho, la bandera va sobre el cuerno
SERVO4 = (0.0, SAL[1] - 17.0)          # eje del servo 4
# motor DC (TT amarillo, SUPUESTO 65 x 18.5 x 22.5, eje 5.4 con planos 3.7 a 11 del extremo)
M_L, M_W, M_H, M_EJE = 65.0, 18.5, 22.5, 11.0
Z_M1 = 120.0
Z_M0 = Z_M1 - M_H
FRASCO = (25.0, -50.0, 60.0, 70.0)     # x, y, diametro, alto (SUPUESTO: frasco comun)
PATAS_VASO = (0.0, 125.0, 235.0)       # patas del soporte del vaso (lejos de la cuna del motor y del frasco)


# ------------------------------------------------------------------ utilidades
def caja(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cil(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").circle(r).extrude(z1 - z0).translate((x, y, z0))


def wp_xz(y1):
    """Plano XZ: coordenadas (x, z); extruir d va de y1 a y1 - d."""
    return cq.Workplane(cq.Plane(origin=(0, y1, 0), xDir=(1, 0, 0), normal=(0, -1, 0)))


def cil_y(r, y0, y1, x=0.0, z=0.0):
    return wp_xz(y1).center(x, z).circle(r).extrude(y1 - y0)


def cil_x(r, x0, x1, y=0.0, z=0.0):
    return cq.Workplane("YZ").circle(r).extrude(x1 - x0).translate((x0, y, z))


def polar(r, th):
    t = math.radians(th)
    return r * math.cos(t), r * math.sin(t)


def sector(cx, cy, r, a0, a1, z0, z1):
    """Sector circular (de a0 a a1 grados) con vertice en (cx, cy), extruido de z0 a z1."""
    am = (a0 + a1) / 2.0
    p = lambda a: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    return cq.Workplane("XY").moveTo(cx, cy).lineTo(*p(a0)).threePointArc(p(am), p(a1)).close().extrude(z1 - z0).translate((0, 0, z0))


def rot_z(w, ang):
    return w.rotate((0, 0, 0), (0, 0, 1), ang)


def a_mundo(w, ang):
    """Del marco local de un modulo al mundo."""
    ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return rot_z(w, ang).translate((R_MOD * ux, R_MOD * uy, Z_EJE))


def punto_mundo(x, y, z, ang):
    a = math.radians(ang)
    return (R_MOD * math.cos(a) + x * math.cos(a) - y * math.sin(a), R_MOD * math.sin(a) + x * math.sin(a) + y * math.cos(a), Z_EJE + z)


def linea(p0, p1, r):
    """Cilindro entre dos puntos."""
    v = cq.Vector(*p1) - cq.Vector(*p0)
    return cq.Workplane(cq.Plane(origin=p0, xDir=v.cross(cq.Vector(0, 0, 1)) if abs(v.z) < v.Length * 0.999 else cq.Vector(1, 0, 0), normal=v)).circle(r).extrude(v.Length)


# ================================================================== PIEZAS DEL MODULO (marco local)
def rueda():
    """P01_rueda (x3): disco D100 x 5 con 50 alveolos en U de 4.5, cubo D12 hacia el motor, agujero en D para el eje."""
    w = wp_xz(E_W / 2).circle(R_W).extrude(E_W)
    # un alveolo en U dibujado en theta = 90 (circulo D4.5 en R47.5 + ranura hasta el canto) y girado 49 veces
    alv = wp_xz(E_W / 2 + 1).center(0, R_ALV).circle(D_ALV / 2).extrude(E_W + 2)
    alv = alv.union(wp_xz(E_W / 2 + 1).center(0, R_ALV + 2.5).rect(D_ALV, 5.0).extrude(E_W + 2))
    for k in range(N_ALV):
        th = TH_BOCA + k * 360.0 / N_ALV
        w = w.cut(alv.rotate((0, 0, 0), (0, 1, 0), 90.0 - th))       # giro de a = 90 - theta alrededor de +Y lleva theta=90 a theta
    w = w.union(cil_y(6.0, -12.0, E_W / 2))
    d = wp_xz(E_W / 2 + 1).polyline(hueco_en_d(D_EJE, 4.5, 0.15)).close().extrude(E_W / 2 + 14)
    w = w.cut(d)
    w = w.cut(cil_x(1.25, 0, 8, -8.0, 0))               # prisionero M3 radial (rosca directa D2.5)
    return w


def carcasa_trasera():
    """P02_carcasa_trasera (x3): tapa trasera D106 + aro (abierto en boca y salida, ventana del aspa) + pie a la cubierta media."""
    tapa = wp_xz(-Y_TD0).circle(R_TAPA).extrude(E_TAPA)
    tapa = tapa.union(cil_y(7.0, -Y_TD0 - E_TAPA, -Y_TD0, *polar(R_ASPA_EJE, TH_ASPA)))          # oreja para el eje del aspa
    aro = wp_xz(Y_TD0).circle(R_ARO_E).circle(R_ARO_I).extrude(2 * Y_TD0)
    for th in (45, 135, 225, 315):                                                             # orejas de tornillo M2.5
        aro = aro.union(cil_y(3.2, -Y_TD0, Y_TD0, *polar(55.5, th)))
    w = tapa.union(aro)
    # pie: placa horizontal hasta la cubierta media + nervio
    pie = caja(-45, 45, -12, -Y_TD0, Z_PIE, Z_PIE + 5).union(caja(-20, 20, -Y_TD0 - E_TAPA, -Y_TD0, Z_PIE, -40))
    pie = pie.union(caja(-20, 20, -12, -Y_TD0 - E_TAPA, Z_PIE, -40).cut(cil_y(16, -13, -2, 0, -24)))
    w = w.union(pie)
    for th in (45, 135, 225, 315):
        w = w.cut(cil_y(1.05, -Y_TD0 - 0.1, Y_TD0 + 0.1, *polar(55.5, th)))                   # piloto M2.5
    for x in (-37, 37):
        w = w.cut(cil(1.7, Z_PIE - 1, Z_PIE + 6, x, -7.5))                                      # M3 a la cubierta media
    # aberturas del aro: boca (5.0 en x), salida (5.0), ventana del aspa
    w = w.cut(caja(-D_FILA / 2, D_FILA / 2, -Y_TD0 - 0.01, Y_TD0 + 0.01, R_W - 1, R_ARO_E + 1))
    w = w.cut(caja(-D_FILA / 2, D_FILA / 2, -Y_TD0 - 0.01, Y_TD0 + 0.01, -R_ARO_E - 1, -R_W + 1))
    w = w.cut(cil_y(R_ASPA_PUNTA + 0.8, -Y_TD0, Y_TD0 + 0.01, *polar(R_ASPA_EJE, TH_ASPA)))
    w = w.cut(cil_y(9.0, -Y_TD0 - E_TAPA - 1, 0, 0, 0))                                         # paso del cubo D12... (agujero D18 en la tapa)
    w = w.cut(cil_y(3.3, -Y_TD0 - E_TAPA - 1, 0, *polar(R_ASPA_EJE, TH_ASPA)))                 # cojinete del cubo del aspa (D6 + 0.6)
    w = w.cut(cil_y(1.6, -Y_TD0 - E_TAPA - 1, 0, *polar(R_ALV, TH_IR)))                         # fototransistor 3 mm
    return w


def tapa_delantera():
    """P03_tapa_delantera (x3): tapa D106 x 3 con orejas de tornillo, agujero del LED IR y del eje del aspa."""
    w = wp_xz(Y_TD0 + E_TAPA).circle(R_TAPA).extrude(E_TAPA)
    w = w.union(cil_y(7.0, Y_TD0, Y_TD0 + E_TAPA, *polar(R_ASPA_EJE, TH_ASPA)))
    for th in (45, 135, 225, 315):
        w = w.union(cil_y(3.2, Y_TD0, Y_TD0 + E_TAPA, *polar(55.5, th))).cut(cil_y(1.4, Y_TD0 - 1, Y_TD0 + E_TAPA + 1, *polar(55.5, th)))
    w = w.cut(cil_y(1.6, Y_TD0 - 1, Y_TD0 + E_TAPA + 1, *polar(R_ALV, TH_IR)))                   # LED IR 3 mm
    w = w.cut(cil_y(1.65, Y_TD0 - 1, Y_TD0 + E_TAPA + 1, *polar(R_ASPA_EJE, TH_ASPA)))           # punta D3 del aspa
    return w


def engrane_rueda():
    """P04_engrane_rueda (x3): Z82 modulo 1, 5 mm, agujero en D y prisionero M3 radial."""
    pts = perfil_engrane(MOD_ENG, Z_ENG_RUEDA, holgura_diente=0.1, fase_deg=TH_ASPA + 180.0 / Z_ENG_RUEDA)   # hueco hacia el pinon
    w = wp_xz(Y_ENG1).polyline(pts).close().extrude(Y_ENG1 - Y_ENG0)
    w = w.cut(wp_xz(Y_ENG1 + 1).polyline(hueco_en_d(D_EJE, 4.5, 0.15)).close().extrude(Y_ENG1 - Y_ENG0 + 2))
    return w.cut(cil_x(1.25, 0, 12, (Y_ENG0 + Y_ENG1) / 2, 0))          # prisionero M3 radial en el disco


def aspa():
    """P05_aspa (x3): estrella de 4 aspas (punta R8.7, 4 mm) + cubo D6 que pasa la tapa trasera + pinon Z36 + punta D3 a la tapa delantera."""
    ax, az = polar(R_ASPA_EJE, TH_ASPA)
    w = None
    for i in range(4):
        b = wp_xz(2.0).center(ax, az).rect(R_ASPA_PUNTA * 2, 2.0).extrude(4.0).rotate((ax, 0, az), (ax, 1, az), 45 * (i % 2) + 90 * (i // 2))
        w = b if w is None else w.union(b)
    w = w.union(cil_y(3.0, Y_ENG1, 2.0, ax, az))                                                  # cubo D6
    w = w.union(cil_y(1.5, 2.0, Y_TD0 + E_TAPA, ax, az))                                         # punta D3
    pts = perfil_engrane(MOD_ENG, Z_PINON, holgura_diente=0.1, fase_deg=TH_ASPA + 180.0, cx=ax, cy=az)     # diente hacia la rueda
    w = w.union(wp_xz(Y_ENG1).polyline(pts).close().extrude(Y_ENG1 - Y_ENG0))
    return w


def boca():
    """P06_boca_compuerta (x3): bloque sobre el aro con el paso D5 de la fila, ranura de la bandera, zocalo del tubo
    y soporte del SG90 invertido (orejas bajo la placa a z 71.8)."""
    w = caja(-40, 8, -9, 9, Z_BOCA0, Z_BOCA1)
    w = w.union(cil(FILA_OD / 2 + 2.5, Z_BOCA0, Z_BOCA1, 0, 0))
    # paredes laterales y placa del servo
    for s in (-1, 1):
        w = w.union(caja(-40, -6, 6.5 if s > 0 else -9, 9 if s > 0 else -6.5, Z_BOCA1, Z_OREJA))
    placa = caja(-40, -6, -9, 9, Z_OREJA, Z_OREJA + 3.0)
    xc = X_SERVO - 5.3                                     # centro del cuerpo del servo
    placa = placa.cut(caja(X_SERVO - 16.5 - 0.2, X_SERVO + 5.9 + 0.2, -6.2, 6.2, Z_OREJA - 1, Z_OREJA + 4))
    w = w.union(placa)
    for s in (-1, 1):
        w = w.cut(cil(0.9, Z_OREJA - 1, Z_OREJA + 4, xc + s * 13.85, 0))                       # piloto M2 de las orejas
    # paso de la fila, zocalo, ranura y hueco del cuerno
    w = w.cut(cil(D_FILA / 2, Z_BOCA0 - 1, Z_ZOCALO + 0.01, 0, 0))
    w = w.cut(cil(FILA_OD / 2, Z_ZOCALO, Z_BOCA1 + 1, 0, 0))
    w = w.cut(sector(X_SERVO, 0, 23.0, -45.0, 105.0, Z_RAN0, Z_RAN1))      # bandera cerrada en 0, abierta en +60
    w = w.cut(cil(7.0, Z_RAN0, Z_BOCA1 + 1, X_SERVO, 0))
    # tornillos M2.5 a las tapas (orejas laterales hacia abajo)
    for s in (-1, 1):
        w = w.union(caja(-6, 6, s * 9 - (3 if s > 0 else 0), s * 9 + (0 if s > 0 else 3), Z_BOCA0 - 4, Z_BOCA0))
    return w


def bandera():
    """P07_bandera (x4): lamina de 1.2 con cubo D10 que se pega bajo el cuerno del SG90 y punta en cuña.
    Marco: eje del servo en el origen, cerrada apuntando a +X."""
    w = cq.Workplane("XY").circle(5.0).extrude(1.2)
    w = w.union(cq.Workplane("XY").polyline([(0, -3.5), (17.0 + 2.0, -3.5), (17.0 + 4.0, -1.0), (17.0 + 4.0, 1.0), (17.0 + 2.0, 3.5), (0, 3.5)]).close().extrude(1.2))
    return w.cut(cq.Workplane("XY").circle(1.2).extrude(2))


def tubo_fila(n):
    """P08a/P08b_tubo_fila (x3 c/u): tubo D5 de una sola fila. a: entra a la boquilla; b: manguito + embudo de carga."""
    if n == 1:
        t = cil(FILA_OD / 2 - 0.0375, Z_ZOCALO, Z_ZOCALO + L_FILA1)
        return t.cut(cil(D_FILA / 2, Z_ZOCALO - 1, Z_ZOCALO + L_FILA1 + 1))
    z0 = Z_ZOCALO + L_FILA1
    t = cil(FILA_OD / 2 + 2, z0 - 6, z0 + 4).cut(cil(FILA_OD / 2, z0 - 7, z0))
    t = t.union(cil(FILA_OD / 2, z0, z0 + L_FILA2))
    z1 = z0 + L_FILA2
    t = t.union(cq.Workplane("XY").add(cq.Solid.makeCone(FILA_OD / 2, EMB_D / 2 + 2, EMB_H, cq.Vector(0, 0, z1), cq.Vector(0, 0, 1))))
    t = t.cut(cil(D_FILA / 2, z0 - 0.5, z1 + 0.01))
    return t.cut(cq.Workplane("XY").add(cq.Solid.makeCone(D_FILA / 2, EMB_D / 2, EMB_H + 0.01, cq.Vector(0, 0, z1), cq.Vector(0, 0, 1))))


def torre():
    """P09_torre_rodamientos (x3): dos 625ZZ (D16 x 5) a presion, pie con 2 M3."""
    w = caja(-14, 14, Y_TORRE0, Y_TORRE1, Z_PIE, 12).union(caja(-26, 26, Y_TORRE0, Y_TORRE1, Z_PIE, Z_PIE + 5))
    w = w.cut(cil_y(3.0, Y_TORRE0 - 1, Y_TORRE1 + 1))
    for (a, b) in Y_ROD:
        w = w.cut(cil_y(8.0 - 0.0375, a, b if b < Y_TORRE1 else Y_TORRE1 + 1))
    w = w.cut(cil_y(8.0 - 0.0375, Y_ROD[0][0], Y_TORRE1 + 1))
    for x in (-21, 21):
        w = w.cut(cil(1.7, Z_PIE - 1, Z_PIE + 6, x, (Y_TORRE0 + Y_TORRE1) / 2))
    return w


def soporte_motor():
    """P10_soporte_motor (x3): placa NEMA 17 (31 mm entre agujeros, centro D22.5) con pie y escuadras."""
    y0, y1 = Y_NEMA_CARA, Y_NEMA_CARA + 4             # placa delante de la cara del motor
    w = caja(-NEMA / 2, NEMA / 2, y0, y1, Z_PIE, NEMA / 2)
    w = w.union(caja(-30, 30, y0 - 30, y1, Z_PIE, Z_PIE + 5))
    for s in (-1, 1):
        w = w.union(caja(s * NEMA / 2 - (0 if s > 0 else 4), s * NEMA / 2 + (4 if s > 0 else 0), y1, y1 + 16, Z_PIE, 0))
    w = w.cut(cil_y(11.25, y0 - 1, y1 + 1))
    for sx in (-1, 1):
        for sz in (-1, 1):
            w = w.cut(cil_y(1.7, y0 - 1, y1 + 1, sx * 15.5, sz * 15.5))
    for x in (-25, 25):
        w = w.cut(cil(1.7, Z_PIE - 1, Z_PIE + 6, x, y0 - 14))
    return w


def canal(ang):
    """P11_canal (x3), en el MUNDO: tubo D9/D7 de la salida de la rueda al embudo, con brida bajo la cubierta media."""
    a = math.radians(ang)
    p0 = (R_MOD * math.cos(a), R_MOD * math.sin(a), Z_CUB - E_CUB)
    p1 = (52.0 * math.cos(a), 52.0 * math.sin(a), Z_EMB1 + 2.0)
    t = linea(p0, p1, 4.5)
    brida = cil(8.0, Z_CUB - E_CUB - 3, Z_CUB - E_CUB, p0[0], p0[1])
    w = t.union(brida).cut(linea((p0[0], p0[1], p0[2] + 1), p1, 3.5)).cut(cil(3.5, Z_CUB - E_CUB - 4, Z_CUB - E_CUB + 1, p0[0], p0[1]))
    w = w.cut(caja(-300, 300, -300, 300, Z_CUB - E_CUB, Z_CUB + 50))         # nada por encima de la cubierta
    return w


# ================================================================== PIEZAS CENTRALES (mundo)
def embudo():
    """P12_embudo: cono de 116 a 7 mm, pared 2, con 3 colgadores a la cubierta media."""
    ext = cq.Workplane("XY").add(cq.Solid.makeCone(R_EMB0 + 2, R_EMB1 + 2, Z_EMB1 - Z_EMB0, cq.Vector(0, 0, Z_EMB0), cq.Vector(0, 0, 1)))
    w = ext.cut(cq.Workplane("XY").add(cq.Solid.makeCone(R_EMB0, R_EMB1, Z_EMB1 - Z_EMB0 + 0.01, cq.Vector(0, 0, Z_EMB0), cq.Vector(0, 0, 1))))
    for th in (30, 150, 270):
        x, y = polar(R_EMB1 + 1, th)
        w = w.union(caja(-3, 3, -2, 2, Z_EMB1 - 6, Z_CUB - E_CUB).rotate((0, 0, 0), (0, 0, 1), th + 90).translate((x, y, 0)))
        xx, yy = polar(R_EMB1 + 5, th)
        w = w.union(cil(6, Z_CUB - E_CUB - 4, Z_CUB - E_CUB, xx, yy)).cut(cil(1.25, Z_CUB - E_CUB - 5, Z_CUB - E_CUB + 1, xx, yy))
    return w


def vaso():
    """P13_vaso: D64/D60 x 64, piso de 4 con agujero central D10 (cubo) y salida D7 pegada a la pared."""
    w = cil(R_VASO_E, Z_VASO0, Z_VASO1).cut(cil(R_VASO_I, Z_FONDO, Z_VASO1 + 1))
    w = w.cut(cil(5.0, Z_VASO0 - 1, Z_FONDO + 1)).cut(cil(D_SAL / 2, Z_VASO0 - 1, Z_FONDO + 1, *SAL))
    return w


def mezclador():
    """P14_mezclador: cubo D8 al eje del motor (D5.4 con planos 3.7) + 3 aspas R28.5."""
    z0 = Z_M1 + 0.5
    w = cil(4.0, z0, Z_FONDO + 18)
    for i in range(3):
        w = w.union(caja(0, R_ASPA_MEZ, -1.2, 1.2, Z_FONDO + 2, Z_FONDO + 18).rotate((0, 0, 0), (0, 0, 1), 120 * i))
    eje = cil(2.8, z0 - 1, z0 + 9.5).intersect(caja(-4, 4, -1.95, 1.95, z0 - 1, z0 + 9.5))
    return w.cut(eje.rotate((0, 0, 0), (0, 0, 1), 90))


def soporte_vaso():
    """P15_soporte_vaso: repisa bajo el piso del vaso + anillo + 3 patas a la base (0, 120, 240 grados)."""
    w = cil(36.0, Z_REPISA0, Z_REPISA1).union(cil(36.0, Z_REPISA1, Z_REPISA1 + 12).cut(cil(R_VASO_E + 0.2, Z_REPISA1, Z_REPISA1 + 13)))
    w = w.cut(cil(7.0, Z_REPISA0 - 1, Z_REPISA1 + 1)).cut(cil(D_SAL / 2 + 0.3, Z_REPISA0 - 1, Z_REPISA1 + 1, *SAL))
    for th in PATAS_VASO:
        x, y = polar(40.0, th)
        w = w.union(cil(4.5, 0, Z_REPISA1, x, y)).union(caja(30, 42, -4, 4, Z_REPISA0, Z_REPISA1).rotate((0, 0, 0), (0, 0, 1), th))
        w = w.union(cil(6.0, 0, 4, x, y)).cut(cil(1.7, -1, 5, x, y))
    for th in (60, 180, 300):
        w = w.cut(cil(1.25, Z_REPISA0 - 1, Z_REPISA1 + 1, *polar(33.0, th)))
    return w


def compuerta_vaso():
    """P16_compuerta_vaso: bloque bajo la repisa con el paso D7, ranura de la bandera del servo 4, soporte del SG90
    (derecho, orejas a z 99.4) y boquilla para la manguera D6/D8."""
    sx, sy = SERVO4
    w = caja(-10, 10, sy - 7, SAL[1] + 8, Z_BLQ0, Z_REPISA0)
    for s in (-1, 1):
        w = w.union(caja(6.5 if s > 0 else -9, 9 if s > 0 else -6.5, sy - 18, sy + 7, Z_OREJA4, Z_BLQ0))
    placa = caja(-9, 9, sy - 18, sy + 7, Z_OREJA4 - 3, Z_OREJA4).cut(caja(-6.2, 6.2, sy - 16.5 - 0.2, sy + 5.9 + 0.2, Z_OREJA4 - 4, Z_OREJA4 + 1))
    w = w.union(placa)
    yc = sy - 5.3
    for s in (-1, 1):
        w = w.cut(cil(0.9, Z_OREJA4 - 4, Z_OREJA4 + 1, 0, yc + s * 13.85))
    w = w.cut(cil(D_SAL / 2, Z_BLQ0 - 1, Z_REPISA0 + 1, *SAL))
    # ranura (bandera + cuerno) en sector alrededor del eje del servo, abre hacia +X
    w = w.cut(sector(sx, sy, 23.0, 45.0, 195.0, Z_BAND4_0 - 1.9, Z_BAND4_1 + 0.4))   # cerrada en 90 (hacia la salida), abierta en 150
    w = w.cut(cil(7.0, Z_BLQ0 - 1, Z_BAND4_1 + 0.4, sx, sy))
    # boquilla de la manguera
    w = w.union(cil(4.0, Z_BLQ0 - 10, Z_BLQ0, *SAL)).cut(cil(2.6, Z_BLQ0 - 11, Z_BLQ0 + 1, *SAL))
    for x in (-6, 6):
        w = w.cut(cil(1.25, Z_REPISA0 - 6, Z_REPISA0 + 0.1, x, SAL[1] + 3))
    return w


def cuna_motor():
    """P17_cuna_motor: cuna del motor DC sobre la base (el cuerpo va hacia +Y)."""
    w = caja(-14, 14, -M_EJE - 4, M_L - M_EJE + 4, 0, Z_M0)
    for s in (-1, 1):
        w = w.union(caja(s * (M_W / 2 + 0.3) if s > 0 else -14, 14 if s > 0 else -(M_W / 2 + 0.3), -M_EJE - 4, M_L - M_EJE + 4, Z_M0, Z_M0 + 14))
    w = w.cut(caja(-11, 11, -M_EJE - 1, M_L - M_EJE + 1, -1, Z_M0 - 3))   # hueca por dentro: paredes de 3 mm
    for y in (-M_EJE, M_L - M_EJE):
        w = w.cut(cil(1.7, -1, 5, 0, y))
    return w


def escuadra(px, py):
    """P18_escuadra (x4): apoyo de la cubierta media atornillado al perfil 2020."""
    sx, sy = (1 if px > 0 else -1), (1 if py > 0 else -1)
    x0 = px - sx * POSTE / 2
    w = caja(min(x0, x0 - sx * 25), max(x0, x0 - sx * 25), py - 10, py + 10, Z_CUB - E_CUB - 5, Z_CUB - E_CUB)
    w = w.union(caja(min(x0, x0 - sx * 4), max(x0, x0 - sx * 4), py - 10, py + 10, Z_CUB - E_CUB - 30, Z_CUB - E_CUB))
    w = w.cut(cil(1.7, Z_CUB - E_CUB - 6, Z_CUB - E_CUB + 1, x0 - sx * 15, py))
    return w.cut(cil_x(2.7, min(x0, x0 - sx * 4) - 1, max(x0, x0 - sx * 4) + 1, py, Z_CUB - E_CUB - 18))


# ================================================================== LAMINAS CORTADAS (L)
def laminas():
    base = caja(-BASE / 2, BASE / 2, -BASE / 2, BASE / 2, -9, 0)
    media = caja(-BASE / 2, BASE / 2, -BASE / 2, BASE / 2, Z_CUB - E_CUB, Z_CUB)
    sup = caja(-BASE / 2, BASE / 2, -BASE / 2, BASE / 2, Z_POSTE, Z_POSTE + 3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            esq = caja(sx * P_POSTE - 10.5, sx * P_POSTE + 10.5, sy * P_POSTE - 10.5, sy * P_POSTE + 10.5, -50, 700)
            media = media.cut(esq)
    for ang in ANG:
        x, y, _ = punto_mundo(0, 0, 0, ang)
        media = media.cut(cil(5.0, Z_CUB - E_CUB - 1, Z_CUB + 1, x, y))            # paso de las pepitas al canal
        for (lx, ly) in [(-37, -7.5), (37, -7.5), (-21, -33), (21, -33), (-25, Y_NEMA_CARA - 14), (25, Y_NEMA_CARA - 14)]:
            hx, hy, _ = punto_mundo(lx, ly, 0, ang)
            media = media.cut(cil(1.7, Z_CUB - E_CUB - 1, Z_CUB + 1, hx, hy))
        tx, ty, _ = punto_mundo(0, 0, 0, ang)
        sup = sup.cut(cil(FILA_OD / 2 + 0.6, Z_POSTE - 1, Z_POSTE + 4, tx, ty))
    return base, media, sup


# ================================================================== COMPRADAS (referencia)
def sg90(invertido=False, phi=0.0):
    """SG90 con cuerno de serie recortado (marco: eje en el origen, cara de las orejas en z = 0, cuerpo hacia -X desde el eje).
    Derecho: el eje sube a z 14.5; invertido: se espeja en Z."""
    cuerpo = caja(-16.5, 5.9, -6.0, 6.0, -16.0, 6.8)
    orejas = caja(-5.3 - 15.9, -5.3 + 15.9, -6.0, 6.0, 0.0, 2.5)
    torre_ = cil(5.9, 6.8, 10.8)
    eje = cil(2.4, 10.8, 14.5)
    cuerno = cil(3.5, 11.1, 16.0).union(caja(0, 11, -3, 3, 14.5, 16.0)).rotate((0, 0, 0), (0, 0, 1), phi)
    s = cuerpo.union(orejas).union(torre_).union(eje).union(cuerno)
    return s.mirror("XY") if invertido else s


def nema():
    c = caja(-NEMA / 2, NEMA / 2, Y_NEMA_CARA - NEMA_L, Y_NEMA_CARA, -NEMA / 2, NEMA / 2)
    return c.union(cil_y(11.0, Y_NEMA_CARA, Y_NEMA_CARA + 2)).union(cil_y(2.5, Y_NEMA_CARA, Y_NEMA_CARA + 24))


def compradas_modulo():
    eje = cil_y(D_EJE / 2 - 0.01, Y_ACOPLE1 - 12, E_W / 2 - 0.5).intersect(caja(-3, 2.0, -100, 10, -3, 3))
    rods = None
    for (a, b) in Y_ROD:
        r_ = cil_y(8.0 - 0.04, a, b).cut(cil_y(2.5, a - 1, b + 1))
        rods = r_ if rods is None else rods.union(r_)
    acople = cil_y(9.5, Y_ACOPLE0, Y_ACOPLE1).cut(cil_y(2.5, Y_ACOPLE0 - 1, Y_ACOPLE1 + 1))
    ir = cil_y(1.5, Y_TD0 - 0.5, Y_TD0 + E_TAPA + 4, *polar(R_ALV, TH_IR)).union(cil_y(1.5, -Y_TD0 - E_TAPA - 4, -Y_TD0 + 0.5, *polar(R_ALV, TH_IR)))
    servo = sg90(invertido=True).translate((X_SERVO, 0, Z_OREJA))
    return {"eje": eje, "rodamientos": rods, "acople": acople, "nema17": nema(), "sensor_IR": ir, "servo": servo}


def motor_dc():
    c = caja(-M_W / 2, M_W / 2, -M_EJE, M_L - M_EJE, Z_M0, Z_M1)
    e = cil(2.7, Z_M1, Z_M1 + 8.5).intersect(caja(-4, 4, -1.85, 1.85, Z_M1, Z_M1 + 8.5))
    return c.union(e.rotate((0, 0, 0), (0, 0, 1), 90))


def postes():
    w = None
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = caja(sx * P_POSTE - 10, sx * P_POSTE + 10, sy * P_POSTE - 10, sy * P_POSTE + 10, 0, Z_POSTE)
            w = p if w is None else w.union(p)
    return w


def frasco_y_manguera():
    fx, fy, fd, fh = FRASCO
    frasco = cil(fd / 2, 0, fh, fx, fy).cut(cil(fd / 2 - 2, 2, fh + 1, fx, fy))
    # sale de la boquilla hacia +X (lejos del servo 4), baja en espiral alrededor del centro del frasco y termina dentro
    pts = [cq.Vector(SAL[0], SAL[1], Z_BLQ0 - 7), cq.Vector(SAL[0], SAL[1], Z_BLQ0 - 10), cq.Vector(SAL[0], SAL[1], Z_BLQ0 - 13), cq.Vector(SAL[0] + 5, SAL[1] - 1, Z_BLQ0 - 18), cq.Vector(14, -29, Z_BLQ0 - 19)]
    for i in range(0, 15):
        t = i / 14.0
        a = math.radians(60 - 420 * t)
        r = 14.0 - 6.0 * t
        pts.append(cq.Vector(fx + r * math.cos(a), fy + r * math.sin(a), Z_BLQ0 - 24 - t * 18))
    pts.append(cq.Vector(fx, fy, fh - 6))
    camino = cq.Workplane("XY").spline(pts, includeCurrent=False)
    perfil = cq.Workplane(cq.Plane(origin=pts[0], xDir=(1, 0, 0), normal=(pts[1] - pts[0]).normalized()))
    mang = perfil.circle(5.0).circle(4.02).sweep(camino, isFrenet=True)      # manguera de silicona D8 x D10, calzada sobre la boquilla D8
    return frasco, mang


# ================================================================== ENSAMBLE
COLOR = "RGB"


def piezas():
    P = {}
    for i, ang in enumerate(ANG):
        n = COLOR[i]
        loc = {"P01_rueda": rueda(), "P02_carcasa_trasera": carcasa_trasera(), "P03_tapa_delantera": tapa_delantera(),
               "P04_engrane_rueda": engrane_rueda(), "P05_aspa": aspa(), "P06_boca_compuerta": boca(),
               "P07_bandera": bandera().translate((X_SERVO, 0, Z_BAND0)),
               "P08a_tubo_fila": tubo_fila(1), "P08b_tubo_fila": tubo_fila(2), "P09_torre": torre(), "P10_soporte_motor": soporte_motor()}
        loc.update({"C_" + k: v for k, v in compradas_modulo().items()})
        for k, v in loc.items():
            P["%s_%s" % (k, n)] = a_mundo(v, ang)
        P["P11_canal_" + n] = canal(ang)
    P["P12_embudo"] = embudo()
    P["P13_vaso"] = vaso()
    P["P14_mezclador"] = mezclador()
    P["P15_soporte_vaso"] = soporte_vaso()
    P["P16_compuerta_vaso"] = compuerta_vaso()
    P["P07_bandera_4"] = bandera().rotate((0, 0, 0), (0, 0, 1), 90).translate((SERVO4[0], SERVO4[1], Z_BAND4_0))
    P["P17_cuna_motor"] = cuna_motor()
    for k, (sx, sy) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)]):
        P["P18_escuadra_%d" % (k + 1)] = escuadra(sx * P_POSTE, sy * P_POSTE)
    base, media, sup = laminas()
    P["L1_base"], P["L2_cubierta_media"], P["L3_placa_superior"] = base, media, sup
    P["C_servo_4"] = sg90(invertido=False, phi=0).rotate((0, 0, 0), (0, 0, 1), 90).translate((SERVO4[0], SERVO4[1], Z_OREJA4))
    P["C_motor_dc"] = motor_dc()
    P["C_perfiles_2020"] = postes()
    fr, mg = frasco_y_manguera()
    P["C_frasco"], P["C_manguera"] = fr, mg
    return P


def inter(a, b):
    try:
        return a.val().intersect(b.val()).Volume()
    except Exception:
        return -1.0


if __name__ == "__main__":
    import sys
    P = piezas()
    zmin, zmax = 1e9, -1e9
    for n, s in P.items():
        bb = s.val().BoundingBox()
        zmin, zmax = min(zmin, bb.zmin), max(zmax, bb.zmax)
        print("%-26s vol %10.1f | x %7.1f %7.1f | y %7.1f %7.1f | z %6.1f %6.1f | solidos %d" % (n, s.val().Volume(), bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, len(s.solids().vals())))
    print("ALTO desde la base: %.1f" % zmax)


# ================================================================== EXPORTACION
def _a_cama(w, giro_x=0.0):
    """Orienta para imprimir (giro alrededor de X) y apoya la pieza en z = 0, centrada en x, y."""
    if giro_x:
        w = w.rotate((0, 0, 0), (1, 0, 0), giro_x)
    bb = w.val().BoundingBox()
    return w.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


def impresas():
    """Piezas impresas una por tipo, en orientacion de impresion. (nombre, pieza, cantidad, como imprimir)"""
    P = piezas()
    return [
        ("P01_rueda", _a_cama(rueda(), -90), 3, "cara de la rueda en la cama, cubo arriba"),
        ("P02_carcasa_trasera", _a_cama(carcasa_trasera()), 3, "pie en la cama; soporte dentro del aro"),
        ("P03_tapa_delantera", _a_cama(tapa_delantera(), 90), 3, "plana"),
        ("P04_engrane_rueda", _a_cama(engrane_rueda(), 90), 3, "plano"),
        ("P05_aspa", _a_cama(aspa(), 90), 3, "pinon en la cama, punta arriba"),
        ("P06_boca_compuerta", _a_cama(boca()), 3, "base en la cama; puentes en la ranura"),
        ("P07_bandera", _a_cama(bandera()), 4, "plana"),
        ("P08a_tubo_fila", _a_cama(tubo_fila(1)), 3, "vertical"),
        ("P08b_tubo_fila", _a_cama(tubo_fila(2)), 3, "vertical, embudo arriba"),
        ("P09_torre", _a_cama(torre()), 3, "pie en la cama; soporte en los alojamientos"),
        ("P10_soporte_motor", _a_cama(soporte_motor()), 3, "pie en la cama"),
        ("P11_canal", _a_cama(P["P11_canal_R"]), 3, "con soporte"),
        ("P12_embudo", _a_cama(embudo()), 1, "pico abajo, con soporte de arbol"),
        ("P13_vaso", _a_cama(vaso()), 1, "fondo en la cama"),
        ("P14_mezclador", _a_cama(mezclador()), 1, "cubo en la cama"),
        ("P15_soporte_vaso", _a_cama(soporte_vaso()), 1, "patas en la cama"),
        ("P16_compuerta_vaso", _a_cama(compuerta_vaso(), 180), 1, "repisa en la cama, boquilla arriba"),
        ("P17_cuna_motor", _a_cama(cuna_motor()), 1, "en la cama"),
        ("P18_escuadra", _a_cama(escuadra(P_POSTE, P_POSTE)), 4, "en la cama"),
    ]


COLORES = {"P01": (0.93, 0.55, 0.15), "P02": (0.62, 0.70, 0.78), "P03": (0.78, 0.88, 0.95), "P04": (0.71, 0.51, 0.23), "P05": (0.93, 0.55, 0.15),
           "P06": (0.35, 0.39, 0.45), "P07": (0.85, 0.85, 0.85), "P08": (0.80, 0.90, 0.97), "P09": (0.35, 0.39, 0.45), "P10": (0.35, 0.39, 0.45),
           "P11": (0.80, 0.90, 0.97), "P12": (0.80, 0.90, 0.97), "P13": (0.85, 0.93, 0.97), "P14": (0.93, 0.55, 0.15), "P15": (0.35, 0.39, 0.45),
           "P16": (0.35, 0.39, 0.45), "P17": (0.35, 0.39, 0.45), "P18": (0.35, 0.39, 0.45), "L1": (0.55, 0.43, 0.30), "L2": (0.80, 0.88, 0.92),
           "L3": (0.80, 0.88, 0.92), "C_servo": (0.18, 0.37, 0.82), "C_nema": (0.17, 0.18, 0.21), "C_motor": (0.95, 0.76, 0.19),
           "C_perfiles": (0.72, 0.75, 0.78), "C_frasco": (0.90, 0.95, 0.97), "C_manguera": (0.88, 0.94, 1.0), "C_": (0.80, 0.82, 0.85)}


def exportar(salida="out_v4"):
    os.makedirs(os.path.join(salida, "impresion_3d"), exist_ok=True)
    os.makedirs(os.path.join(salida, "laminas_corte"), exist_ok=True)
    lista = []
    for nombre, w, n, como in impresas():
        cq.exporters.export(w, os.path.join(salida, "impresion_3d", "%s_x%d.stl" % (nombre, n)), tolerance=0.01, angularTolerance=0.1)
        bb = w.val().BoundingBox()
        lista.append("%-22s x%d  %6.1f x %6.1f x %6.1f mm  %7.1f cm3  %s" % (nombre, n, bb.xlen, bb.ylen, bb.zlen, w.val().Volume() / 1000, como))
    base, media, sup = laminas()
    for nombre, w, esp in (("L1_base_MDF_9mm", base, 9.0), ("L2_cubierta_media_6mm", media, 6.0), ("L3_placa_superior_acrilico_3mm", sup, 3.0)):
        bb = w.val().BoundingBox()
        plano = w.translate((0, 0, -(bb.zmin + bb.zmax) / 2)).section()
        cq.exporters.export(plano, os.path.join(salida, "laminas_corte", nombre + ".dxf"), exportType="DXF")
        cq.exporters.export(w, os.path.join(salida, "laminas_corte", nombre + ".step"))
    open(os.path.join(salida, "lista_de_piezas_impresas.txt"), "w", encoding="utf-8").write(
        "Piezas impresas (PLA 0.2 mm, 4 perimetros, 30 % relleno). Los STL ya vienen orientados.\n\n" + "\n".join(lista) + "\n")
    # STEP para Fusion: Fusion trabaja con Y hacia arriba, asi que la maquina se exporta ya girada (Z del modelo -> Y)
    # y el script de importacion no tiene que mover nada.
    ens = cq.Assembly(name="maquina_v4")
    for n, s in piezas().items():
        clave = next((k for k in sorted(COLORES, key=len, reverse=True) if n.startswith(k)), "C_")
        ens.add(s.rotate((0, 0, 0), (1, 0, 0), -90), name=n, color=cq.Color(*COLORES[clave]))
    ens.save(os.path.join(salida, "maquina_v4.step"))
    print("exportado en", salida)


if os.environ.get("EXPORTAR"):
    exportar()
