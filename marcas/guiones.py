"""Guiones de voz de las 10 marcas de demostración (todas inventadas):
  CUNAS  -> anuncio de audio de unos 20 s, una voz (serie «audio»)
  CLIPS  -> momento de un podcast de la marca, dos voces (serie «clips»): (programa, [(quién, frase), ...])
Sin cifras, premios ni reseñas inventadas: solo lo que la marca ya dice en marcas.py (oferta, lema, productos).
Voces: A = mujer, B = hombre."""

CUNAS = {
    "grano-alto": ("A", "¿Ya probaste un café que viene directo del monte? En Grano Alto tostamos en Jarabacoa, en pequeñas tandas, "
                        "para que cada taza llegue con todo su aroma. Y los jueves, el cold brew va dos por uno. "
                        "Grano Alto. Del monte a tu taza, recién tostado."),
    "marea": ("B", "El pescado que hoy sale del mar, hoy llega a tu mesa. En Marea, frente a la playa de Boca Chica, "
                   "te servimos chillo frito con tostones, ceviche y langosta a la plancha. Pide la pesca del día y la bebida va incluida. "
                   "Marea. Lo que sale hoy del mar, en tu mesa hoy."),
    "dental-brisa": ("A", "Si llevas tiempo posponiendo tu cita con el dentista, este es el momento. En Dental Brisa, en Santiago, "
                          "te explicamos cada paso antes de empezar, sin prisas y sin sustos. Tu primera revisión incluye la radiografía. "
                          "Dental Brisa. Sonreír sin miedo, desde la primera cita."),
    "el-tornillo": ("B", "¿Se te dañó la llave del baño un domingo? En El Tornillo, en Santo Domingo Este, tenemos la pieza y te decimos cómo ponerla. "
                         "Pintura, herramientas, plomería y electricidad, todo en un solo lugar. Y en compras de ochenta y cinco dólares, la entrega es gratis. "
                         "El Tornillo. Si se arregla, aquí está la pieza."),
    "cacao-samana": ("A", "En Samaná, el chocolate empieza en el árbol. En Cacao Samaná fermentamos, secamos y molemos nuestro propio cacao, sin atajos. "
                          "Ven a la finca, conoce el proceso y haz tu propia barra para llevar. "
                          "Cacao Samaná. Del árbol a la barra, sin atajos."),
    "larimar-azul": ("A", "Hay una piedra que solo se encuentra en las montañas de Barahona: el larimar. En Larimar Azul la convertimos en aretes, "
                          "collares y anillos de plata, hechos a mano. Y el grabado es gratis en todas las piezas. "
                          "Larimar Azul. La piedra del Caribe, hecha joya."),
    "ritmo-gym": ("B", "¿Otra vez el lunes empiezas? Empieza hoy. En Ritmo Gym, en Piantini, tienes clases en grupo, entrenador personal "
                       "y una sala abierta desde temprano. Tu primera semana es gratis, sin compromiso. "
                       "Ritmo Gym. Entrena con el ritmo de la ciudad."),
    "bloque-uno": ("B", "Antes de firmar, recorre tu casa. En Bloque Uno, en Punta Cana, te mostramos tu villa en un recorrido en tres dimensiones: "
                        "los espacios, la luz y los acabados, antes de poner el primer bloque. "
                        "Bloque Uno. Casas que se ven antes de construirlas."),
    "flor-de-bayahibe": ("A", "Tu piel también merece lo natural. En Flor de Bayahíbe hacemos cremas, jabones y aceites con manteca de cacao "
                              "y flores del Caribe, en La Romana. Este mes, el kit de regalo te llega con envío gratis. "
                              "Flor de Bayahíbe. Cuidado natural con flores del Caribe."),
    "saona-tours": ("B", "Un día entero de catamarán, arena blanca y agua clara. Con Saona Tours sales desde Bayahíbe hacia la isla Saona, "
                         "con almuerzo en la playa y parada en la piscina natural. Y los niños menores de cinco años van gratis. "
                         "Saona Tours. Un día de catamarán, arena y agua clara."),
}

