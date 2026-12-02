"""
Cambio de vestimenta para personajes de Pixel Agents (hoja 112 x 96 px).

Idea: no se dibuja nada nuevo. Se cambia el MATIZ (hue) de los píxeles de
una familia de color (por ejemplo, naranja -> oliva) y se conservan la
saturación y el brillo originales. Así las sombras y los pliegues se
mantienen y la prenda se ve con volumen.

Uso (desde la carpeta vestir/):
    python recolor_personaje.py char_2.png char_6.png betty

Requisitos: Pillow (pip install pillow).
"""

import colorsys
import sys

from PIL import Image

# Formato verificado en el código de Pixel Agents (pngDecoder.ts):
# 3 filas (abajo, arriba, derecha) x 7 frames de 16 x 32 px.
ANCHO_ESPERADO = 112
ALTO_ESPERADO = 96

# Reglas de recoloreado por rol.
# Cada regla: rango de matiz de origen (en grados), matiz destino (grados),
# y un umbral mínimo de saturación para no tocar grises ni la piel.
# Matiz: 0 rojo, 30 naranja, 50 amarillo, 120 verde, 220 azul, 300 magenta, 345 vino.
#
# Campos de cada regla:
#   origen:    (matiz_min, matiz_max) en grados que se van a cambiar.
#   destino:   matiz nuevo en grados.
#   sat_min:   saturación mínima. Sirve para no tocar grises.
#   val_min:   brillo mínimo. Sirve para NO tocar la piel oscura (que tiene
#              matiz naranja pero poco brillo).
#   v_escala:  multiplicador del brillo. 1.0 = igual; 0.7 = más oscuro.
ROLES = {
    "betty": [
        # Camisa naranja brillante -> oliva oscuro (camisa de Betty en las referencias)
        {"origen": (10, 45), "destino": 55, "sat_min": 0.55, "val_min": 0.55, "v_escala": 0.62},
        # Pantalón azul marino -> vino (falda vino de las referencias)
        {"origen": (200, 275), "destino": 345, "sat_min": 0.15, "val_min": 0.0, "v_escala": 1.0},
    ],
    # Armando: saco gris claro (camisa naranja -> gris claro, sin matiz)
    "armando": [
        {"origen": (10, 45), "destino": 0, "sat_min": 0.55, "val_min": 0.55, "v_escala": 0.85, "sat_destino": 0.06},
        {"origen": (200, 275), "destino": 0, "sat_min": 0.15, "val_min": 0.0, "v_escala": 0.9, "sat_destino": 0.04},
    ],
    # Hugo: saco oscuro (pantalón azul -> casi negro) y camisa gris medio
    "hugo": [
        {"origen": (10, 45), "destino": 0, "sat_min": 0.55, "val_min": 0.55, "v_escala": 0.6, "sat_destino": 0.05},
        {"origen": (200, 275), "destino": 0, "sat_min": 0.15, "val_min": 0.0, "v_escala": 0.45, "sat_destino": 0.05},
    ],
    # Freddy: saco azul marino (la corbata roja se pinta a mano después; el script no la crea)
    "freddy": [
        {"origen": (10, 45), "destino": 225, "sat_min": 0.55, "val_min": 0.55, "v_escala": 0.5, "sat_destino": 0.5},
        {"origen": (200, 275), "destino": 225, "sat_min": 0.15, "val_min": 0.0, "v_escala": 0.4, "sat_destino": 0.5},
    ],
    # Nicolás: saco café apagado (look de "medio viejo": menos saturación y brillo)
    "nicolas": [
        {"origen": (10, 45), "destino": 25, "sat_min": 0.55, "val_min": 0.55, "v_escala": 0.55, "sat_destino": 0.35},
        {"origen": (200, 275), "destino": 25, "sat_min": 0.15, "val_min": 0.0, "v_escala": 0.6, "sat_destino": 0.3},
    ],
    # Mario (borrador): traje azul noche, más oscuro que Freddy (pendiente de confirmar)
    "mario": [
        {"origen": (10, 45), "destino": 222, "sat_min": 0.55, "val_min": 0.55, "v_escala": 0.36, "sat_destino": 0.62},
        {"origen": (200, 275), "destino": 222, "sat_min": 0.15, "val_min": 0.0, "v_escala": 0.32, "sat_destino": 0.62},
    ],
    # Marcela: azul violáceo (mezcla de azul y morado), no morado puro
    "marcela": [
        {"origen": (10, 45), "destino": 245, "sat_min": 0.55, "val_min": 0.55, "v_escala": 0.8, "sat_destino": 0.4},
        {"origen": (200, 275), "destino": 245, "sat_min": 0.15, "val_min": 0.0, "v_escala": 0.8, "sat_destino": 0.4},
    ],
    # Plantilla para otros roles: cambia los valores y agrega reglas.
    # "pruebas": [{"origen": (10, 45), "destino": 0, "sat_min": 0.0}],  # bata blanca
}


