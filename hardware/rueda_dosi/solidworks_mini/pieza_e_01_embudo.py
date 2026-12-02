# -*- coding: utf-8 -*-
"""
pieza_e_01_embudo.py  -  Embudo (cono de 22 grados) que junta las tres salidas y entra al vaso.

PIEZA : E-01 embudo   (impresa)
ORIGEN Y ORIENTACION (para el ensamble): Origen = eje, z=0 en el borde de arriba del pico.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: Imprimir con la brida en la cama; pared de 2 mm.
VOLUMEN ESPERADO: 45085.8 mm3 por CadQuery (B-rep) y 45076.9 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-84.86, 84.86] y[-84.86, 84.86] z[-5.00, 30.65]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_e_01_embudo.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "E-01_embudo"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'k': 'rev',
  'm': 'add',
  'pts': [(6.0, -5.0), (8.0, -5.0), (8.0, -1.19195), (80.3555, 28.04157), (80.3555, 28.64761), (84.8555, 28.64761), (84.8555, 30.64761),
          (81.8555, 30.64761), (6.0, 0.0)]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-84.8555, -84.8555, -5.0, 84.8555, 84.8555, 30.64761), 'primera': True, 'vol': 45085.84186693915, 'vol_prev': 0.0}]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 45085.84186693915, 45076.857179362334)
