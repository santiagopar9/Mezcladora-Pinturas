# -*- coding: utf-8 -*-
# Maquina completa v1: mezcladora de pepitas con 3 dosificadores de corredera (1 servo SG90 por color),
# vaso central, mezclador de motor DC desde abajo y bandeja para la ESP32 (Heltec WiFi LoRa 32).
# Unidades mm. z = 0 es la cara superior de la cubierta. La holgura se suma al DIAMETRO.
# Marco de cada modulo (local): +X radial hacia afuera, +Y tangencial, el modulo se rota 120 grados.
import math, os
import cadquery as cq

# ------------------------------------------------------------------ parametros
D_PEP = 4.5
D_BOLSILLO = 4.7            # celda de la corredera (pedido del usuario)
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
ANG_COL = [30.0, 150.0, 270.0]
# ESP32 (Heltec WiFi LoRa 32): 50.2 x 25.5, alto total 9.74 con pines (plano del usuario)
ESP_L, ESP_W, ESP_H = 50.2, 25.5, 9.74
ESP_C = (-42.0, -45.0)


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
    return ext.cut(cil(V_ID / 2, Z_VASO_BOT + V_FONDO, Z_VASO_TOP + 1)).cut(cil(D_HUECO_FONDO / 2, Z_VASO_BOT - 1, Z_VASO_BOT + V_FONDO + 1))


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
    for a in (30.0, 150.0, 270.0):  # apoyos del vaso
        x, y = 23.5 * math.cos(math.radians(a)), 23.5 * math.sin(math.radians(a))
        placa = placa.union(cil(3.0, Z_BASE_TOP, Z_VASO_BOT, x, y))
    # soportes laterales del motor (dos tacos de 3 mm bajo el cuerpo + dos topes)
    for s in (-1, 1):
        placa = placa.union(caja(-M_W / 2 - 2.0 if s < 0 else M_W / 2, -M_W / 2 if s < 0 else M_W / 2 + 2.0, -M_EJE_X, M_L - M_EJE_X, Z_BASE_TOP, Z_MOTOR_TOP - 5.0))
    # bandeja de la ESP32: 4 paredes con holgura 0.3 por lado
    bx0, bx1 = ESP_C[0] - ESP_L / 2 - 0.3, ESP_C[0] + ESP_L / 2 + 0.3
    by0, by1 = ESP_C[1] - ESP_W / 2 - 0.3, ESP_C[1] + ESP_W / 2 + 0.3
    marco = caja(bx0 - 2, bx1 + 2, by0 - 2, by1 + 2, Z_BASE_TOP, Z_BASE_TOP + 6.0).cut(caja(bx0, bx1, by0, by1, Z_BASE_TOP - 1, Z_BASE_TOP + 7.0))
    return placa.union(marco)


# ------------------------------------------------------------------ ensamble
def piezas():
    p = {"A_cubierta": cubierta(), "B_base_columnas": base(), "C_vaso": vaso(), "D_mezclador": mezclador(),
         "motor_DC": motor_dc(), "ESP32": esp32()}
    for i, a in enumerate(ANG):
        n = "RGB"[i]
        p["E_tolva_" + n] = rot_z(tolva_local(), a)
        p["F_corredera_" + n] = rot_z(corredera_local(-CARRERA / 2), a)   # posicion media de la carrera (servo en 90 grados)
        p["servo_SG90_" + n] = rot_z(servo_local(), a)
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
                   "E_tolva_x3": tolva_local(), "F_corredera_x3": corredera_local(0.0)}
    for n, s in imprimibles.items():
        cq.exporters.export(s, os.path.join(salida, n + ".stl"), tolerance=0.01, angularTolerance=0.1)
    ens = cq.Assembly(name="maquina_v1")
    col = {"A": (0.75, 0.78, 0.82), "B": (0.6, 0.63, 0.68), "C": (0.7, 0.85, 0.95), "D": (0.93, 0.55, 0.15), "E": (0.65, 0.82, 0.95),
           "F": (0.93, 0.55, 0.15), "m": (0.25, 0.25, 0.28), "E_": (0.1, 0.5, 0.3), "s": (0.1, 0.2, 0.8)}
    for n, s in P.items():
        k = n[0] if n[0] in "ABCDEF" else ("s" if n.startswith("servo") else ("E_" if n == "ESP32" else "m"))
        ens.add(s, name=n, color=cq.Color(*col[k]))
    ens.save(os.path.join(salida, "maquina_v1.step"))
    print("exportado en", salida)


if os.environ.get("EXPORTAR"):
    exportar()