def agregar_acento_rojo(reglas):
    """Devuelve las reglas con una regla extra que apaga los acentos rojos de la base.

    La hoja base trae franjas y puños rojos. Se llevan al mismo color de la prenda
    principal del rol (la primera regla), para que el traje se vea de un solo tono.
    El rojo tiene matiz cerca de 0 y cerca de 360, por eso hay dos rangos.
    """
    principal = reglas[0]
    extra = []
    for rango in ((0, 14), (340, 360)):
        extra.append({
            "origen": rango,
            "destino": principal["destino"],
            "sat_min": 0.5,
            "val_min": 0.2,
            # El rojo de la base es más oscuro que el naranja: se aclara un poco para igualar.
            "v_escala": principal["v_escala"] * 1.15,
            "sat_destino": principal.get("sat_destino", 0.6),
        })
    return reglas + extra


def recolorear_pixel(rgba, reglas):
    """Devuelve el píxel con el matiz cambiado según las reglas.

    rgba: tupla (R, G, B, A) con valores 0-255.
    reglas: lista de reglas de ROLES.
    """
    r, g, b, a = rgba
    if a == 0:
        # Píxel transparente: no se toca.
        return rgba

    # Convertir a HSV con valores 0-1 para trabajar con matiz y saturación.
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    matiz_grados = h * 360

    for regla in reglas:
        inicio, fin = regla["origen"]
        # Solo se tocan píxeles dentro del rango de matiz, con saturación y brillo suficientes.
        dentro_de_matiz = inicio <= matiz_grados <= fin
        if dentro_de_matiz and s >= regla["sat_min"] and v >= regla["val_min"]:
            # Se cambia el matiz. El brillo se escala para oscurecer si hace falta.
            nuevo_h = regla["destino"] / 360
            nuevo_v = min(1.0, v * regla["v_escala"])
            # sat_destino (opcional) fija una saturación nueva: 0 = gris, bajo = apagado.
            nueva_s = regla.get("sat_destino", s)
            nr, ng, nb = colorsys.hsv_to_rgb(nuevo_h, nueva_s, nuevo_v)
            return (round(nr * 255), round(ng * 255), round(nb * 255), a)

    return rgba


def recolorear_hoja(ruta_entrada, ruta_salida, rol):
    """Lee la hoja, aplica las reglas del rol y guarda el resultado."""
    if rol not in ROLES:
        raise ValueError(f"Rol '{rol}' no existe. Opciones: {list(ROLES)}")

    imagen = Image.open(ruta_entrada).convert("RGBA")

    # Validación de formato antes de tocar nada.
    if imagen.size != (ANCHO_ESPERADO, ALTO_ESPERADO):
        raise ValueError(
            f"La hoja mide {imagen.size}, debe ser {ANCHO_ESPERADO}x{ALTO_ESPERADO}."
        )

    # Betty conserva los acentos rojos (lentes y detalles); los demás roles los unifican.
    reglas = ROLES[rol] if rol == "betty" else agregar_acento_rojo(ROLES[rol])
    pixeles = imagen.load()
    ancho, alto = imagen.size

    # Recorrer píxel por píxel y reemplazar los que correspondan.
    for y in range(alto):
        for x in range(ancho):
            pixeles[x, y] = recolorear_pixel(pixeles[x, y], reglas)

    imagen.save(ruta_salida)
    print(f"Listo: {ruta_salida} (rol: {rol})")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Uso: python recolor_personaje.py entrada.png salida.png rol")
        sys.exit(1)
    recolorear_hoja(sys.argv[1], sys.argv[2], sys.argv[3])
