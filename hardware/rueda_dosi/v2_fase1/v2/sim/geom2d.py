# -*- coding: utf-8 -*-
"""
Geometria 2D del dosificador (plano de la rueda). La pepita se trata como un DISCO de radio r en este plano (es redonda); el espesor
axial se comprueba aparte (el alveolo mide mas que el diametro de la pepita en el eje).

Marco: origen en el eje de la rueda, +Y arriba (la gravedad va hacia -Y). Tolva y ventana de carga arriba; ventana de descarga y
conducto abajo. La rueda gira con angulo positivo (antihorario): una pepita cargada arriba viaja por la izquierda hasta abajo.

Metodo de la prueba de paso: espacio libre F = (cavidad de la carcasa - rueda maciza) U alveolos U ventanas U tolva U conducto.
Una pepita de radio r puede estar donde la distancia al borde de F es >= r. Dos puntos estan 'conectados' si caen en la misma
componente conexa del espacio erosionado. Se usa r+res/2 para afirmar que algo PASA y r-res/2 para afirmar que algo NO PASA, de modo
que el error de rejilla siempre juega en contra de lo que se quiere demostrar.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage


class Cfg:
    def __init__(self, R_C=38.8, w=4.9, D=4.25, N=40, E_pocket_margin=0.45, gap=0.25, pared_aro=4.0,
                 W_carga=None, W_descarga=None, tubo_half=3.0, hopper_h=28.0, hopper_half=12.0, chute_h=25.0, R_W_fix=None):
        self.R_C, self.w, self.D, self.N = R_C, w, D, N
        self.pitch = 360.0 / N
        # profundidad del alveolo: la pepita (D) mas un margen bajo el canto
        self.depth = D + E_pocket_margin
        self.R_W = R_C - w / 2.0 + self.depth           # radio del canto de la rueda
        if R_W_fix is not None:                         # cupon: el canto de la carcasa es fijo y el alveolo se adapta
            self.R_W = R_W_fix
            self.depth = self.R_W - (R_C - w / 2.0)
        self.gap = gap                                  # holgura radial rueda-carcasa
        self.R_I = self.R_W + gap
        self.R_O = self.R_I + pared_aro
        self.W_carga = W_carga if W_carga is not None else w + 1.2        # ancho de la ventana de carga (cuerda)
        self.W_descarga = W_descarga if W_descarga is not None else w + 1.6
        self.tubo_half = tubo_half
        self.hopper_h, self.hopper_half, self.chute_h = hopper_h, hopper_half, chute_h

    def seat_radius(self, r):
        """Distancia del eje al centro de una pepita de radio r apoyada en el fondo redondo del alveolo."""
        return self.R_C - self.w / 2.0 + r


def _poly_pocket(cfg, ang_deg):
    """Alveolo: semicirculo de fondo en R_C + canal de ancho w hasta R_I (borde de la cavidad)."""
    a = cfg.w / 2.0
    th = math.radians(ang_deg)
    ur = np.array([math.cos(th), math.sin(th)])
    un = np.array([-math.sin(th), math.cos(th)])
    pts = []
    c = ur * cfg.R_C
    for t in np.linspace(-math.pi / 2, math.pi / 2, 25):          # semicirculo de fondo (desde -un hasta +un pasando por -ur)
        # mitad inferior del estadio: puntos a angulo t medido desde -ur
        v = -ur * math.cos(t) + un * math.sin(t)
        pts.append(c + a * v)
    pts.append(ur * (cfg.R_I + 0.2) + un * a)
    pts.append(ur * (cfg.R_I + 0.2) - un * a)
    return pts


class Mundo:
    def __init__(self, cfg, res=0.1, margen=40.0):
        self.cfg = cfg
        self.res = res
        self.half = cfg.R_O + max(cfg.hopper_h, cfg.chute_h) + 8.0
        self.n = int(2 * self.half / res)
        self.o = -self.half

    def px(self, x, y):
        return ((x - self.o) / self.res, (self.half - (y)) / self.res)

    def draw_poly(self, d, pts, val):
        d.polygon([self.px(x, y) for x, y in pts], fill=val)

    def libre(self, theta_w):
        c = self.cfg
        im = Image.new("L", (self.n, self.n), 0)
        d = ImageDraw.Draw(im)
        # cavidad de la carcasa
        self.draw_poly(d, [(c.R_I * math.cos(t), c.R_I * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 720)], 1)
        # rueda maciza
        self.draw_poly(d, [(c.R_W * math.cos(t), c.R_W * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 720)], 0)
        # alveolos (libres)
        for k in range(c.N):
            self.draw_poly(d, _poly_pocket(c, 90.0 + theta_w + k * c.pitch), 1)
        # ventana de carga + tolva (arriba)
        a = c.W_carga / 2.0
        self.draw_poly(d, [(-a, c.R_I - 0.5), (a, c.R_I - 0.5), (a, c.R_O + 0.5), (-a, c.R_O + 0.5)], 1)
        self.draw_poly(d, [(-a, c.R_O), (a, c.R_O), (c.hopper_half, c.R_O + c.hopper_h), (-c.hopper_half, c.R_O + c.hopper_h)], 1)
        # ventana de descarga + conducto (abajo)
        b = c.W_descarga / 2.0
        self.draw_poly(d, [(-b, -c.R_I + 0.5), (b, -c.R_I + 0.5), (b, -c.R_O - 0.5), (-b, -c.R_O - 0.5)], 1)
        t = max(b, c.tubo_half)
        self.draw_poly(d, [(-b, -c.R_O), (b, -c.R_O), (t, -c.R_O - c.chute_h), (-t, -c.R_O - c.chute_h)], 1)
        return np.array(im, dtype=bool)

    def componentes(self, theta_w, r):
        """Devuelve (etiquetas, dist) para dos radios: r+res/2 (afirmar paso) y r-res/2 (afirmar bloqueo)."""
        F = self.libre(theta_w)
        dist = ndimage.distance_transform_edt(F, sampling=self.res)
        out = {}
        for nom, rr in (("pasa", r + self.res / 2.0), ("bloq", r - self.res / 2.0)):
            lab, _ = ndimage.label(dist >= rr)
            out[nom] = lab
        return out

    def idx(self, x, y):
        i = int(round((self.half - y) / self.res))
        j = int(round((x - self.o) / self.res))
        return i, j

    def etiqueta(self, lab, x, y):
        i, j = self.idx(x, y)
        return int(lab[i, j])


def barrido(cfg, r, res=0.1, paso_deg=0.25):
    """
    Barre la rotacion de la rueda en un periodo (pitch). Para cada pepita (alveolo k) y cada angulo devuelve si esta conectada a la
    tolva (H) o al conducto (C), con el criterio 'pasa' (afirmar conexion) y 'bloq' (afirmar aislamiento).
    Devuelve dict con arrays indexados por el angulo absoluto phi del alveolo (grados, 0..360, 0 = +X).
    """
    m = Mundo(cfg, res)
    H0 = (0.0, cfg.R_O + cfg.hopper_h * 0.6)
    C0 = (0.0, -(cfg.R_O + cfg.chute_h * 0.6))
    pasos = int(round(cfg.pitch / paso_deg))
    phis, cH_pasa, cC_pasa, cH_bloq, cC_bloq, asiento_ok = [], [], [], [], [], []
    global_HC_bloq = []     # H y C en la misma componente (criterio 'bloq': el mas permisivo) en algun angulo?
    for s in range(pasos):
        th = s * paso_deg
        comp = m.componentes(th, r)
        lp, lb = comp["pasa"], comp["bloq"]
        hp, cp = m.etiqueta(lp, *H0), m.etiqueta(lp, *C0)
        hb, cb = m.etiqueta(lb, *H0), m.etiqueta(lb, *C0)
        global_HC_bloq.append((hb != 0 and hb == cb))
        for k in range(cfg.N):
            phi = (90.0 + th + k * cfg.pitch) % 360.0
            ca, sa = math.cos(math.radians(phi)), math.sin(math.radians(phi))
            # criterio 'pasa': la pepita esta dentro del alveolo, en el centro del fondo redondo (R_C): admite el margen de rejilla
            lab_p = m.etiqueta(lp, cfg.R_C * ca, cfg.R_C * sa)
            # criterio 'bloq': la pepita apoyada en el fondo (posicion real de reposo), lo mas permisivo para escapar
            R = cfg.seat_radius(r)
            lab_b = m.etiqueta(lb, R * ca, R * sa)
            phis.append(phi)
            asiento_ok.append(lab_p != 0)
            cH_pasa.append(lab_p != 0 and hp != 0 and lab_p == hp)
            cC_pasa.append(lab_p != 0 and cp != 0 and lab_p == cp)
            cH_bloq.append(lab_b != 0 and hb != 0 and lab_b == hb)
            cC_bloq.append(lab_b != 0 and cb != 0 and lab_b == cb)
    order = np.argsort(phis)
    A = lambda v: np.array(v)[order]
    return dict(phi=A(phis), H_pasa=A(cH_pasa), C_pasa=A(cC_pasa), H_bloq=A(cH_bloq), C_bloq=A(cC_bloq), asiento_ok=A(asiento_ok),
                HC_bloq_alguna=any(global_HC_bloq), paso_deg=paso_deg)


def intervalos(phi, mask, centro, ancho=60.0):
    """Intervalos de phi (grados) donde mask es True, dentro de centro +- ancho; devuelve lista de (inicio, fin) relativos al centro."""
    rel = ((phi - centro + 180.0) % 360.0) - 180.0
    sel = np.abs(rel) <= ancho
    r, mk = rel[sel], mask[sel]
    o = np.argsort(r)
    r, mk = r[o], mk[o]
    res = []
    ini = None
    for v, f in zip(r, mk):
        if f and ini is None:
            ini = v
        if not f and ini is not None:
            res.append((ini, prev))
            ini = None
        prev = v
    if ini is not None:
        res.append((ini, r[-1]))
    return res


if __name__ == "__main__":
    import sys
    cfg = Cfg()
    print("R_W %.2f R_I %.2f R_O %.2f seat(r=2.125) %.2f" % (cfg.R_W, cfg.R_I, cfg.R_O, cfg.seat_radius(2.125)))
    b = barrido(cfg, 2.125, res=0.1, paso_deg=0.5)
    print("asiento ok en todos:", b["asiento_ok"].all())
    print("carga (pasa):", intervalos(b["phi"], b["H_pasa"], 90.0))
    print("descarga (pasa):", intervalos(b["phi"], b["C_pasa"], 270.0))
    print("fuga H-C (bloq) en algun angulo:", b["HC_bloq_alguna"])
    print("alveolos fuera de ventanas conectados (bloq):", int(np.sum(b["H_bloq"] & ~((np.abs(((b["phi"]-90+180)%360)-180)) < 60))), int(np.sum(b["C_bloq"] & ~((np.abs(((b["phi"]-270+180)%360)-180)) < 60))))
