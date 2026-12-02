# -*- coding: utf-8 -*-
"""
pieza_r_02_carcasa.py  -  Carcasa del modulo: placa del NEMA, aro, lobulo del pinon, ventana de llenado, salida y pie.

PIEZA : R-02 carcasa   (impresa)
ORIGEN Y ORIENTACION (para el ensamble): Origen = centro de la rueda (mismo del modulo). Placa en y -16..-12, tapa se atornilla en y 3.5. Pie hacia abajo en x 28..44.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: Imprimir con la placa trasera sobre la cama; el pie queda en voladizo corto (apoyos solo bajo la boquilla y el lobulo).
VOLUMEN ESPERADO: 50262.1 mm3 por CadQuery (B-rep) y 50247.7 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-44.25, 44.25] y[-16.00, 3.50] z[-58.25, 53.42]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_r_02_carcasa.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "R-02_carcasa"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': -16.0, 'a1': -12.0, 'ax': 'y', 'k': 'e', 'm': 'add', 'r': [[('c', 0, 0, 44.25)]]},
 {'a0': -16.0, 'a1': -12.0, 'ax': 'y', 'k': 'e', 'm': 'add', 'r': [[('c', 14.638462134338628, 40.21884416963688, 13.200000000000001)]]},
 {'a0': -12.0, 'a1': 3.5, 'ax': 'y', 'k': 'e', 'm': 'add', 'r': [[('c', 0, 0, 42.75)]]},
 {'a0': -12.0, 'a1': 3.5, 'ax': 'y', 'k': 'e', 'm': 'add', 'r': [[('c', 14.638462134338628, 40.21884416963688, 13.200000000000001)]]},
 {'a0': 24.0, 'a1': 44.0, 'ax': 'x', 'k': 'e', 'm': 'add', 'r': [[('r', -16.0, 3.5, -58.25, -30.75)]]},
 {'a0': -12.0, 'a1': 4.5, 'ax': 'y', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 38.75)]]},
 {'a0': -12.0, 'a1': -2.7, 'ax': 'y', 'k': 'e', 'm': 'cut', 'r': [[('c', 14.638462134338628, 40.21884416963688, 12.200000000000001)]]},
 {'a0': -3.5, 'a1': 4.5, 'ax': 'y', 'k': 'e', 'm': 'cut', 'r': [[('c', 14.638462134338628, 40.21884416963688, 4.850000000000004)]]},
 {'a0': -17.0, 'a1': -11.0, 'ax': 'y', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 11.25)]]},
 {'a0': -17.0,
  'a1': -11.0,
  'ax': 'y',
  'k': 'e',
  'm': 'cut',
  'r': [[('c', -15.5, -15.5, 1.6)], [('c', -15.5, 15.5, 1.6)], [('c', 15.5, -15.5, 1.6)], [('c', 15.5, 15.5, 1.6)],
        [('c', 14.638462134338628, 40.21884416963688, 1.6)]]},
 {'a0': -46.25, 'a1': -41.75, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', -5.5, 5.5, -9.0, 3.5)]]},
 {'a0': -4.5, 'a1': 4.5, 'ax': 'x', 'k': 'e', 'm': 'cut', 'r': [[('r', -3.5, 3.5, 32.25, 52.25)]]},
 {'a0': -47.25, 'a1': -32.25, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 3.4)]]},
 {'a0': -7.3, 'a1': 5.1, 'ax': 'x', 'k': 'e', 'm': 'cut', 'r': [[('r', -3.5999999999999996, 4.5, 38.85, 40.65)]]},
 {'a0': -4.5,
  'a1': 4.5,
  'ax': 'y',
  'k': 'e',
  'm': 'cut',
  'r': [[('c', 28.814601333351813, 28.81460133335181, 1.25)], [('c', -28.81460133335181, 28.814601333351813, 1.25)],
        [('c', -28.814601333351817, -28.81460133335181, 1.25)], [('c', 28.814601333351806, -28.814601333351817, 1.25)],
        [('c', 40.75, 0.0, 1.25)], [('c', -40.75, 4.990435706525464e-15, 1.25)]]},
 {'a0': 32.25, 'a1': 46.25, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', -11.5, -9.0, 1.25)], [('c', -11.5, 0.0, 1.25)]]},
 {'a0': -59.25, 'a1': -34.75, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 29.0, -6.0, 1.6)], [('c', 39.0, -6.0, 1.6)]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-44.25, -16.0, -44.25, 44.25, -12.0, 44.25), 'primera': True, 'vol': 24605.739061078653, 'vol_prev': 0.0},
 {'bbox': (-44.25000000000001, -16.0, -44.25000000000001, 44.25, -12.0, 53.418844169636884),
  'primera': False,
  'vol': 25617.641271480235,
  'vol_prev': 24605.739061078653},
 {'bbox': (-44.25000000000001, -16.0, -44.25000000000001, 44.25, 3.5, 53.418844169636884),
  'primera': False,
  'vol': 114610.2235931113,
  'vol_prev': 25617.641271480235},
 {'bbox': (-44.25000000000001, -16.0, -44.25000000000001, 44.25, 3.5, 53.418844169636884),
  'primera': False,
  'vol': 119151.35004993538,
  'vol_prev': 114610.2235931113},
 {'bbox': (-44.25, -16.0, -58.25, 44.25, 3.5, 53.418844169636884),
  'primera': False,
  'vol': 129551.66616861772,
  'vol_prev': 119151.35004993538},
 {'bbox': (-44.25, -16.0, -58.25, 44.25, 3.5, 53.418844169636884),
  'primera': False,
  'vol': 56433.55152557588,
  'vol_prev': 129551.66616861772},
 {'bbox': (-44.25, -16.0, -58.25, 44.25, 3.5, 53.418844169636884),
  'primera': False,
  'vol': 53244.022366583435,
  'vol_prev': 56433.55152557588},
 {'bbox': (-44.25, -16.0, -58.25, 44.25, 3.5, 53.418844169636884),
  'primera': False,
  'vol': 52802.8736565861,
  'vol_prev': 53244.022366583435},
 {'bbox': (-44.25, -16.0, -58.25, 44.25, 3.5, 53.418844169636884),
  'primera': False,
  'vol': 51212.442375706254,
  'vol_prev': 52802.8736565861},
 {'bbox': (-44.25, -16.0, -58.25, 44.25, 3.5, 53.418844169636884),
  'primera': False,
  'vol': 51051.59283184243,
  'vol_prev': 51212.442375706254},
 {'bbox': (-44.25, -16.0, -58.25, 44.25, 3.5, 53.418844169636884),
  'primera': False,
  'vol': 51549.099219768184,
  'vol_prev': 51051.59283184243},
 {'bbox': (-44.25, -16.0, -58.25, 44.25, 3.5, 53.418844169636884),
  'primera': False,
  'vol': 51233.38832340041,
  'vol_prev': 51549.099219768184},
 {'bbox': (-44.25, -16.0, -58.25, 44.25, 3.5000001, 53.418844169636884),
  'primera': False,
  'vol': 50960.432656757745,
  'vol_prev': 51233.38832340041},
 {'bbox': (-44.25, -16.0, -58.25, 44.25, 3.5000001, 53.418844169636884),
  'primera': False,
  'vol': 50916.66689360822,
  'vol_prev': 50960.432656757745},
 {'bbox': (-44.25, -16.0, -58.25, 44.25, 3.5000001, 53.418844169636884),
  'primera': False,
  'vol': 50681.037413247985,
  'vol_prev': 50916.66689360822},
 {'bbox': (-44.25, -16.0, -58.25, 44.25, 3.5000001, 53.418844169636884),
  'primera': False,
  'vol': 50640.077634949695,
  'vol_prev': 50681.037413247985},
 {'bbox': (-44.25, -16.0, -58.25, 44.25, 3.5000001, 53.418844169636884),
  'primera': False,
  'vol': 50262.09342708982,
  'vol_prev': 50640.077634949695}]

# Ejes de referencia (nombre, definicion) que usa el ensamble para las uniones concentricas.
EJES = [('EJE', 'y'), ('EJE_ASPA', ('cil', (16.29725982946812, 0.5, 44.77635338044853)))]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 50262.09342708982, 50247.728751813775, EJES)
