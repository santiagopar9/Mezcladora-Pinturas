# -*- coding: utf-8 -*-
# generadores_mecanicos.py - Geometria 2D de elementos mecanicos comunes en Python PURO (sin Fusion), en mm.
# Sirve para calcular, verificar fuera de Fusion y luego dibujar el contorno con poligono_agujeros / poligono_y.
# Todo devuelve listas de puntos (x, y) en sentido antihorario. Verificado en el proyecto del carro (engrane Z14, cremallera,
# eje en D, Ackermann); el resto (poleas, levas) NO esta incluido: añadirlo con el mismo patron y verificarlo igual.
import math


def area_shoelace(pts):
    """Area de un poligono por la formula de Gauss. Sirve como volumen esperado = area x espesor."""
    s = 0.0
    for k in range(len(pts)):
        x0, y0 = pts[k]
        x1, y1 = pts[(k + 1) % len(pts)]
        s += x0 * y1 - x1 * y0
    return abs(s) / 2.0


def inv(a):
    """Funcion involuta: inv(a) = tan(a) - a."""
    return math.tan(a) - a


def perfil_engrane(modulo, n_dientes, ang_pres_deg=20.0, holgura_diente=0.1, fase_deg=90.0,
                   pasos_flanco=8, pasos_base=2, cx=0.0, cy=0.0):
    """Contorno de un engrane recto de evolvente. holgura_diente = lo que se adelgaza cada diente en la primitiva (mm,
    holgura de engrane para FDM). fase_deg = direccion del centro de un diente. Devuelve la lista de puntos."""
    r_p = modulo * n_dientes / 2.0
    r_b = r_p * math.cos(math.radians(ang_pres_deg))
    r_a = r_p + modulo
    r_r = r_p - 1.25 * modulo
    med = ((math.pi * modulo / 2.0) - holgura_diente) / (2.0 * r_p)
    th_b = med + inv(math.radians(ang_pres_deg))

    def theta(r):
        if r <= r_b:
            return th_b
        return med + inv(math.radians(ang_pres_deg)) - inv(math.acos(r_b / r))

    paso_ang = 2.0 * math.pi / n_dientes
    fase = math.radians(fase_deg)
    pts = []

    def polar(r, ang):
        return (cx + r * math.cos(ang), cy + r * math.sin(ang))

    for i in range(n_dientes):
        phi = fase + i * paso_ang
        radios = [r_b + (r_a - r_b) * k / pasos_flanco for k in range(pasos_flanco + 1)]
        pts.append(polar(r_r, phi - th_b))
        for r in radios:
            pts.append(polar(r, phi - theta(r)))
        pts.append(polar(r_a, phi))
        for r in reversed(radios):
            pts.append(polar(r, phi + theta(r)))
        pts.append(polar(r_r, phi + th_b))
        a0, a1 = phi + th_b, phi + paso_ang - th_b
        for k in range(1, pasos_base + 1):
            pts.append(polar(r_r, a0 + (a1 - a0) * k / (pasos_base + 1)))
    return pts


def perfil_cremallera(modulo, n_dientes, largo, z_primitiva, cuerpo_bajo, ang_pres_deg=20.0, x_ext=None):
    """Seccion (x, z) de una cremallera con dientes hacia +z, centrada en x = 0. x_ext = inicio de los extremos macizos
    (si es None, los dientes ocupan toda la longitud). Devuelve (puntos, z_punta, z_raiz, z_fondo)."""
    paso = math.pi * modulo
    tan = math.tan(math.radians(ang_pres_deg))
    add, ded = modulo, 1.25 * modulo
    z_punta, z_raiz = z_primitiva + add, z_primitiva - ded
    z_fondo = z_raiz - cuerpo_bajo
    t_prim = paso / 2.0
    t_punta = t_prim - 2 * add * tan
    t_raiz = t_prim + 2 * ded * tan
    if x_ext is None:
        x_ext = n_dientes * paso / 2.0
    pts = [(-largo / 2, z_fondo), (-largo / 2, z_punta), (-x_ext, z_punta), (-x_ext, z_raiz)]
    for i in range(n_dientes):
        xc = (i - (n_dientes - 1) / 2.0) * paso
        pts += [(xc - t_raiz / 2, z_raiz), (xc - t_punta / 2, z_punta), (xc + t_punta / 2, z_punta), (xc + t_raiz / 2, z_raiz)]
    pts += [(x_ext, z_raiz), (x_ext, z_punta), (largo / 2, z_punta), (largo / 2, z_fondo)]
    return pts, z_punta, z_raiz, z_fondo