CLIPS = {
    "grano-alto": ("Café de altura, el podcast", [
        ("A", "¿Cuál es el error más común al preparar café en casa?"),
        ("B", "Moler el grano días antes. El café molido pierde el aroma muy rápido."),
        ("A", "¿Entonces se muele justo antes?"),
        ("B", "Justo antes. Y el agua, que no hierva: un poquito antes del hervor, y ya notas la diferencia en la taza."),
    ]),
    "marea": ("En la mesa con Marea", [
        ("A", "¿Cómo sé si un pescado está fresco de verdad?"),
        ("B", "Mírale los ojos. Si están brillantes y no hundidos, salió hace poco del agua."),
        ("A", "¿Y el olor?"),
        ("B", "Tiene que oler a mar, no a pescado. Si huele fuerte, ese no es de hoy."),
    ]),
    "dental-brisa": ("Sonrisa sin miedo", [
        ("A", "Mucha gente dice que le sangran las encías al cepillarse. ¿Eso es normal?"),
        ("B", "Es común, pero no es normal. Casi siempre es inflamación por la placa que queda entre los dientes."),
        ("A", "¿Y qué hago?"),
        ("B", "Hilo dental todos los días y una revisión. Si lo atiendes a tiempo, se resuelve fácil."),
    ]),
    "el-tornillo": ("Arréglalo tú", [
        ("B", "El grifo que gotea es lo que más nos preguntan."),
        ("A", "¿Y casi siempre qué es?"),
        ("B", "Una gomita de diez centavos. Cierras la llave de paso, desarmas el grifo y la cambias."),
        ("A", "¿Así de simple?"),
        ("B", "Así de simple. Trae la gomita vieja y te damos la igualita."),
    ]),
    "cacao-samana": ("Del árbol a la barra", [
        ("A", "¿Qué diferencia hay entre un chocolate de setenta por ciento y uno de leche?"),
        ("B", "El setenta por ciento dice cuánto del chocolate es cacao. El resto, casi todo, es azúcar."),
        ("A", "O sea, más cacao, menos azúcar."),
        ("B", "Exacto. Y se nota más el sabor de la finca: frutas, nueces, hasta un toque de café."),
    ]),
    "larimar-azul": ("Piedras del Caribe", [
        ("B", "¿Cómo sé si un larimar es de verdad?"),
        ("A", "Mira el dibujo de la piedra. El larimar real tiene vetas blancas, como el reflejo del sol en el agua."),
        ("B", "¿Y si es azul parejo, sin manchas?"),
        ("A", "Desconfía. Un azul perfecto, sin vetas, casi siempre es vidrio o resina."),
    ]),
    "ritmo-gym": ("Ritmo en vivo", [
        ("A", "Si empiezo de cero, ¿cuántos días a la semana debería entrenar?"),
        ("B", "Tres. Tres días bien hechos valen más que seis a medias."),
        ("A", "¿Y el cardio?"),
        ("B", "Caminar rápido treinta minutos los otros días ya cuenta. Lo importante es no parar."),
    ]),
    "bloque-uno": ("Construir sin sorpresas", [
        ("A", "¿Qué es lo primero que debería revisar antes de comprar un terreno?"),
        ("B", "Los papeles. Que el título esté limpio y que el uso de suelo permita lo que quieres construir."),
        ("A", "¿Y después?"),
        ("B", "Después, el suelo. Un estudio de suelo te ahorra muchos problemas en los cimientos."),
    ]),
    "flor-de-bayahibe": ("Natural de verdad", [
        ("B", "¿La manteca de cacao sirve para la cara?"),
        ("A", "Para el cuerpo y las manos es buenísima, sobre todo con este sol."),
        ("B", "¿Pero para la cara no?"),
        ("A", "Si tu piel es grasa, mejor algo más ligero, como aceite de almendras. Una crema no sirve igual para todos."),
    ]),
    "saona-tours": ("Rumbo a Saona", [
        ("A", "¿Qué no puede faltar en la mochila para ir a la isla?"),
        ("B", "Protector solar que no dañe el arrecife, gorra y una toalla."),
        ("A", "¿Y el celular?"),
        ("B", "En una bolsita contra el agua. En la piscina natural vas a querer fotos, créeme."),
    ]),
}
