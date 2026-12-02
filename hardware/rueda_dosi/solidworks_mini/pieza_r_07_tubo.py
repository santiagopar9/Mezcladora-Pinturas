# -*- coding: utf-8 -*-
"""
pieza_r_07_tubo.py  -  Tubo cargador D16/D12 x largo; cabe el lote de 5 g (50 pepitas). Alternativa: tubo comercial.

PIEZA : R-07 tubo   (impresa)
ORIGEN Y ORIENTACION (para el ensamble): Origen = boca de abajo, eje Z; entra 8 mm en la tolva.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: Pared de 2 mm; imprimir vertical.
VOLUMEN ESPERADO: 2111.2 mm3 por CadQuery (B-rep) y 2110.3 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-8.00, 8.00] y[-8.00, 8.00] z[0.00, 24.00]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_r_07_tubo.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "R-07_tubo"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': 0.0, 'a1': 24.0, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('c', 0, 0, 8.0)]]},
 {'a0': 0.0, 'a1': 24.0, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 6.0)]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-8.0, -8.0, 0.0, 8.0, 8.0, 24.0), 'primera': True, 'vol': 4825.486315913921, 'vol_prev': 0.0},
 {'bbox': (-8.0, -8.0, 0.0, 8.0, 8.0, 24.0), 'primera': False, 'vol': 2111.150263212341, 'vol_prev': 4825.486315913921}]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 2111.150263212341, 2110.275415331277)
