"""Un producto físico por marca de demostración, para las fotos, el video 360° y el GLB. Python puro: lo usan
etiquetas.py (Playwright) y blender/productos_blender.py (dentro de Blender). Medidas en metros.
La etiqueta es una banda alrededor del cilindro o la cara frontal de la caja; su proporción sale de las medidas."""
import math

PRODUCTOS = {
    "grano-alto": {"forma": "bolsa", "nombre": "Espresso Volcán", "detalle": "Café de altura, grano entero, 340 g", "w": 0.16, "h": 0.24, "d": 0.07},
    "marea": {"forma": "botella", "nombre": "Mojo de ajo", "detalle": "Receta de la casa, 250 ml", "r": 0.034, "h": 0.2, "banda": 0.085},
    "dental-brisa": {"forma": "caja", "nombre": "Pasta dental menta", "detalle": "Con flúor, 100 ml", "w": 0.2, "h": 0.048, "d": 0.042},
    "el-tornillo": {"forma": "lata", "nombre": "Pintura acrílica", "detalle": "Interior y exterior, 1 galón", "r": 0.084, "h": 0.19, "banda": 0.15},
    "cacao-samana": {"forma": "barra", "nombre": "Barra 70 % cacao", "detalle": "Cacao de Samaná, 80 g", "w": 0.085, "h": 0.165, "d": 0.014},
    "larimar-azul": {"forma": "estuche", "nombre": "Aretes gota", "detalle": "Larimar natural y plata 925", "w": 0.1, "h": 0.045, "d": 0.1},
    "ritmo-gym": {"forma": "botella", "nombre": "Botella de entreno", "detalle": "750 ml, sin BPA", "r": 0.038, "h": 0.25, "banda": 0.13},
    "bloque-uno": {"forma": "maqueta", "nombre": "Villa de 2 niveles", "detalle": "Maqueta a escala 1:100", "w": 0.26, "h": 0.03, "d": 0.2},
    "flor-de-bayahibe": {"forma": "frasco", "nombre": "Crema de manos", "detalle": "Manteca de cacao, 120 g", "r": 0.046, "h": 0.065, "banda": 0.045},
    "saona-tours": {"forma": "termo", "nombre": "Termo Saona", "detalle": "Acero, frío 24 horas, 600 ml", "r": 0.037, "h": 0.26, "banda": 0.15},
}


def proporcion(p: dict) -> float:
    """Ancho / alto de la imagen de la etiqueta."""
    if p["forma"] in ("botella", "lata", "frasco", "termo"):
        return 2 * math.pi * p["r"] / p["banda"]
    if p["forma"] == "estuche":
        return p["w"] / p["d"]  # la etiqueta va en la tapa
    if p["forma"] == "maqueta":
        return p["w"] / p["h"]  # placa en el frente de la base
    return p["w"] / p["h"]
