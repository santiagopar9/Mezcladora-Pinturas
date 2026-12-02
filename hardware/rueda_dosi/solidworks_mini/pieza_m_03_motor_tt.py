# -*- coding: utf-8 -*-
"""
pieza_m_03_motor_tt.py  -  Motor TT amarillo (envolvente) acostado, eje hacia arriba.

PIEZA : M-03 motor_tt   (comprada (envolvente))
ORIGEN Y ORIENTACION (para el ensamble): Origen = eje del motor; z=0 en la cara de abajo del motor.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: No se imprime (pieza comprada, solo envolvente para el ensamble).
VOLUMEN ESPERADO: 27230.2 mm3 por CadQuery (B-rep) y 27230.2 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-11.00, 54.00] y[-9.25, 9.25] z[0.00, 31.00]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_m_03_motor_tt.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "M-03_motor_tt"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': 0.0, 'a1': 22.5, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', -11.0, 54.0, -9.25, 9.25)]]},
 {'a0': 22.5,
  'a1': 31.0,
  'ax': 'z',
  'k': 'e',
  'm': 'add',
  'r': [[('p',
          [(1.85, 0.0), (1.85, 0.52674), (1.85, 1.03325), (1.85, 1.50004), (1.85, 1.90919), (1.50004, 2.24497), (1.03325, 2.49447),
           (0.52674, 2.64812), (0.0, 2.7), (-0.52674, 2.64812), (-1.03325, 2.49447), (-1.50004, 2.24497), (-1.90919, 1.90919),
           (-2.24497, 1.50004), (-2.49447, 1.03325), (-2.64812, 0.52674), (-2.7, 0.0), (-2.64812, -0.52674), (-2.49447, -1.03325),
           (-2.24497, -1.50004), (-1.90919, -1.90919), (-1.50004, -2.24497), (-1.03325, -2.49447), (-0.52674, -2.64812), (-0.0, -2.7),
           (0.52674, -2.64812), (1.03325, -2.49447), (1.50004, -2.24497), (1.85, -1.90919), (1.85, -1.50004), (1.85, -1.03325),
           (1.85, -0.52674)])]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-11.0, -9.25, 0.0, 54.0, 9.25, 22.5), 'primera': True, 'vol': 27056.25, 'vol_prev': 0.0},
 {'bbox': (-11.0, -9.25, 0.0, 54.0, 9.25, 31.0), 'primera': False, 'vol': 27230.20778369604, 'vol_prev': 27056.25}]

# Ejes de referencia (nombre, definicion) que usa el ensamble para las uniones concentricas.
EJES = [('EJE', 'z')]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 27230.20778369604, 27230.20778369609, EJES)
