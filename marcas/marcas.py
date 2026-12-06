"""Las 10 marcas de demostración (todas inventadas) con su logo en SVG, paleta, tipografías y textos.
Todo lo demás (tableros, posts, tarjetas, anuncios, menús, webs) sale de aquí."""

MARCAS = [
    {
        "id": "grano-alto", "nombre": "Grano Alto", "rubro": "Café de altura", "lugar": "Jarabacoa",
        "lema": "Del monte a tu taza, recién tostado",
        "colores": [("Espresso", "#1A100C"), ("Crema", "#F3E9DC"), ("Caramelo", "#C8843F"), ("Tostado", "#6B3F22"), ("Hoja", "#5E7A4A")],
        "titulo": "Playfair Display", "titulo_peso": 700, "texto": "Archivo",
        "mayus": False,
        "icono": """<circle cx="60" cy="60" r="56" fill="{c0}"/><circle cx="60" cy="60" r="50" fill="none" stroke="{c2}" stroke-width="2.5"/>
<path d="M18 86 L48 44 L64 66 L74 54 L102 86 Z" fill="{c1}"/><path d="M48 44 L56 55 L48 60 L40 55 Z" fill="{c2}" opacity=".9"/>
<ellipse cx="78" cy="34" rx="9" ry="13" transform="rotate(30 78 34)" fill="{c2}"/><path d="M73 25 C80 31 76 37 83 43" stroke="{c0}" stroke-width="2.2" fill="none"/>""",
        "servicios": ["Espresso Volcán", "Capuchino Nube", "Cold Brew Cumbre", "Bolsa 340 g"],
        "descrip": ['Doble carga, cuerpo intenso y final a cacao.', 'Leche texturizada y canela de la casa.', '18 horas en frío, servido con hielo.', 'Grano entero o molido, tueste medio.'],
        "precios": ["RD$150", "RD$190", "RD$220", "RD$750"],
        "oferta": "2x1 en cold brew los jueves",
    },
    {
        "id": "marea", "nombre": "Marea", "rubro": "Mariscos frente al mar", "lugar": "Boca Chica",
        "lema": "Lo que sale hoy del mar, en tu mesa hoy",
        "colores": [("Abismo", "#0B2545"), ("Coral", "#FF6B4A"), ("Espuma", "#F4F1EA"), ("Laguna", "#1D7A8C"), ("Arena", "#E8D5B5")],
        "titulo": "Unbounded", "titulo_peso": 800, "texto": "Outfit", "mayus": True,
        "icono": """<rect width="120" height="120" rx="28" fill="{c0}"/><circle cx="60" cy="40" r="17" fill="{c1}"/>
<path d="M14 66 q11.5 -12 23 0 t23 0 t23 0 t23 0" stroke="{c2}" stroke-width="8" fill="none" stroke-linecap="round"/>
<path d="M14 84 q11.5 -12 23 0 t23 0 t23 0 t23 0" stroke="{c3}" stroke-width="8" fill="none" stroke-linecap="round"/>
<path d="M14 102 q11.5 -12 23 0 t23 0 t23 0 t23 0" stroke="{c2}" stroke-width="8" fill="none" stroke-linecap="round" opacity=".55"/>""",
        "servicios": ["Pescado frito con tostones", "Langosta a la plancha", "Ceviche de chillo", "Arroz con mariscos"],
        "descrip": ['Chillo entero con tostones y ensalada.', 'Langosta del día con mantequilla de ajo.', 'Limón, cebolla roja y cilantro.', 'Para compartir entre dos.'],
        "precios": ["RD$650", "RD$1,450", "RD$480", "RD$720"],
        "oferta": "Pesca del día con bebida incluida",
    },
    {
        "id": "dental-brisa", "nombre": "Dental Brisa", "rubro": "Clínica dental", "lugar": "Santiago",
        "lema": "Sonreír sin miedo, desde la primera cita",
        "colores": [("Menta", "#3CC7A6"), ("Marino", "#0E2A47"), ("Nube", "#F5FBFA"), ("Cielo", "#9ED8F0"), ("Coral suave", "#FF8C7A")],
        "titulo": "Outfit", "titulo_peso": 800, "texto": "Outfit", "mayus": False,
        "icono": """<circle cx="60" cy="60" r="56" fill="{c0}"/>
<path d="M34 34 C34 24 47 21 60 28 C73 21 86 24 86 34 C88 52 80 64 77 82 C75 96 67 99 64 88 L60 72 L56 88 C53 99 45 96 43 82 C40 64 32 52 34 34Z" fill="{c2}"/>
<path d="M24 60 C44 46 70 74 98 52" stroke="{c0}" stroke-width="6" fill="none" stroke-linecap="round"/>
<path d="M30 74 C48 64 66 82 90 68" stroke="{c3}" stroke-width="4" fill="none" stroke-linecap="round"/>""",
        "servicios": ["Limpieza y revisión", "Blanqueamiento", "Ortodoncia invisible", "Implantes"],
        "descrip": ['Limpieza, revisión y radiografía.', 'Una sesión en consultorio.', 'Alineadores con plan de citas.', 'Evaluación y plan por pieza.'],
        "precios": ["RD$1,800", "RD$6,500", "desde RD$45,000", "desde RD$38,000"],
        "oferta": "Primera revisión con radiografía incluida",
    },
    {
        "id": "el-tornillo", "nombre": "El Tornillo", "rubro": "Ferretería", "lugar": "Santo Domingo Este",
        "lema": "Si se arregla, aquí está la pieza",
        "colores": [("Amarillo obra", "#FFC20E"), ("Carbón", "#141414"), ("Acero", "#9AA3AD"), ("Blanco", "#FAFAF7"), ("Rojo alerta", "#E63A2E")],
        "titulo": "Bebas Neue", "titulo_peso": 400, "texto": "Archivo", "mayus": True,
        "icono": """<polygon points="60,4 108.5,32 108.5,88 60,116 11.5,88 11.5,32" fill="{c1}"/>
<polygon points="60,16 98,38 98,82 60,104 22,82 22,38" fill="none" stroke="{c0}" stroke-width="3"/>
<circle cx="60" cy="60" r="27" fill="{c0}"/><path d="M45 47 H75 V56 H65 V78 H55 V56 H45 Z" fill="{c1}"/>""",
        "servicios": ["Cemento gris 42.5 kg", "Taladro percutor 650 W", "Pintura acrílica galón", "Tubería PVC 1/2\""],
        "descrip": ['Saco de 42.5 kg, tipo Portland.', 'Con maletín y 5 brocas.', 'Interior y exterior, 30 colores.', 'Tramo de 6 m, presión media.'],
        "precios": ["RD$610", "RD$3,950", "RD$1,290", "RD$145"],
        "oferta": "Entrega gratis en compras de RD$5,000",
    },
    {
        "id": "cacao-samana", "nombre": "Cacao Samaná", "rubro": "Chocolate artesanal", "lugar": "Samaná",
        "lema": "Del árbol a la barra, sin atajos",
        "colores": [("Cacao", "#3B1F14"), ("Oro", "#D4A24C"), ("Hoja", "#2F5D3A"), ("Pulpa", "#F6EBDD"), ("Mazorca", "#B5542D")],
        "titulo": "Cormorant Garamond", "titulo_peso": 600, "texto": "Outfit", "mayus": False,
        "icono": """<circle cx="60" cy="60" r="56" fill="{c3}"/>
<path d="M88 22 C104 40 92 64 70 66 C74 48 78 34 88 22Z" fill="{c2}"/><path d="M88 22 C82 38 76 50 70 66" stroke="{c3}" stroke-width="1.5" fill="none"/>
<path d="M56 18 C80 34 80 86 56 106 C32 86 32 34 56 18Z" fill="{c4}"/>
<path d="M56 18 C66 40 66 84 56 106 M56 18 C46 40 46 84 56 106" stroke="{c0}" stroke-width="2.4" fill="none"/>
<path d="M56 18 C74 38 74 84 56 106 M56 18 C38 38 38 84 56 106" stroke="{c1}" stroke-width="1.5" fill="none" opacity=".8"/>""",
        "servicios": ["Barra 70 % cacao", "Barra con coco", "Nibs tostados", "Caja regalo de 6"],
        "descrip": ['Cacao de Samaná, poca azúcar.', 'Con coco tostado de la costa.', 'Para yogur, batidos y repostería.', 'Seis barras surtidas en caja.'],
        "precios": ["RD$350", "RD$390", "RD$280", "RD$1,950"],
        "oferta": "Visita la finca y haz tu propia barra",
    },
    {
        "id": "larimar-azul", "nombre": "Larimar Azul", "rubro": "Joyería de larimar", "lugar": "Barahona",
        "lema": "La piedra del Caribe, hecha joya",
        "colores": [("Larimar", "#7EC8E3"), ("Profundo", "#123C69"), ("Plata", "#D9DEE3"), ("Perla", "#FBFAF7"), ("Turquesa", "#2BB3C0")],
        "titulo": "DM Serif Display", "titulo_peso": 400, "texto": "Outfit", "mayus": False,
        "icono": """<circle cx="60" cy="60" r="56" fill="{c1}"/>
<polygon points="60,18 92,44 60,104 28,44" fill="{c0}"/><polygon points="60,18 92,44 60,52 28,44" fill="{c3}" opacity=".55"/>
<polygon points="60,52 92,44 60,104" fill="{c4}" opacity=".55"/>
<path d="M36 64 q6 -5 12 0 t12 0 t12 0 t12 0" stroke="{c3}" stroke-width="2" fill="none" opacity=".9"/>
<path d="M42 76 q6 -5 12 0 t12 0 t12 0" stroke="{c3}" stroke-width="2" fill="none" opacity=".7"/>""",
        "servicios": ["Aretes gota", "Collar ola", "Anillo marea", "Pulsera de plata"],
        "descrip": ['Larimar natural y plata 925.', 'Cadena de 45 cm con dije ola.', 'Hecho a medida en el taller.', 'Eslabones de plata con larimar.'],
        "precios": ["US$85", "US$140", "US$120", "US$95"],
        "oferta": "Grabado gratis en todas las piezas",
    },
    {
        "id": "ritmo-gym", "nombre": "Ritmo Gym", "rubro": "Gimnasio", "lugar": "Piantini",
        "lema": "Entrena con el ritmo de la ciudad",
        "colores": [("Negro", "#0D0D0D"), ("Lima", "#C6F432"), ("Gris", "#2A2A2A"), ("Blanco", "#F7F7F2"), ("Magenta", "#FF3D7F")],
        "titulo": "Syne", "titulo_peso": 800, "texto": "Space Grotesk", "mayus": True,
        "icono": """<rect width="120" height="120" rx="20" fill="{c0}"/>
<path d="M10 62 H34 L44 34 L56 90 L68 24 L78 62 H110" stroke="{c1}" stroke-width="9" fill="none" stroke-linejoin="round" stroke-linecap="round"/>""",
        "servicios": ["Plan mensual", "Clases de spinning", "Entrenador personal", "Pase de día"],
        "descrip": ['Acceso libre de lunes a domingo.', 'Seis horarios al día.', 'Plan a tu medida, por sesión.', 'Entra hoy sin compromiso.'],
        "precios": ["RD$2,900", "incluido", "RD$1,200 / sesión", "RD$450"],
        "oferta": "Primera semana gratis",
    },
    {
        "id": "bloque-uno", "nombre": "Bloque Uno", "rubro": "Constructora", "lugar": "Punta Cana",
        "lema": "Casas que se ven antes de construirlas",
        "colores": [("Terracota", "#C4552D"), ("Arena", "#EBDCC3"), ("Verde palma", "#2E5E4E"), ("Hormigón", "#3A3A38"), ("Cal", "#FAF7F1")],
        "titulo": "Space Grotesk", "titulo_peso": 700, "texto": "Archivo", "mayus": False,
        "icono": """<rect width="120" height="120" rx="6" fill="{c4}"/>
<rect x="46" y="76" width="40" height="30" fill="{c3}"/><rect x="46" y="44" width="40" height="30" fill="{c0}"/>
<rect x="46" y="12" width="40" height="30" fill="{c2}"/><rect x="18" y="12" width="26" height="30" fill="{c1}"/>""",
        "servicios": ["Villa de 2 niveles", "Casa de 3 habitaciones", "Apartamento tipo", "Remodelación"],
        "descrip": ['Con terraza y piscina, 240 m².', 'Patio trasero y marquesina doble.', 'Dos habitaciones, entrega llave en mano.', 'Cocinas, baños y ampliaciones.'],
        "precios": ["desde US$185,000", "desde US$120,000", "desde US$89,000", "a cotizar"],
        "oferta": "Recorrido 3D de tu casa antes de firmar",
    },
    {
        "id": "flor-de-bayahibe", "nombre": "Flor de Bayahíbe", "rubro": "Cosmética natural", "lugar": "La Romana",
        "lema": "Cuidado natural con flores del Caribe",
        "colores": [("Flor", "#E85D8C"), ("Tallo", "#3E6B48"), ("Crema", "#FBF3EC"), ("Pétalo", "#F7B9CC"), ("Ciruela", "#5A2340")],
        "titulo": "Instrument Serif", "titulo_peso": 400, "texto": "Outfit", "mayus": False,
        "icono": """<circle cx="60" cy="60" r="56" fill="{c2}"/>
<g transform="translate(60 60)">
<ellipse rx="13" ry="30" cy="-24" fill="{c0}"/><ellipse rx="13" ry="30" cy="-24" fill="{c3}" transform="rotate(60)"/>
<ellipse rx="13" ry="30" cy="-24" fill="{c0}" transform="rotate(120)"/><ellipse rx="13" ry="30" cy="-24" fill="{c3}" transform="rotate(180)"/>
<ellipse rx="13" ry="30" cy="-24" fill="{c0}" transform="rotate(240)"/><ellipse rx="13" ry="30" cy="-24" fill="{c3}" transform="rotate(300)"/>
<circle r="11" fill="{c1}"/><circle r="5" fill="{c2}"/></g>""",
        "servicios": ["Jabón de flor", "Aceite corporal", "Crema de manos", "Kit de regalo"],
        "descrip": ['Con flores de Bayahíbe y aceite de coco.', 'Piel suave sin sensación grasa.', 'Manteca de cacao y vitamina E.', 'Jabón, aceite y crema en caja.'],
        "precios": ["RD$290", "RD$650", "RD$420", "RD$1,600"],
        "oferta": "Kit de regalo con envío gratis",
    },
    {
        "id": "saona-tours", "nombre": "Saona Tours", "rubro": "Excursiones", "lugar": "Bayahíbe",
        "lema": "Un día de catamarán, arena y agua clara",
        "colores": [("Turquesa", "#13B5B1"), ("Sol", "#FFB627"), ("Arena", "#F7EBD3"), ("Profundo", "#0A3D4C"), ("Palma", "#2D7A3E")],
        "titulo": "Bricolage Grotesque", "titulo_peso": 800, "texto": "Outfit", "mayus": False,
        "icono": """<circle cx="60" cy="60" r="56" fill="{c2}"/><clipPath id="sc"><circle cx="60" cy="60" r="56"/></clipPath>
<g clip-path="url(#sc)"><circle cx="60" cy="66" r="26" fill="{c1}"/><rect x="0" y="66" width="120" height="60" fill="{c0}"/>
<path d="M4 80 q8 -6 16 0 t16 0 t16 0 t16 0 t16 0 t16 0 t16 0" stroke="{c2}" stroke-width="3" fill="none"/>
<path d="M4 94 q8 -6 16 0 t16 0 t16 0 t16 0 t16 0 t16 0 t16 0" stroke="{c3}" stroke-width="3" fill="none" opacity=".5"/>
<path d="M30 66 C32 50 36 38 44 26" stroke="{c3}" stroke-width="4" fill="none" stroke-linecap="round"/>
<path d="M44 26 C34 20 24 22 18 30 C28 26 36 27 44 26Z M44 26 C46 16 56 12 64 16 C54 18 48 21 44 26Z M44 26 C54 24 62 30 64 38 C56 32 50 29 44 26Z M44 26 C38 30 34 38 34 46 C38 38 41 31 44 26Z" fill="{c4}"/></g>""",
        "servicios": ["Isla Saona en catamarán", "Snorkel en arrecife", "Piscina natural", "Tour privado"],
        "descrip": ['Día completo con almuerzo y bebidas.', 'Equipo incluido, guía en el agua.', 'Estrellas de mar en agua clara.', 'Tu grupo, tu horario.'],
        "precios": ["US$89", "US$55", "incluido", "desde US$450"],
        "oferta": "Niños menores de 5 años gratis",
    },
]


def icono(m: dict, tam: int = 120) -> str:
    c = {f"c{i}": v for i, (_, v) in enumerate(m["colores"])}
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="{tam}" height="{tam}">{m["icono"].format(**c)}</svg>'