def hueco_en_d(d_eje, lado_a_lado, holgura, n=60, plano_en_mas_x=True, cx=0.0, cy=0.0):
    """Agujero para un eje en D: circulo de (d_eje + holgura) con un plano. lado_a_lado = distancia de la parte redonda
    al plano (p. ej. 3.5 para un eje de 4). Devuelve los puntos del contorno."""
    r = (d_eje + holgura) / 2.0
    x_plano = (lado_a_lado - d_eje / 2.0) + holgura / 2.0
    a0 = math.acos(x_plano / r)
    pts = []
    for k in range(n + 1):
        a = a0 + (2 * math.pi - 2 * a0) * k / n
        x = r * math.cos(a)
        pts.append((cx + (x if plano_en_mas_x else -x), cy + r * math.sin(a)))
    return pts


def hexagono(af, cx=0.0, cy=0.0):
    """Hexagono regular de 'af' mm entre caras (bolsillo de tuerca, separador hexagonal)."""
    r = af / math.sqrt(3.0)
    return [(cx + r * math.cos(math.radians(60 * k)), cy + r * math.sin(math.radians(60 * k))) for k in range(6)]


def distancia_centros(modulo, z1, z2):
    """Distancia entre centros de dos engranes rectos del mismo modulo (sin holgura extra)."""
    return modulo * (z1 + z2) / 2.0


def ackermann(wheelbase, via, delta_interior_deg):
    """Angulo de la rueda exterior (grados) para un giro dado de la rueda interior, geometria Ackermann ideal.
    via = distancia entre los pivotes de las ruedas directrices."""
    d = math.radians(delta_interior_deg)
    cot_ext = 1.0 / math.tan(d) + via / wheelbase
    return math.degrees(math.atan(1.0 / cot_ext))


def barrido_rueda(radio, ancho, x_cara_interior, pivote_x, pivote_y, giro_max_deg, margen=3.0, z_placa=4.0, z_eje=27.0):
    """Region (xmin, ymin, ymax) que barre el pie de una rueda directriz al plano superior de una placa de chasis, con
    margen. Sirve para dimensionar el recorte del chasis. Aproximacion: rectangulo del acorde a la altura de la placa."""
    semi = math.sqrt(max(radio ** 2 - (z_eje - z_placa) ** 2, 0.0))
    xs, ys = [], []
    n = int(giro_max_deg * 2) + 1
    for k in range(n + 1):
        ang = math.radians(-giro_max_deg + 2.0 * giro_max_deg * k / n)
        c, s = math.cos(ang), math.sin(ang)
        for xr in (x_cara_interior - pivote_x - margen, x_cara_interior - pivote_x + ancho + margen):
            for yr in (-(semi + margen), semi + margen):
                xs.append(pivote_x + xr * c - yr * s)
                ys.append(pivote_y + xr * s + yr * c)
    return min(xs), min(ys), max(ys)


if __name__ == "__main__":
    # autoprueba: engrane Z14 m1.5 -> radio de raiz 8.625, de punta 12; area entre ambos circulos
    g = perfil_engrane(1.5, 14)
    a = area_shoelace(g)
    assert math.pi * 8.625 ** 2 < a < math.pi * 12.0 ** 2, a
    assert abs(distancia_centros(1.5, 16, 16) - 24.0) < 1e-9
    assert abs(ackermann(190.0, 160.0, 19.9) - 15.5) < 0.2
    print("ok: area engrane %.1f mm2" % a)
