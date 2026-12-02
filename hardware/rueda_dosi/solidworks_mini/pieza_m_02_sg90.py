# -*- coding: utf-8 -*-
"""
pieza_m_02_sg90.py  -  Servo SG90 (envolvente) colgado.

PIEZA : M-02 sg90   (comprada (envolvente))
ORIGEN Y ORIENTACION (para el ensamble): Origen = eje de salida; cara de las orejas en z=0; el cuerpo sube a +Z.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: No se imprime (pieza comprada, solo envolvente para el ensamble).
VOLUMEN ESPERADO: 6915.0 mm3 por CadQuery (B-rep) y 6914.9 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-6.00, 6.00] y[-10.60, 21.20] z[-14.50, 16.00]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_m_02_sg90.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "M-02_sg90"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': -6.8, 'a1': 16.0, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', -6.0, 6.0, -5.9, 16.5)]]},
 {'a0': -2.5, 'a1': 0.0, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', -6.0, 6.0, -10.6, 21.2)]]},
 {'a0': -10.8, 'a1': -6.8, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('c', 0, 0, 5.9)]]},
 {'a0': -14.5, 'a1': -10.8, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('c', 0, 0, 2.4)]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-6.0, -5.8999999999999995, -6.8, 6.0, 16.5, 16.0), 'primera': True, 'vol': 6128.639999999999, 'vol_prev': 0.0},
 {'bbox': (-6.0, -10.599999999999998, -6.8, 6.0, 21.2, 16.0), 'primera': False, 'vol': 6410.64, 'vol_prev': 6128.639999999999},
 {'bbox': (-6.0, -10.599999999999998, -10.8, 6.0, 21.2, 16.0), 'primera': False, 'vol': 6848.075361085843, 'vol_prev': 6410.64},
 {'bbox': (-6.0, -10.599999999999998, -14.5, 6.0, 21.2, 16.0), 'primera': False, 'vol': 6915.028983719148, 'vol_prev': 6848.075361085843}]

# Ejes de referencia (nombre, definicion) que usa el ensamble para las uniones concentricas.
EJES = [('EJE', 'z')]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 6915.028983719148, 6914.851359778245, EJES)
