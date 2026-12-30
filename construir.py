#!/usr/bin/env python3
"""Construye palareview.com (español en la raíz, inglés en /en/).

    python3 construir.py                       # genera la web en la raíz del repo
    python3 construir.py --vista-previa DIR    # además, copia en DIR con enlaces a index.html (para verla fuera de GitHub Pages)

Datos: datos/palas.json y datos/guias.json. Textos legales: contenido/legales.py.
Solo usa la biblioteca estándar de Python.
"""
import hashlib, datetime, json, pathlib, re, shutil, sys
from html import escape
from urllib.parse import quote

RAIZ = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "contenido"))
import legales  # noqa: E402

DOMINIO = "https://palareview.com"
LANZADA = True           # True el día del lanzamiento: quita el noindex de todas las páginas
ANIO = 2026

_MANUALES = json.loads((RAIZ / "datos/palas.json").read_text(encoding="utf-8"))["palas"]
_CATALOGO = json.loads((RAIZ / "datos/palas-catalogo.json").read_text(encoding="utf-8"))["palas"]
_h = {p.get("handle") for p in _MANUALES}
_PRF = RAIZ / "datos/precios.json"   # lo rehace cada día herramientas/precios.py (GitHub Actions)
PRECIOS = json.loads(_PRF.read_text(encoding="utf-8")) if _PRF.exists() else {"fecha": None, "palas": {}}
# contador de visitas (Luis, 1/12): Umami, sin cookies. Solo cuenta en palareview.com y respeta «No rastrear».
UMAMI_ID = "7a0e7b7c-2429-4d78-9398-c76fee5f1a69"
DESCUENTO = 10   # % del código BOLAPADEL sobre el precio de venta (también en palas rebajadas)
PALAS = _MANUALES + [p for p in _CATALOGO if p.get("handle") not in _h]   # las fichas hechas a mano mandan
# textos escritos a mano para palas del catálogo (Luis, 4/12: las descripciones de plantilla se repetían).
# Mandan sobre texto, si y no del catálogo; los datos técnicos siguen saliendo del catálogo.
TEXTOS = json.loads((RAIZ / "datos/textos.json").read_text(encoding="utf-8"))["palas"]
for _p in PALAS:
    if _p["id"] in TEXTOS:
        _p.update(TEXTOS[_p["id"]]); _p["texto_propio"] = True
    elif _p.get("auto"):
        # sin plantilla (Luis, 4/12: «No puede llevar plantilla!!!»): hasta que tenga su texto propio, la pala enseña solo sus datos
        _p["texto"] = {"es": [], "en": []}; _p["si"] = _p["no"] = ""
JUG_IGUAL = {"A. Sanchez": "Ari Sánchez"}   # la tienda da a la misma jugadora dos nombres (Arrow Hit Light 2026 y 2027): uno solo, para que el filtro saque todas sus palas
for _p in PALAS:
    if _p.get("jugador") in JUG_IGUAL: _p["jugador"] = JUG_IGUAL[_p["jugador"]]
DESTACADAS = 12   # palas en la portada
GUIAS = json.loads((RAIZ / "datos/guias.json").read_text(encoding="utf-8"))["guias"]
LANGS = ("es", "en")
OTRO = {"es": "en", "en": "es"}

RUTAS = {
    "es": {"home": "", "palas": "palas/", "pala": "palas/{}/", "comparar": "comparar/", "rankings": "rankings/", "ranking": "rankings/{}/",
           "guias": "guias/", "guia": "guias/{}/", "about": "quien-soy/", "aviso": "aviso-legal/", "priv": "privacidad/", "cook": "cookies/",
           "chollo": "chollo-del-dia/", "codigo": "codigo-bolapadel/", "regalo": "regalo/"},
    "en": {"home": "en/", "palas": "en/rackets/", "pala": "en/rackets/{}/", "comparar": "en/compare/", "rankings": "en/rankings/", "ranking": "en/rankings/{}/",
           "guias": "en/guides/", "guia": "en/guides/{}/", "about": "en/about/", "aviso": "en/legal-notice/", "priv": "en/privacy-policy/", "cook": "en/cookie-policy/",
           "chollo": "en/deal-of-the-day/", "codigo": "en/bolapadel-code/", "regalo": "en/gift-finder/"},
}
SALIDA = ["index.html", "404.html", "sitemap.xml", "robots.txt", "palas", "comparar", "rankings", "guias", "quien-soy", "quienes-somos", "aviso-legal", "privacidad", "cookies",
          "chollo-del-dia", "codigo-bolapadel", "regalo", "en"]

FORMA = {"es": {"redonda": "Redonda", "lágrima": "Lágrima", "híbrida": "Híbrida", "diamante": "Diamante"},
         "en": {"redonda": "Round", "lágrima": "Teardrop", "híbrida": "Hybrid", "diamante": "Diamond"}}
FORMA_HASH = {"redonda": "redonda", "lágrima": "lagrima", "híbrida": "hibrida", "diamante": "diamante"}
NIVEL_K = {"Iniciación": "iniciacion", "Intermedio": "intermedio", "Intermedio / avanzado": "intermedio", "Avanzado": "avanzado", "Experto": "avanzado"}
# material de la cara (feedback de un lector, 1/12): carbono, carbono y vidrio, o fibra de vidrio
MATERIAL = {"es": {"carbono": "Carbono", "mixta": "Carbono y vidrio", "vidrio": "Fibra de vidrio"},
            "en": {"carbono": "Carbon", "mixta": "Carbon and glass", "vidrio": "Fibreglass"}}
MATERIAL_LARGO = {"es": {"carbono": "carbono", "mixta": "carbono y fibra de vidrio", "vidrio": "fibra de vidrio"},
                  "en": {"carbono": "carbon", "mixta": "carbon and fibreglass", "vidrio": "fibreglass"}}
MATERIALES = json.loads((RAIZ / "datos/materiales.json").read_text(encoding="utf-8"))

T = {
 "es": dict(
    nav=[("home#buscador", "Buscador"), ("regalo", "Regalos"), ("palas", "Palas"), ("rankings", "Rankings"), ("comparar", "Comparar")],  # Guías fuera del menú (Luis, 12/12); siguen en el pie
    bus_lbl="Buscar una pala", bus_ph="Marca, modelo o jugador", bus_nada="No encuentro ninguna pala con «{}».", bus_todas="Ver todas las palas", bus_cerrar="Borrar",
    endorse="de Bola Pádel", bp_url="https://bolapadel.es", otro="English", inicio="Portada de PalaReview",
    home_t="Qué pala de pádel comprar según tu juego · PalaReview",
    home_d="Contesta dos preguntas y te enseño tres palas de pádel que encajan contigo: para quién es cada una, su precio de hoy y sus datos oficiales.",
    h1="Dos preguntas y te quedas con tres palas", lead="Dime tu nivel y cómo juegas. Yo te digo qué tres miraría y para quién es cada una.",
    tres_h="Tus tres palas", tres_n=dict(capricho="El capricho", encaja="La que mejor encaja", facil="La más fácil de jugar", otra="También te puede ir"), tres_h0="Las que yo miraría", tres_btn="Comprar con −10 %", tres_mas="Ver más palas que encajan",
    preguntas=[("nivel", "Tu nivel", [("empiezo", "Empiezo"), ("intermedio", "Intermedio"), ("avanzado", "Avanzado")]),
               ("juego", "Cómo juegas", [("defiendo", "Defiendo y construyo"), ("todo", "Un poco de todo"), ("ataco", "Ataco y remato")]),
],
    nota_buscador="Las ordeno con los datos de cada pala: nivel, forma, balance y precio.", tres="Las tres que mejor encajan",
    encajan="Las que mejor encajan contigo", encajan_n="{} palas, de la que más encaja a la que menos.", encajan_1="Solo encaja una pala.", aviso_nivel="Ninguna pala de {marca} encaja con tu nivel. Te enseño las suyas que más se acercan.", encajan_0="Ninguna pala encaja con estas respuestas. Prueba con otra marca o con otro jugador.", jug_lbl="Jugador", todos_jug="Todos", jug_n="Todas las palas de {jug}: {n}.", jug_1="La pala de {jug}.",
    mas="Ver más palas", atajos_rk="Rankings", atajos_gu="Guías",
    rankings="Rankings", rankings_sub="Ordenados con los datos de cada marca.", ver_ranking="Ver ranking",
    todas="Todas las palas", todas_sub="Cada pala con sus datos oficiales. Filtra por forma, marca, nivel o material, u ordénalas.", chip_todas="Todas",
    rk_orden=[("ranking", "Ranking"), ("baratas", "Más baratas"), ("caras", "Más caras")],
    ordenar="Ordenar", orden=[("destacadas", "Destacadas"), ("pegada", "Más pegada"), ("control", "Más control"), ("ligera", "Más ligeras"), ("precio", "Más baratas")],
    vacio="No hay palas con estos filtros.", ver_todas="Ver todas las palas", ver_n="Ver las {} palas", cuenta="{} palas",
    muestra="Palas", muestra_sub="Una muestra. En total hay {}, todas con sus datos oficiales.",
    marca_lbl="Marca", todas_marcas="Todas", nivel_lbl="Nivel", todos_niveles="Todos", mat_lbl="Material", todos_mat="Todos",
    niveles=[("iniciacion", "Iniciación"), ("intermedio", "Intermedio"), ("avanzado", "Avanzado")],
    top="Las {} primeras de {}.", ejes_nota_sin="Calculado con la forma y el peso: la marca no da el balance.",
    exclusiva="Exclusiva PadelPROShop",
    guias="Guías de compra", guias_sub="Lo que hay que saber antes de gastarte el dinero.", leer="Leer guía",
    about_h="Quién soy", about=["Soy Luis González. Fundé Bola Pádel, un medio digital de pádel.", "Cuento el circuito profesional. Quién gana, quién cambia de pareja, qué se mueve.", "PalaReview nace para lo que viene después: elegir tu pala.", "Aquí tienes cada pala con sus datos oficiales, explicados para que se entiendan. Un comparador. Un buscador que te orienta según tu nivel y tu juego. Y el enlace para comprarla."],
    como=[("Datos oficiales", "Peso, balance, forma y materiales salen de la web de cada marca y de las tiendas. Si no coinciden, lo digo."), ("Texto mío", "Cuento para quién es cada pala, sin tecnicismos y sin copiar la descripción de la tienda."), ("Enlaces de afiliado", "Si compras desde aquí, PalaReview gana una comisión que hace viable el proyecto. A ti no te cuesta ni un euro más.")],
    about_t="Quién soy · PalaReview", about_d="PalaReview es un proyecto de Bola Pádel. Cómo trabajo y de dónde salen los datos de cada pala.",
    ver="Comprar en<br>PadelPROShop", ver_tienda="Comprar en<br>PadelPROShop", buscar_tienda="Buscar en<br>PadelPROShop", ficha="Ver ficha de la",
    volver_palas="← Todas las palas", de_jug="La pala de {}", precio_nota="Precios de PadelPROShop<span class=\"ph\"></span>. Pueden cambiar: el que vale es el de la tienda.",
    hora_hoy=", comprobados hoy a las {}", hora_dia=", comprobados el {} a las {}",
    sin_precio="Mira el precio en la tienda", sin_precio_f="No he podido comprobar el precio hoy. Míralo en PadelPROShop.",
    con_cod="con BOLAPADEL", pvp_l="PVP", en_tienda="En PadelPROShop", con_codigo="con el código BOLAPADEL (−10 %)",
    ahorras="Te ahorras {} sobre el PVP.", agotada="Ahora mismo está agotada en la tienda.", alt_h="Está agotada. Mira estas", alt_p="La {} no tiene stock ahora mismo. Estas tres se le parecen y sí las hay.",
    codigo="Código BOLAPADEL: 10 % de descuento", comparar_btn="Comparar",
    aff="Enlace de afiliado: si compras, PalaReview gana una comisión que hace viable el proyecto. A ti no te cuesta más.",
    og_h="Ponle un overgrip", og_sub="Una pala nueva pide un overgrip nuevo. Con mi código bolapadel10 tienes un 10 % menos en los de SAMO.",
    og_cod="Si no sale el descuento al pagar, escribe:", og_aff="Enlaces de afiliado: si compras en SAMO o en ACE PRO GRIP desde aquí, PalaReview gana una comisión. A ti no te cuesta más.",
    ace_h="¿Te resbala la mano?", ace_t="Spray antideslizante ACE PRO GRIP, hecho en España. Con mi código bolapadel, un 10 % menos.", ace_cod="Código para ACE PRO GRIP:",
    ejes=(("Control", "Potencia"), ("Ligera", "Pesada")), ejes_nota="Calculado con la forma, el balance y el peso que da la marca.",
    entre="Entre {} y {}: {} de 100",
    asi="Así juega", si="Para ti si…", no="Mejor otra si…", tecnica="Ficha técnica", datos="Datos: {}.", parecidas="Parecidas",
    campos=dict(forma="Forma", peso="Peso", balance="Balance", cara="Cara", nucleo="Núcleo", marco="Marco", rugosidad="Rugosidad", tacto="Tacto", perfil="Perfil", superficie="Superficie", nivel="Nivel", estilo="Juego", jugador="Jugador", coleccion="Colección", versiones="Versiones"),
    perfil_cmp="Control ↔ Potencia", precio="Precio",
    pala_t="{}: forma, peso y balance · PalaReview",
    palas_t="Todas las palas de pádel · PalaReview", palas_d="Todas las palas de PalaReview con sus datos oficiales: forma, peso, balance y precio. Filtra por forma y ordénalas.",
    comparar_h="Compara palas", comparar_sub="Elige dos o tres y míralas lado a lado.", comparar_t="Comparador de palas de pádel · PalaReview",
    comparar_d="Compara dos o tres palas de pádel lado a lado: forma, peso, balance, materiales y precio.", pala_n="Pala {}", ninguna="Ninguna",
    volver_rankings="← Rankings", rankings_t="Rankings de palas de pádel · PalaReview", rankings_d="Rankings de palas de pádel ordenados con los datos oficiales de cada marca.",
    volver_guias="← Guías", guias_t="Guías para elegir pala de pádel · PalaReview", guias_d="Guías cortas para elegir pala: la forma, el peso y el balance, y qué mirar en tu primera pala.",
    upd="Última actualización: {}", trans="", toc="En esta página", legal="Legal",
    pie=[("home#buscador", "Buscador"), ("palas", "Palas"), ("chollo", "Chollo del día"), ("regalo", "Buscador de regalos"), ("rankings", "Rankings"), ("comparar", "Comparar"), ("guias", "Guías"), ("codigo", "Código BOLAPADEL"), ("about", "Quién soy")],
    pie_legal=[("aviso", "Aviso legal"), ("priv", "Privacidad"), ("cook", "Cookies")],
    pie_about="PalaReview es un proyecto de Bola Pádel.", pie_bp="Noticias de pádel en bolapadel.es",
    pie_aff="Algunos enlaces son de afiliado: si compras desde aquí, PalaReview gana una comisión que hace viable el proyecto, y a ti no te cuesta más. Con el código BOLAPADEL tienes un 10 % de descuento en PadelPROShop, con bolapadel10, un 10 % en los overgrips de SAMO, y con bolapadel, un 10 % en el spray de ACE PRO GRIP.",
    no_t="Página no encontrada · PalaReview", no_h="Esta página no existe", no_p="Puede que la haya movido. Empieza por el buscador o mira todas las palas.",
    silueta="Silueta de la {}, forma {}",
    foto_alt="Pala {}", perfil="Forma y balance",
    # franja del código en todas las páginas (Luis, 4/12: «lo que tienen ellos es lo que quiero»)
    cint_tx=("−10 %", " en PadelPROShop"), cint_como="Cómo se usa", cint_cho="Chollo del día →", copiar="Copiar", copiado="Copiado",
    # chollo del día: cada día, una de las palas con más ahorro con BOLAPADEL; debajo, el resto de rebajas
    cho_t="Chollo del día: una pala de pádel rebajada cada día · PalaReview",
    cho_d="Cada día, una de las palas con más rebaja de PadelPROShop, con su precio de hoy y lo que pagas con el código BOLAPADEL. Debajo, el resto de rebajas.",
    cho_h="Chollo del día", cho_lead="Cada día, una de las palas con más rebaja de PadelPROShop. Te enseño lo que pagas con mi código BOLAPADEL.",
    cho_k="Chollo del {}", meses=["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"], fecha="{d} de {m}",
    cho_ah="Hoy te ahorras {}", cho_pvp="PVP", cho_tienda="En PadelPROShop", cho_cod="Con BOLAPADEL", cho_ficha="Ver ficha", pct="−{} %",
    cho_exp="El ahorro es la diferencia entre el PVP y lo que pagas con el código.", cho_como="Cómo se usa el código",
    cho_viejo="Hoy no he podido comprobar los precios. Míralos en PadelPROShop.",
    cho_ninguna="Hoy no hay palas rebajadas con stock. Mira todas las palas.",
    reb_h="Más rebajas de hoy", reb_sub="Otras {} palas rebajadas con stock, de más a menos ahorro con BOLAPADEL.", reb_ah="Te ahorras {}", reb_mas="Ver más rebajas",
    # cómo usar el código
    cod_t="Cómo usar el código BOLAPADEL en PadelPROShop · PalaReview",
    cod_d="Con el código BOLAPADEL pagas un 10 % menos en PadelPROShop, también en palas rebajadas. Desde PalaReview ya va puesto. Así se usa.",
    cod_h="Cómo usar el código BOLAPADEL", cod_lead="Con BOLAPADEL pagas un 10 % menos en PadelPROShop, también en las palas que ya están rebajadas. Si compras desde PalaReview, el código ya va puesto.",
    cod_secs=[("Si entras desde PalaReview", ["Todos los botones «Comprar en PadelPROShop» de esta web llevan el código. Al abrir la tienda, el código se queda guardado y se aplica al pagar."],
               ["Elige tu pala aquí y pulsa «Comprar en PadelPROShop».", "En la tienda, añádela al carrito.", "Al pagar, mira el resumen: el descuento de BOLAPADEL tiene que salir ya restado.", "Si no sale, escribe BOLAPADEL en la casilla del código de descuento."]),
              ("Si entras directamente en la tienda", ["Escribe BOLAPADEL en la casilla del código de descuento cuando vayas a pagar. El 10 % se resta del precio de venta."], None),
              ("¿Vale en palas rebajadas?", ["Sí. El 10 % se aplica sobre el precio de venta, también cuando la pala ya está rebajada. Por eso en cada ficha te enseño tres precios: el PVP, el de la tienda y el que pagas con el código."], None),
              ("Qué gana PalaReview", ["Si compras con el código, PalaReview gana una comisión que hace viable el proyecto. A ti no te cuesta más: pagas un 10 % menos."], None)],
 ),
 "en": dict(
    nav=[("home#buscador", "Finder"), ("regalo", "Gifts"), ("palas", "Rackets"), ("rankings", "Rankings"), ("comparar", "Compare")],
    bus_lbl="Search for a racket", bus_ph="Brand, model or player", bus_nada="I can't find any racket matching «{}».", bus_todas="See all rackets", bus_cerrar="Clear",
    endorse="by Bola Pádel", bp_url="https://bolapadel.es/en/", otro="Español", inicio="PalaReview home",
    home_t="PalaReview · Find the padel racket that suits your game",
    home_d="Padel racket finder and comparison with official specs: shape, weight, balance and materials, explained so you can choose well.",
    h1="Two questions and you're down to three rackets", lead="Tell me your level and how you play. I'll tell you which three I'd look at and who each one is for.",
    tres_h="Your three rackets", tres_n=dict(capricho="The treat", encaja="The best fit", facil="The easiest to play with", otra="This one could suit you too"), tres_h0="The ones I'd look at", tres_btn="Buy with 10% off", tres_mas="See more rackets that fit",
    preguntas=[("nivel", "Your level", [("empiezo", "Beginner"), ("intermedio", "Intermediate"), ("avanzado", "Advanced")]),
               ("juego", "How you play", [("defiendo", "I defend and build"), ("todo", "A bit of everything"), ("ataco", "I attack and smash")]),
],
    nota_buscador="I rank them with each racket's specs: level, shape, balance and price.", tres="The three that fit best",
    encajan="The ones that suit you best", encajan_n="{} rackets, from best fit down.", encajan_1="Only one racket fits.", aviso_nivel="No {marca} racket fits your level. Here are its closest ones.", encajan_0="No racket fits these answers. Try another brand or another player.", jug_lbl="Player", todos_jug="All", jug_n="All of {jug}'s rackets: {n}.", jug_1="{jug}'s racket.",
    mas="Show more rackets", atajos_rk="Rankings", atajos_gu="Guides",
    rankings="Rankings", rankings_sub="Ranked with each brand's specs.", ver_ranking="See ranking",
    todas="All rackets", todas_sub="Every racket with its official specs. Filter by shape, brand, level or material, or sort them.", chip_todas="All",
    rk_orden=[("ranking", "Ranking"), ("baratas", "Cheapest"), ("caras", "Most expensive")],
    ordenar="Sort", orden=[("destacadas", "Featured"), ("pegada", "Most power"), ("control", "Most control"), ("ligera", "Lightest"), ("precio", "Cheapest")],
    vacio="No rackets match these filters.", ver_todas="See all rackets", ver_n="See all {} rackets", cuenta="{} rackets",
    muestra="Rackets", muestra_sub="A sample. There are {} in total, all with their official specs.",
    marca_lbl="Brand", todas_marcas="All", nivel_lbl="Level", todos_niveles="All", mat_lbl="Material", todos_mat="All",
    niveles=[("iniciacion", "Beginner"), ("intermedio", "Intermediate"), ("avanzado", "Advanced")],
    top="The top {} of {}.", ejes_nota_sin="Calculated from shape and weight: the brand doesn't give the balance.",
    exclusiva="PadelPROShop exclusive",
    guias="Buying guides", guias_sub="What to know before you spend your money.", leer="Read guide",
    about_h="About me", about=["I'm Luis González. I founded Bola Pádel, a padel news site.", "I cover the pro tour. Who wins, who switches partners, what's moving.", "PalaReview is for what comes next: choosing your racket.", "Here you'll find each racket with its official specs, explained so they make sense. A comparison tool. A finder that guides you by your level and your game. And the link to buy it."],
    como=[("Official specs", "Weight, balance, shape and materials come from each brand's website and from shops. If they don't match, I say so."), ("My own words", "I explain who each racket is for, without jargon and without copying the shop's description."), ("Affiliate links", "If you buy from here, PalaReview earns a commission that keeps the project going. It doesn't cost you a cent more.")],
    about_t="About me · PalaReview", about_d="PalaReview is a Bola Pádel project. How I work and where the data for each racket comes from.",
    ver="Buy at<br>PadelPROShop", ver_tienda="Buy at<br>PadelPROShop", buscar_tienda="Search at<br>PadelPROShop", ficha="See the specs of the",
    volver_palas="← All rackets", de_jug="{}'s racket", precio_nota="PadelPROShop prices<span class=\"ph\"></span>. They may change: the shop's price is the one that counts.",
    hora_hoy=", checked today at {} (Madrid time)", hora_dia=", checked on {} at {} (Madrid time)",
    sin_precio="See the price in the shop", sin_precio_f="I couldn't check the price today. See it at PadelPROShop.",
    con_cod="with BOLAPADEL", pvp_l="RRP", en_tienda="At PadelPROShop", con_codigo="with code BOLAPADEL (−10%)",
    ahorras="You save {} on the RRP.", agotada="Out of stock in the shop right now.", alt_h="Out of stock. Try these", alt_p="The {} is out of stock right now. These three are similar and available.",
    codigo="Code BOLAPADEL: 10% off", comparar_btn="Compare",
    aff="Affiliate link: if you buy, PalaReview earns a commission that keeps the project going. It costs you nothing extra.",
    og_h="Add an overgrip", og_sub="A new racket needs a new overgrip. With my code bolapadel10 you get 10% off SAMO's.",
    og_cod="If the discount doesn't show at checkout, type:", og_aff="Affiliate links: if you buy at SAMO or ACE PRO GRIP from here, PalaReview earns a commission. It costs you nothing extra.",
    ace_h="Does your hand slip?", ace_t="ACE PRO GRIP anti-slip spray, made in Spain. 10% off with my code bolapadel.", ace_cod="Code for ACE PRO GRIP:",
    ejes=(("Control", "Power"), ("Light", "Heavy")), ejes_nota="Calculated from the shape, balance and weight the brand gives.",
    entre="Between {} and {}: {} out of 100",
    asi="How it plays", si="For you if…", no="Pick another if…", tecnica="Specs", datos="Data: {}.", parecidas="Similar rackets",
    campos=dict(forma="Shape", peso="Weight", balance="Balance", cara="Face", nucleo="Core", marco="Frame", rugosidad="Texture", tacto="Feel", perfil="Profile", superficie="Hitting surface", nivel="Level", estilo="Style", jugador="Player", coleccion="Season", versiones="Versions"),
    perfil_cmp="Control ↔ Power", precio="Price",
    pala_t="{}: shape, weight and balance · PalaReview",
    palas_t="All padel rackets · PalaReview", palas_d="Every racket on PalaReview with its official specs: shape, weight, balance and price. Filter by shape and sort them.",
    comparar_h="Compare rackets", comparar_sub="Pick two or three and see them side by side.", comparar_t="Padel racket comparison · PalaReview",
    comparar_d="Compare two or three padel rackets side by side: shape, weight, balance, materials and price.", pala_n="Racket {}", ninguna="None",
    volver_rankings="← Rankings", rankings_t="Padel racket rankings · PalaReview", rankings_d="Padel racket rankings sorted by each brand's official specs.",
    volver_guias="← Guides", guias_t="Guides to choosing a padel racket · PalaReview", guias_d="Short guides to choosing a racket: shape, weight and balance, and what to look for in your first racket.",
    upd="Last updated: {}", trans="English translation. If it differs from the Spanish version, the Spanish version applies.", toc="On this page", legal="Legal",
    pie=[("home#buscador", "Finder"), ("palas", "Rackets"), ("chollo", "Deal of the day"), ("regalo", "Gift finder"), ("rankings", "Rankings"), ("comparar", "Compare"), ("guias", "Guides"), ("codigo", "Code BOLAPADEL"), ("about", "About me")],
    pie_legal=[("aviso", "Legal notice"), ("priv", "Privacy"), ("cook", "Cookies")],
    pie_about="PalaReview is a Bola Pádel project.", pie_bp="Padel news at bolapadel.es",
    pie_aff="Some links are affiliate links: if you buy through them, PalaReview earns a commission that keeps the project going, at no extra cost to you. With the code BOLAPADEL you get 10% off at PadelPROShop, with bolapadel10, 10% off SAMO overgrips, and with bolapadel, 10% off ACE PRO GRIP spray.",
    no_t="Page not found · PalaReview", no_h="This page doesn't exist", no_p="I may have moved it. Start with the finder or browse all the rackets.",
    silueta="Outline of the {}, {} shape",
    foto_alt="{} padel racket", perfil="Shape and balance",
    cint_tx=("10% off", " at PadelPROShop"), cint_como="How to use it", cint_cho="Deal of the day →", copiar="Copy", copiado="Copied",
    cho_t="Deal of the day: a discounted padel racket every day · PalaReview",
    cho_d="Every day, one of the most discounted rackets at PadelPROShop, with today's price and what you pay with the code BOLAPADEL. Below, the rest of the deals.",
    cho_h="Deal of the day", cho_lead="Every day, one of the most discounted rackets at PadelPROShop. I show you what you pay with my code BOLAPADEL.",
    cho_k="Deal for {}", meses=["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"], fecha="{d} {m}",
    cho_ah="You save {} today", cho_pvp="RRP", cho_tienda="At PadelPROShop", cho_cod="With BOLAPADEL", cho_ficha="See specs", pct="−{}%",
    cho_exp="The saving is the difference between the RRP and what you pay with the code.", cho_como="How to use the code",
    cho_viejo="I couldn't check the prices today. See them at PadelPROShop.",
    cho_ninguna="No discounted rackets in stock today. Browse all the rackets.",
    reb_h="More deals today", reb_sub="{} other discounted rackets in stock, from the biggest saving with BOLAPADEL down.", reb_ah="You save {}", reb_mas="Show more deals",
    cod_t="How to use the code BOLAPADEL at PadelPROShop · PalaReview",
    cod_d="With the code BOLAPADEL you pay 10% less at PadelPROShop, sale rackets included. From PalaReview it's already applied. Here's how it works.",
    cod_h="How to use the code BOLAPADEL", cod_lead="With BOLAPADEL you pay 10% less at PadelPROShop, even on rackets that are already on sale. If you buy from PalaReview, the code is already applied.",
    cod_secs=[("If you come from PalaReview", ["Every “Buy at PadelPROShop” button on this site carries the code. When the shop opens, the code is saved and applied at checkout."],
               ["Pick your racket here and tap “Buy at PadelPROShop”.", "In the shop, add it to your basket.", "At checkout, look at the summary: the BOLAPADEL discount should already be taken off.", "If it isn't, type BOLAPADEL in the discount code box."]),
              ("If you go straight to the shop", ["Type BOLAPADEL in the discount code box when you check out. The 10% comes off the sale price."], None),
              ("Does it work on sale rackets?", ["Yes. The 10% comes off the sale price, even when the racket is already discounted. That's why every racket page shows three prices: the RRP, the shop's price and what you pay with the code."], None),
              ("What PalaReview gets", ["If you buy with the code, PalaReview earns a commission that keeps the project going. It costs you nothing extra: you pay 10% less."], None)],
 ),
}

RANKINGS = [
    {"id": "potencia", "slug": {"es": "las-que-mas-pegan", "en": "most-powerful"},
     "t": {"es": "Las que más pegan", "en": "The hardest hitters"},
     "d": {"es": "Ordenadas por forma y balance: diamante y balance alto, arriba del todo.", "en": "Sorted by shape and balance: diamond and high balance at the top."},
     "f": lambda a: sorted(a, key=lambda p: (-p["pow"], -p["prio"]))},
    {"id": "control", "slug": {"es": "las-mas-de-control", "en": "most-control"},
     "t": {"es": "Las más de control", "en": "The most control"},
     "d": {"es": "Al revés: redondas y de balance bajo, arriba del todo.", "en": "The other way round: round shapes and low balance at the top."},
     "f": lambda a: sorted(a, key=lambda p: (p["pow"], p["avg"], -p["prio"]))},
    {"id": "ligeras", "slug": {"es": "las-mas-ligeras", "en": "lightest"},
     "t": {"es": "Las más ligeras", "en": "The lightest"},
     "d": {"es": "Ordenadas por el peso medio que da la marca.", "en": "Sorted by the average weight the brand gives."},
     "f": lambda a: sorted(a, key=lambda p: (p["avg"], -p["prio"]))},
    {"id": "menos-300", "slug": {"es": "por-menos-de-300-euros", "en": "under-300-euros"},
     "t": {"es": "Por menos de 300 €", "en": "Under €300"},
     "d": {"es": "Las que te salen por menos de 300 € con el código BOLAPADEL. Primero, las más nuevas y de gama más alta.", "en": "The ones that cost you under €300 with code BOLAPADEL. Newest and highest-end first."},
     "f": lambda a: sorted([p for p in a if p["precio"] < 300], key=lambda p: -p["prio"])},
    {"id": "iniciacion", "slug": {"es": "para-empezar", "en": "for-beginners"},
     "t": {"es": "Para empezar", "en": "For beginners"},
     "d": {"es": "Las que la tienda pone para iniciación, de más control a menos.", "en": "The ones the shop rates for beginners, from most to least control."},
     "f": lambda a: sorted([p for p in a if tr(p["nivel"], "es") == "Iniciación"], key=lambda p: (p["pow"], -p["prio"]))},
]
TOP = 20

# ------------------------------------------------------------------ utilidades
def tr(v, lang):
    return v.get(lang, v.get("es")) if isinstance(v, dict) else v

def ruta(lang, key, arg=None):
    r = RUTAS[lang][key]
    return r.format(arg) if arg is not None else r

def rel(cur, target):
    """Enlace relativo desde la carpeta 'cur' (p. ej. 'palas/x/') a 'target' (p. ej. 'comparar/')."""
    return "../" * cur.count("/") + target or "./"

def eur(n, lang):
    s = f"{n:,.0f}" if float(n).is_integer() else f"{n:,.2f}"
    if lang == "es":
        s = s.replace(",", "X").replace(".", ",").replace("X", ".")
        return s + " €"
    return "€" + s

def num(x, lang):
    s = f"{x:g}"
    return s.replace(".", ",") if lang == "es" else s

def peso_txt(p):
    a, b = p["peso"]
    return f"{a} g" if a == b else f"{a}–{b} g"

def compra(p, lang, camp="fichas"):
    pre = "/en" if lang == "en" else ""
    dest = f"{pre}/products/{p['handle']}" if p.get("handle") else f"{pre}/search?q={p['busqueda']}"
    return (f"https://padelproshop.com/discount/BOLAPADEL?redirect={quote(dest, safe='')}"
            f"&utm_source=palareview&utm_medium=web&utm_campaign={camp}&utm_content={p['id']}")

# ------------------------------------------------------------ overgrips SAMO (venta cruzada en cada ficha)
# Acuerdo de Luis con SAMO (15/12): código bolapadel10, 10 % en samogrip.com (Shopify: /discount/CODIGO lo aplica solo).
# Sin precios: no se comprueban a diario y un precio viejo engaña.
SAMO_COD = "bolapadel10"
SAMO = [("samo-overgrips-padel-lisos", "lisos",
         {"es": ("Lisos DRY", "Tacto seco y liso."), "en": ("Smooth DRY", "Dry, smooth feel.")}),
        ("60-overgrips-de-padel-resin-adherentes", "resin",
         {"es": ("RESIN Adherence", "Tacto adherente."), "en": ("RESIN Adherence", "Tacky feel.")}),
        ("samo-overgrips-padel-perforados-pack-60", "perforados",
         {"es": ("Perforados DRY", "Tacto seco, perforados."), "en": ("Perforated DRY", "Dry feel, perforated.")}),
        ("pack-prueba-overgrips-dry-liso-resin", "pack-prueba",
         {"es": ("Pack de prueba", "8 DRY lisos y 8 RESIN, para probar los dos."), "en": ("Trial pack", "8 smooth DRY and 8 RESIN, to try both.")})]

def samo_url(handle, pala_id):
    return (f"https://www.samogrip.com/discount/{SAMO_COD}?redirect={quote('/products/' + handle, safe='')}"
            f"&utm_source=palareview&utm_medium=web&utm_campaign=overgrip&utm_content={pala_id}")

# Spray antideslizante ACE PRO GRIP (Luis, 15/12): código bolapadel, 10 % en aceprogrip.es (Shopify). Sin precio.
ACE_COD = "bolapadel"
def ace_url(pala_id):
    return (f"https://www.aceprogrip.es/discount/{ACE_COD}?redirect={quote('/products/spray-antideslizante-padel', safe='')}"
            f"&utm_source=palareview&utm_medium=web&utm_campaign=spray&utm_content={pala_id}")

def bloque_samo(p, lang):
    t = T[lang]
    items = "".join(f'<a class="og" href="{escape(samo_url(h, p["id"]))}" target="_blank" rel="sponsored noopener" data-og="{k}">'
                    f'<b>{n}</b><span>{d}</span></a>' for h, k, tx in SAMO for n, d in [tx[lang]])
    return (f'<div class="samo"><h2>{t["og_h"]}</h2><p class="sub">{t["og_sub"]}</p><div class="ogs">{items}</div>'
            f'<p class="ogc">{t["og_cod"]} <button type="button" class="cod sm" data-copia="{SAMO_COD}" data-ok="{t["copiado"]}">'
            f'<b>{SAMO_COD}</b><span class="cp" aria-live="polite">{t["copiar"]}</span></button></p>'
            f'<a class="og ace" href="{escape(ace_url(p["id"]))}" target="_blank" rel="sponsored noopener">'
            f'<b>{t["ace_h"]}</b><span>{t["ace_t"]}</span></a>'
            f'<p class="ogc">{t["ace_cod"]} <button type="button" class="cod sm" data-copia="{ACE_COD}" data-ok="{t["copiado"]}">'
            f'<b>{ACE_COD}</b><span class="cp" aria-live="polite">{t["copiar"]}</span></button></p>'
            f'<p class="aff">{t["og_aff"]}</p></div>')

# ------------------------------------------------------------ fotos de las palas
def foto(p, cur, grande=False):
    """Ruta relativa a la foto de la pala (img/palas/<handle>.webp), si ya está bajada; si no, None."""
    h = p.get("handle")
    if not h or not (RAIZ / "img/palas" / f"{h}.webp").exists():
        return None
    return rel(cur, f"img/palas/{h}{'' if grande else '-p'}.webp")

def img_pala(p, lang, cur, grande=False, clase=""):
    u = foto(p, cur, grande)
    if not u:
        return None
    lado = 640 if grande else 260
    return (f'<img{f" class={chr(34)}{clase}{chr(34)}" if clase else ""} src="{u}" alt="{escape(T[lang]["foto_alt"].format(p["name"]))}" '
            f'width="{lado}" height="{lado}"{"" if grande else " loading=" + chr(34) + "lazy" + chr(34)} decoding="async">')

# --------------------------------------------------------- dibujo de cada pala
SH = {"redonda": dict(yw=140, k=78, a=80, b=92, tw=40, c=70), "lágrima": dict(yw=120, k=70, a=68, b=110, tw=36, c=62),
      "híbrida": dict(yw=108, k=58, a=58, b=118, tw=34, c=58), "diamante": dict(yw=94, k=42, a=46, b=130, tw=32, c=52),
      "geométrica": dict(yw=130, k=0, a=0, b=0, tw=32, c=0)}
SS = {"redonda": 1, "lágrima": 2, "híbrida": 2.2, "diamante": 3, "geométrica": 2.8}
GEO_HEAD = "M130 0L205 12L252 70L256 135L198 250L162 300L98 300L62 250L4 135L8 70L55 12Z"
GEO_OUT = "M130 0L205 12L252 70L256 135L198 250L162 300L152 332L152 446Q152 455 143 455L117 455Q108 455 108 446L108 332L98 300L62 250L4 135L8 70L55 12Z"

def _head(s):
    if s["yw"] == 130: return GEO_HEAD
    return (f"M130 0C{130+s['k']} 0 260 {s['yw']-s['a']} 260 {s['yw']}C260 {s['yw']+s['b']} {130+s['tw']} {300-s['c']} {130+s['tw']} 300"
            f"L{130-s['tw']} 300C{130-s['tw']} {300-s['c']} 0 {s['yw']+s['b']} 0 {s['yw']}C0 {s['yw']-s['a']} {130-s['k']} 0 130 0Z")

def _outline(s):
    if s["yw"] == 130: return GEO_OUT
    return (f"M130 0C{130+s['k']} 0 260 {s['yw']-s['a']} 260 {s['yw']}C260 {s['yw']+s['b']} {130+s['tw']} {300-s['c']} {130+s['tw']} 300"
            f"L152 332L152 446Q152 455 143 455L117 455Q108 455 108 446L108 332L{130-s['tw']} 300C{130-s['tw']} {300-s['c']} 0 {s['yw']+s['b']} 0 {s['yw']}"
            f"C0 {s['yw']-s['a']} {130-s['k']} 0 130 0Z")

HOLES = "".join(f'<circle cx="{x}" cy="{y}" r="3.6"/>' for r, y in enumerate(range(28, 248, 19)) for x in range(20 if r % 2 else 30, 242, 20))
GRIP = "".join(f"M108 {y+8}L152 {y}" for y in range(342, 439, 11))
_uid = [0]

def dibujo(forma, bal, nombre, lang, modo=0):
    """modo 0: tarjeta; 1: resultado; 2: ficha con la cota del balance."""
    s = SH[forma]; _uid[0] += 1; cid = f"k{_uid[0]}"
    sc = lambda f: f"translate(130 {s['yw']}) scale({f}) translate(-130 -{s['yw']})"
    hd = _head(s); by = 455 - bal if bal else 0; r = 16 if modo else 22
    ball = (f'<circle class="bp" cx="130" cy="{by}" r="{r}"/><path class="seam" d="M{130-r*.55:g} {by-r*.8:g}Q{130+r*.35:g} {by} {130-r*.55:g} {by+r*.8:g}"/>' if by else "")
    mid = (by + 455) / 2
    cota = (f'<g class="cota"><path class="ld" d="M{130+r+6} {by}H300"/><path d="M286 {by}H314M286 455H314M300 {by}V455"/>'
            f'<text x="324" y="{mid+6:g}">{num(bal/10, lang)} cm</text><text class="s" x="324" y="{mid+32:g}">balance</text></g>' if modo == 2 and by else "")
    vb = "-12 -12 444 480" if modo == 2 and by else "-12 -12 284 480"
    label = escape(T[lang]["silueta"].format(nombre, FORMA[lang][forma].lower()))
    return (f'<svg viewBox="{vb}" role="img" aria-label="{label}"><defs><clipPath id="{cid}"><path d="{hd}" transform="{sc(.8)}"/></clipPath></defs>'
            f'<path class="fc" d="{_outline(s)}"/><path class="fr" d="{hd}" transform="{sc(.93)}"/><g class="ho" clip-path="url(#{cid})"><use href="#agujeros"/></g>'
            f'<path class="gr" d="{GRIP}"/><path class="ht" d="M130 264C147 282 151 302 147 324L113 324C109 302 113 282 130 264Z"/>'
            f'<path class="ol" d="{_outline(s)}"/>{ball}{cota}</svg>')


def material(p):
    """Material de la cara: ('carbono' | 'mixta' | 'vidrio' | None, ¿hay que explicarlo junto al nombre?).
    Manda datos/materiales.json (palas sueltas y nombres comerciales); si no, lo que diga el nombre de la cara."""
    if p["id"] in MATERIALES["palas"]:
        return MATERIALES["palas"][p["id"]]["m"], True
    if p["id"] in MATERIALES["sin_dato"]:
        return None, False
    cara = tr(p.get("cara") or "", "es")
    if cara in MATERIALES["nombres"]:
        return MATERIALES["nombres"][cara]["m"], True
    s = cara.lower()
    c, v = bool(re.search(r"carb", s)), bool(re.search(r"vidrio|glass", s))
    return ("mixta" if c and v else "carbono" if c else "vidrio" if v else None), False

def cara_txt(p, lang):
    """La cara tal como la da la marca o la tienda; si es un nombre comercial, con su material al lado."""
    cara = tr(p.get("cara"), lang)
    if not p["mat"]:
        return cara
    if not cara:
        return MATERIAL[lang][p["mat"]]
    return f"{cara} ({MATERIAL_LARGO[lang][p['mat']]})" if p["mat_nombre"] else cara

for p in PALAS:
    # precio: el de venta en PadelPROShop, el PVP si la tienda lo da y es mayor, y el final con BOLAPADEL (redondeado hacia arriba)
    _pr = PRECIOS["palas"].get(p.get("handle") or "")
    p["venta"] = _pr["venta"] if _pr else p["precio"]
    p["pvp"] = _pr["pvp"] if _pr and _pr.get("pvp") and _pr["pvp"] > _pr["venta"] else None
    p["hay"] = _pr.get("hay", True) if _pr else True
    _c = round(p["venta"] * 100)
    p["precio"] = (_c * (100 - DESCUENTO) + 99) // 100 / 100
    # prioridad (Luis, 29/11): primero las más caras y las de colección más nueva
    _y = re.search(r"20\d\d", str(p.get("coleccion") or "") + " " + p["modelo"])
    p["anio"] = int(_y.group()) if _y else 0
    p["avg"] = sum(p["peso"]) / 2
    p["pow"] = round(((SS[p["forma"]] * .55 + p["bal_cat"] * .45) - 1) / 2 * 100)
    p["name"] = f"{p['marca']} {p['modelo']}"
    niv = tr(p["nivel"], "es")
    p["exp"] = "Experto" in niv
    p["adv"] = "Avanzado" in niv or "Experto" in niv
    p["duro"] = tr(p.get("tacto") or "", "es") in ("Duro", "Seco", "Firme")
    p["ini"] = niv == "Iniciación"
    p["mat"], p["mat_nombre"] = material(p)

ANIO_NUEVO = max(p["anio"] for p in PALAS)
for p in PALAS:   # valor = PVP (o precio de venta) + 100 € si es de la colección más nueva
    p["prio"] = round((p["pvp"] or p["venta"]) + (100 if p["anio"] == ANIO_NUEVO else 0), 2)
_pmin, _pmax = min(p["prio"] for p in PALAS), max(p["prio"] for p in PALAS)
for p in PALAS:
    p["prio_n"] = round((p["prio"] - _pmin) / ((_pmax - _pmin) or 1), 3)   # 0 = la de menos prioridad, 1 = la de más (redondeado como en el JS, para que ordenen igual)
PRIO = lambda p: -p["prio"]
BY_ID = {p["id"]: p for p in PALAS}

def puntua(p, st):
    t = {"defiendo": 10, "todo": 50, "ataco": 92}[st["juego"]]
    s = 100 - abs(p["pow"] - t)
    if st["nivel"] == "empiezo":
        # quien empieza: fuera las avanzadas y las de tacto duro; de las que quedan, primero las de más valor (Luis, 1/12)
        s -= p["pow"] * .35 + (60 if p["adv"] else 0)
        if p["precio"] > 300: s -= 12
        if p["duro"]: s -= 40
    if st["nivel"] == "intermedio" and p["exp"]: s -= 15
    if st["nivel"] == "intermedio" and p["ini"]: s -= 8
    if st["nivel"] == "avanzado" and p["ini"]: s -= 20
    if st["nivel"] == "avanzado" and p["adv"]: s += 6
    if not p["hay"]: s -= 40
    s += p["prio_n"] * (40 if st["nivel"] == "empiezo" else 30)   # empujón a las más caras y nuevas
    return s

POR_TANDA = 24   # Luis, 4/12: «En la portada aparecen 12 palas. Pon el doble, las más valiosas». palas que enseña el buscador cada vez (Luis, 4/12: «Solo aparecen tres… Deberían aparecer más»)

def encaja(p, st):
    """Palas que entran en la lista del buscador: la marca elegida; quien empieza, sin avanzadas ni tacto duro; quien es avanzado, sin las de iniciación.
    Sin preguntas de peso ni de material (Luis, 4/12: «no dar tantas opciones de filtro»)."""
    # filtro de jugador (Luis, 4/12: «mete el filtro jugador»): con un jugador elegido salen TODAS sus palas, sin mirar el nivel
    # (Luis, 4/12, 13:00: «cuando se elija como filtro a un jugador se muestren TODAS las palas de ese jugador, sin tener en cuenta el nivel»)
    if st.get("jug"): return p.get("jugador") == st["jug"]
    if st.get("marca") and p["marca"] != st["marca"]: return False   # filtro de marca (Luis, 4/12)
    if st.get("nivel_libre"): return True   # sin las exclusiones de nivel: solo cuando no queda ninguna (busca())
    if st["nivel"] == "empiezo" and (p["adv"] or p["duro"]): return False
    if st["nivel"] == "avanzado" and p["ini"]: return False
    return True

ESTRELLAS = (0, 4, 8, 12, 16, 20)   # puestos 1, 5, 9, 13, 17 y 21 de cada tanda: palas de jugador (Luis, 4/12: «esas palas deben estar visibles»)

def lista(st):
    """Todas las palas que encajan, de más a menos, en tandas de 12.
    En cada tanda, los puestos 1, 5 y 9 son para palas de jugador con stock (la pala de Galán, la de Tapia…):
    las de más valor y, a igual valor, la que más encaja; un jugador por tanda y, sin marca elegida, una marca.
    El resto, por encaje, sin repetir mucho la misma marca: en las tres primeras, dos como mucho; en cada tanda, tres como mucho
    (si no hay más, se rellena). Lo mismo en js/sitio.js (ordena).
    Con un jugador elegido: todas sus palas, primero las que hay en stock y, dentro, de más valor a menos."""
    if st.get("jug"):
        return sorted((p for p in PALAS if encaja(p, st)), key=lambda p: (not p["hay"], -p["prio"]))
    pun = {p["id"]: puntua(p, st) for p in PALAS}
    resto = sorted((p for p in PALAS if encaja(p, st)), key=lambda p: -pun[p["id"]])
    cand = sorted((p for p in resto if p.get("jugador") and p["hay"]), key=lambda p: (-p["prio"], -pun[p["id"]]))
    out = []
    while resto:
        quedan = {p["id"] for p in resto}
        est, jug, mar = [], set(), set()
        for p in cand:
            if len(est) == len(ESTRELLAS): break
            if p["id"] not in quedan or (p["jugador"] in jug and not st.get("jug")) or (not st.get("marca") and not st.get("jug") and p["marca"] in mar): continue
            est.append(p); jug.add(p["jugador"]); mar.add(p["marca"])
        ids = {p["id"] for p in est}
        fits = [p for p in resto if p["id"] not in ids]
        lote, n = [], {}
        for p in est: n[p["marca"]] = n.get(p["marca"], 0) + 1   # las de jugador cuentan para el límite de marca desde el principio
        while len(lote) < POR_TANDA and (fits or est):
            if est and (len(lote) in ESTRELLAS or not fits):
                lote.append(est.pop(0)); continue
            lim = 2 if not out and len(lote) < 3 else 6
            k = next((i for i, q in enumerate(fits) if n.get(q["marca"], 0) < lim), 0)
            p = fits.pop(k)
            lote.append(p); n[p["marca"]] = n.get(p["marca"], 0) + 1
        out += lote; resto = fits + est
    return out

def busca(st):
    """La lista del buscador, sin pantallas vacías (Luis, 4/12: «Elijo Babolat y no aparece ninguna»).
    Si no encaja ninguna (una marca sin palas para tu nivel), sin las exclusiones de nivel; la marca elegida se respeta.
    Devuelve (lista, aviso): aviso "" | "nivel". Lo mismo en js/sitio.js."""
    l = lista(st)
    if l: return l, ""
    return lista(dict(st, nivel_libre=True)), "nivel"

def tres(st):
    """Las tres palas de la portada (Luis, 30/12: «dentro encuentran mucho lío»). [(papel, pala)]
    capricho: la de más valor que va con su juego, de jugador si la hay · encaja: la que más se ajusta a nivel y juego ·
    facil: un escalón menos de potencia (forma y balance más bajos), sin tacto duro ni nivel experto.
    Con stock, con texto propio y de marcas distintas; si no hay bastantes (una marca con pocas), se va aflojando.
    Se calcula aquí para todas las respuestas y va en los datos de la portada: js/sitio.js solo lo lee."""
    t = {"defiendo": 10, "todo": 50, "ataco": 92}[st["juego"]]
    def de_nivel(p):
        niv = tr(p["nivel"], "es")
        return {"empiezo": not p["adv"] and not p["duro"], "intermedio": "Intermedio" in niv, "avanzado": p["adv"]}[st["nivel"]]
    base = [p for p in PALAS if p["hay"] and (not st.get("marca") or p["marca"] == st["marca"])]
    def ajuste(p):
        return 100 - abs(p["pow"] - t) + p["prio_n"] * 20 + (25 if st["nivel"] == "empiezo" and p["ini"] else 0)
    reglas = [lambda p: de_nivel(p) and p["si"], lambda p: encaja(p, st) and p["si"], lambda p: encaja(p, st), lambda p: True]
    out, marcas = {}, set()
    def elige(papel, orden, *filtros, reglas=reglas):
        # de lo más exigente a lo menos: primero cede la marca repetida, luego el tipo de juego, luego el nivel
        for r in reglas:
            for fil in filtros:
                for distinta in ((True, False) if not st.get("marca") else (False,)):
                    c = [p for p in base if r(p) and fil(p) and p not in out.values() and not (distinta and p["marca"] in marcas)]
                    if c:
                        out[papel] = min(c, key=orden); marcas.add(out[papel]["marca"]); return
    cerca = lambda p: abs(p["pow"] - t) <= 15
    medio = lambda p: abs(p["pow"] - t) <= 45
    # el capricho: palas de jugador también para nivel intermedio (Luis, 4/12: «esas palas deben estar visibles»), sin las de experto
    capr = [lambda p: encaja(p, st) and p["si"] and p.get("jugador") and not (st["nivel"] == "intermedio" and p["exp"])] + reglas
    elige("capricho", lambda p: -p["prio"], cerca, medio, lambda p: True, reglas=capr if st["nivel"] != "empiezo" else reglas)
    if "capricho" in out:
        tope = out["capricho"]["precio"]
        elige("encaja", lambda p: (-ajuste(p), -p["prio"]), lambda p: cerca(p) and p["precio"] <= tope, lambda p: medio(p) and p["precio"] <= tope)
        suave = lambda p: p["pow"] <= max(15, t - 30) and not p["duro"] and not p["exp"] and p["precio"] <= tope
        elige("facil", lambda p: (abs(p["pow"] - max(10, t - 42)), -ajuste(p)), lambda p: suave(p) and p["pow"] >= t - 45, suave)
    while len(out) < 3:   # una marca con pocas palas: se completa con las suyas que más se acercan
        c = [p for p in base if p not in out.values() and encaja(p, st)]
        if not c: break
        out[f"otra{len(out)}"] = min(c, key=lambda p: -ajuste(p))
    return sorted(((k[:4] if k.startswith("otra") else k, p) for k, p in out.items()), key=lambda x: -x[1]["precio"])   # de más a menos precio, siempre

def wpos(p):
    return max(0, min(100, (p["avg"] - 340) / 40 * 100))

# --------------------------------------------------------------- piezas de HTML
def ax(l, r, v, lang):
    return (f'<div class="ax"><span>{l}</span><div class="trk" role="img" aria-label="{escape(T[lang]["entre"].format(l.lower(), r.lower(), round(v)))}">'
            f'<i style="left:{v:.0f}%"></i></div><span class="r">{r}</span></div>')

def pz(p, lang):
    """Precio compacto: PVP tachado (si lo hay), precio final con BOLAPADEL y la etiqueta."""
    tach = f'<s>{eur(p["pvp"], lang)}</s>' if p["pvp"] else ""
    return f'<span class="pw" data-h="{escape(p.get("handle") or "")}">{tach}<span class="pr">{eur(p["precio"], lang)}</span><small>{T[lang]["con_cod"]}</small></span>'

def mat_mt(p, lang):
    """« · Carbono» para la línea de datos de tarjetas y resultados (nada si no hay fuente)."""
    return f" · {MATERIAL[lang][p['mat']]}" if p["mat"] else ""

def tarjeta(p, lang, cur, camp="fichas"):
    t = T[lang]; url = rel(cur, ruta(lang, "pala", p["slug"]))
    return (f'<article class="card" data-forma="{FORMA_HASH[p["forma"]]}" data-marca="{escape(p["marca"])}" data-nivel="{NIVEL_K.get(tr(p["nivel"], "es"), "avanzado")}" data-mat="{p["mat"] or ""}" data-pow="{p["pow"]}" data-avg="{p["avg"]:g}" data-precio="{p["precio"]:g}" data-prio="{p["prio"]:g}">'
            f'<a class="cd" href="{url}"><div class="mini">{img_pala(p, lang, cur) or dibujo(p["forma"], p["balance_mm"], p["name"], lang)}</div>'
            f'<div><p class="br">{escape(p["marca"])}</p><h3>{escape(p["modelo"])}</h3><p class="mt">{FORMA[lang][p["forma"]]} · {peso_txt(p)} · {escape(tr(p["estilo"], lang))}{mat_mt(p, lang)}</p></div></a>'
            f'<div class="cf">{pz(p, lang)}<a class="buy sm" href="{escape(compra(p, lang, camp))}" target="_blank" rel="sponsored noopener">{t["ver"]}</a></div></article>')

def resultado(p, lang, cur):
    t = T[lang]; url = rel(cur, ruta(lang, "pala", p["slug"]))
    return (f'<article class="rc"><a class="draw" href="{url}" aria-label="{t["ficha"]} {escape(p["name"])}">{img_pala(p, lang, cur) or dibujo(p["forma"], p["balance_mm"], p["name"], lang, 1)}</a>'
            f'<div style="display:grid;gap:8px"><div><p class="br">{escape(p["marca"])}</p><h3><a href="{url}">{escape(p["modelo"])}</a></h3>'
            f'{f'<p class="jg">{escape(t["de_jug"].format(p["jugador"]))}</p>' if p.get("jugador") else ""}'
            f'<p class="mt">{FORMA[lang][p["forma"]]} · {peso_txt(p)}{mat_mt(p, lang)}</p></div>{f'<p class="si">{escape(tr(p["si"], lang))}</p>' if p["si"] else ""}'
            f'<div class="rb">{pz(p, lang)}<a class="buy sm" href="{escape(compra(p, lang))}" target="_blank" rel="sponsored noopener">{t["ver"]}</a></div></div></article>')

def tarjeta_tres(papel, p, lang, cur, camp="tres"):
    """Una de las tres de la portada: papel, foto, para quién es, precio y comprar. Lo mismo en js/sitio.js (tarjetaTres)."""
    t = T[lang]; url = rel(cur, ruta(lang, "pala", p["slug"]))
    return (f'<article class="rc t3"><p class="papel">{t["tres_n"].get(papel, papel)}</p><a class="draw" href="{url}" aria-label="{t["ficha"]} {escape(p["name"])}">{img_pala(p, lang, cur) or dibujo(p["forma"], p["balance_mm"], p["name"], lang, 1)}</a>'
            f'<div class="tx"><p class="br">{escape(p["marca"])}</p><h3><a href="{url}">{escape(p["modelo"])}</a></h3>'
            f'{f'<p class="jg">{escape(t["de_jug"].format(p["jugador"]))}</p>' if p.get("jugador") else ""}'
            f'{f'<p class="si"><b>{t["si"]}</b> {escape(minus(tr(p["si"], lang), lang))}</p>' if p["si"] else ""}</div>'
            f'<div class="rb">{pz(p, lang)}<a class="buy" href="{escape(compra(p, lang, camp))}" target="_blank" rel="sponsored noopener">{t["tres_btn"]}</a></div></article>')

def minus(x, lang):
    """Primera letra en minúscula, para seguir a «Para ti si…» (en inglés, «I» y «You're» no se rompen)."""
    return x[:1].lower() + x[1:] if x and not (lang == "en" and x[:2] in ("I ", "I'")) else x

def datos_js(lang, cur, extra=None):
    t = T[lang]
    d = {"lang": lang, "txt": {"conCod": t["con_cod"], "ver": t["ver"], "ficha": t["ficha"], "ninguna": t["ninguna"], "silueta": t["silueta"], "formas": FORMA[lang], "deJug": t["de_jug"]},
         "palas": [{"id": p["id"], "name": p["name"], "marca": p["marca"], "modelo": p["modelo"], "formaTxt": FORMA[lang][p["forma"]],
                    "pesoTxt": peso_txt(p), "mat": p["mat"] or "", "matTxt": MATERIAL[lang][p["mat"]] if p["mat"] else "", "avg": p["avg"], "pow": p["pow"], "forma": p["forma"], "bal": p["balance_mm"], "precio": p["precio"], "precioTxt": eur(p["precio"], lang), "pvpTxt": eur(p["pvp"], lang) if p["pvp"] else "", "hay": p["hay"], "prioN": round(p["prio_n"], 3),
                    "duro": p["duro"], "exp": p["exp"], "adv": p["adv"], "ini": p["ini"], "si": tr(p["si"], lang), "h": p.get("handle") or "", "jug": p.get("jugador") or "", "prio": p["prio"],
                    "url": rel(cur, ruta(lang, "pala", p["slug"])), "buy": compra(p, lang),
                    "foto": foto(p, cur) or "", "fotoG": foto(p, cur, True) or "", "alt": T[lang]["foto_alt"].format(p["name"])} for p in PALAS]}
    if extra: extra(d)
    return '<script type="application/json" id="pr-datos">' + json.dumps(d, ensure_ascii=False).replace("</", "<\\/") + "</script>"

LOGO = ('<picture><source srcset="{up}img/palareview-logo-oscuro.svg" media="(prefers-color-scheme: dark)">'
        '<img src="{up}img/palareview-logo.svg" alt="PalaReview" width="{w}" height="{h}"></picture>')

def cod_btn(lang, clase="cod"):
    """Botón que copia BOLAPADEL (js/codigo.js). Solo copia el texto: no guarda ni manda nada."""
    t = T[lang]
    return (f'<button type="button" class="{clase}" data-copia="BOLAPADEL" data-ok="{t["copiado"]}">'
            f'<b>BOLAPADEL</b><span class="cp" aria-live="polite">{t["copiar"]}</span></button>')

def pagina(lang, key, arg, cur, titulo, desc, cuerpo, nav_key=None, jsonld=None, js=False, body_class="", alt=None, og_img=None, scripts=()):
    """alt: (key, arg) de la página equivalente en el otro idioma; por defecto, la misma clave."""
    t = T[lang]; o = OTRO[lang]; up = rel(cur, "") if cur else ""
    up = "../" * cur.count("/")
    akey, aarg_o = alt if alt else (key, arg)
    canon = DOMINIO + "/" + cur
    alt_es = DOMINIO + "/" + (ruta("es", akey, aarg_o["es"] if isinstance(aarg_o, dict) else aarg_o) if lang == "en" else cur)
    alt_en = DOMINIO + "/" + (ruta("en", akey, aarg_o["en"] if isinstance(aarg_o, dict) else aarg_o) if lang == "es" else cur)
    otro_rel = rel(cur, (alt_en if lang == "es" else alt_es)[len(DOMINIO) + 1:])
    nav = "".join(f'<a href="{rel(cur, ruta(lang, k.split("#")[0]))}{"#" + k.split("#")[1] if "#" in k else ""}"'
                  + (' aria-current="page"' if k == nav_key else "") + f">{n}</a>" for k, n in t["nav"])
    pie = "".join(f'<a href="{rel(cur, ruta(lang, k.split("#")[0]))}{"#" + k.split("#")[1] if "#" in k else ""}">{n}</a>' for k, n in t["pie"])
    pie_l = "".join(f'<a href="{rel(cur, ruta(lang, k))}">{n}</a>' for k, n in t["pie_legal"])
    robots = "" if LANZADA else '<meta name="robots" content="noindex">\n'
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>\n' if jsonld else ""
    return f"""<!DOCTYPE html>
<html lang="{lang}" data-precios="{up}datos/precios.json">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(titulo)}</title>
<meta name="description" content="{escape(desc)}">
{robots}<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="es" href="{alt_es}">
<link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="alternate" hreflang="x-default" href="{alt_es}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="PalaReview">
<meta property="og:locale" content="{'es_ES' if lang == 'es' else 'en_GB'}">
<meta property="og:title" content="{escape(titulo)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{canon}">{f'{chr(10)}<meta property="og:image" content="{og_img}">' if og_img else ''}
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{up}img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{up}img/apple-touch-icon.png">
<link rel="preload" href="{up}fonts/barlow-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}css/fuentes.css">
<link rel="stylesheet" href="{up}css/sitio.css">
{ld}</head>
<body{f' class="{body_class}"' if body_class else ''}>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><g id="agujeros">{HOLES}</g></defs></svg>
<header class="top"><div class="in">
<a class="logo" href="{rel(cur, ruta(lang, 'home'))}" aria-label="{t['inicio']}">{LOGO.format(up=up, w=178, h=34)}</a>
<a class="endorse" href="{t['bp_url']}">{t['endorse']}</a>
<nav aria-label="{'Principal' if lang == 'es' else 'Main'}">{nav}</nav>
<a class="lang" href="{otro_rel}" hreflang="{o}" lang="{o}">{t['otro']}</a>
<div class="bus" id="bus" role="search" data-src="{up}datos/buscar-{lang}.json" data-nada="{escape(t['bus_nada'])}" data-todas="{t['bus_todas']}" data-todas-url="{rel(cur, ruta(lang, 'palas'))}"><div class="bi">
<label class="vh" for="bus-q">{t['bus_lbl']}</label>
<input id="bus-q" type="search" placeholder="{t['bus_ph']}" autocomplete="off" spellcheck="false" enterkeyhint="search" role="combobox" aria-expanded="false" aria-controls="bus-r" aria-autocomplete="list">
<svg class="bus-l" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M15.5 15.5L21 21" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>
<button type="button" class="bus-x" aria-label="{t['bus_cerrar']}">×</button>
<ul id="bus-r" role="listbox" aria-label="{t['bus_lbl']}"></ul>
</div></div>
</div></header>
<div class="cint"><div class="in">
<p>{cod_btn(lang)} <span class="ctx">{t['cint_tx'][0]}<span class="cl">{t['cint_tx'][1]}</span></span> <a class="cc" href="{rel(cur, ruta(lang, 'codigo'))}">{t['cint_como']}</a></p>
<a class="chl" href="{rel(cur, ruta(lang, 'chollo'))}"{' aria-current="page"' if key == 'chollo' else ''}>{t['cint_cho']}</a>
</div></div>
<main>
{cuerpo}
</main>
<footer class="foot band"><div class="in">
<div><a class="logo" href="{rel(cur, ruta(lang, 'home'))}" aria-label="{t['inicio']}">{LOGO.format(up=up, w=210, h=40)}</a></div>
<div>
<nav aria-label="{'Pie' if lang == 'es' else 'Footer'}">{pie}</nav>
<nav class="lg" aria-label="{t['legal']}">{pie_l}</nav>
<p>{t['pie_about']}</p>
<a class="bp" href="{t['bp_url']}">{t['pie_bp']}</a>
<p>{t['pie_aff']}</p>
<p>© {ANIO} PalaReview</p>
</div>
</div></footer>
<script type="application/json" id="pr-ptxt">{json.dumps({k: t[k] for k in ("con_cod", "pvp_l", "en_tienda", "con_codigo", "ahorras", "agotada", "precio_nota", "hora_hoy", "hora_dia", "sin_precio", "sin_precio_f")}, ensure_ascii=False).replace("</", "<\\/")}</script>
<script src="{up}js/precios.js" defer></script>
{f'<script src="{up}js/sitio.js" defer></script>' if js else ''}{''.join(f'{chr(10)}<script src="{up}js/{s}" defer></script>' for s in scripts)}
{f'<script src="{up}js/idioma.js" defer></script>{chr(10)}' if lang == 'en' else ''}<script src="{up}js/codigo.js" defer></script>
<script src="{up}js/buscar.js" defer></script>
<script src="{up}js/visitas.js" defer></script>
<script defer src="https://cloud.umami.is/script.js" data-website-id="{UMAMI_ID}" data-domains="palareview.com" data-do-not-track="true"></script>
</body>
</html>
"""

# ------------------------------------------------------------------- páginas
def p_home(lang):
    # portada sencilla (Luis, 4/12: «Solo aparecen tres. Bajas y se ven siempre las mismas. Deberían aparecer más»):
    # dos preguntas (nivel y cómo juegas; Luis, 4/12: sin peso ni material) y la marca arriba (Luis, 4/12: «Podríamos añadir como filtro la marca?»), debajo todas las palas que encajan (de 24 en 24) y los rankings y las guías como enlaces
    t = T[lang]; cur = ruta(lang, "home")
    st = {"nivel": "intermedio", "juego": "todo", "marca": ""}
    todas, _ = busca(st)
    tr3 = tres(st)
    def con_tres(d):
        d["txt"].update(tresN=t["tres_n"], tresBtn=t["tres_btn"], si=t["si"])
        d["tres"] = {f"{n}|{j}|{m}": [[k, p["id"]] for k, p in tres({"nivel": n, "juego": j, "marca": m})]
                     for n in ("empiezo", "intermedio", "avanzado") for j in ("defiendo", "todo", "ataco") for m in [""] + sorted({p["marca"] for p in PALAS})}
    qs = "".join(f'<div class="q-{k}"><h2 class="q">{q}</h2><div class="seg" data-q="{k}" role="group" aria-label="{q}">'
                 + "".join(f'<button type="button" data-v="{v}" aria-pressed="{str(st[k] == v).lower()}">{n}</button>' for v, n in ops)
                 + "</div></div>" for k, q, ops in t["preguntas"])
    marcas = "".join(f'<option value="{escape(m)}">{escape(m)}</option>' for m in sorted({p["marca"] for p in PALAS}, key=str.lower))
    qs += f'<div class="q-marca"><label class="q" for="bmarca">{t["marca_lbl"]}</label><select id="bmarca"><option value="">{t["todas_marcas"]}</option>{marcas}</select></div>'
    jugs = "".join(f'<option value="{escape(j)}">{escape(j)}</option>' for j in sorted({p["jugador"] for p in PALAS if p.get("jugador")}, key=str.lower))
    qs += f'<div class="q-jug"><label class="q" for="bjug">{t["jug_lbl"]}</label><select id="bjug"><option value="">{t["todos_jug"]}</option>{jugs}</select></div>'
    rk = "".join(f'<a href="{rel(cur, ruta(lang, "ranking", r["slug"][lang]))}">{r["t"][lang]}</a>' for r in RANKINGS)
    gu = "".join(f'<a href="{rel(cur, ruta(lang, "guia", g["slug"][lang]))}">{g["titulo"][lang]}</a>' for g in GUIAS)
    cuerpo = f"""<div class="hero band" id="buscador"><div class="in">
<div class="ttl"><h1>{t['h1']}</h1><p class="lead">{t['lead']}</p><p class="rgl1"><a class="more" href="{rel(cur, ruta(lang, 'regalo'))}">{RG[lang]['home']}</a></p></div>
<div class="qs">{qs}</div>
</div></div>
<div class="band" id="b3"><div class="in">
<h2 class="h3t" data-tres="{escape(t['tres_h'])}" data-menos="{escape(t['tres_h0'])}">{t['tres_h']}</h2>
<div class="tres" id="tres" aria-live="polite">{''.join(tarjeta_tres(k, p, lang, cur) for k, p in tr3)}</div>
<p class="masp"><button type="button" class="ghost" id="abre" aria-expanded="false" aria-controls="resultados">{t['tres_mas']}</button></p>
</div></div>
<noscript><style>#resultados[hidden]{{display:block!important}}#abre{{display:none}}</style></noscript>
<div class="band" id="resultados" hidden><div class="in">
<div class="rhead"><h2>{t['encajan']}</h2><p class="sub" id="rcuenta" data-plantilla="{escape(t['encajan_n'])}" data-uno="{escape(t['encajan_1'])}" data-cero="{escape(t['encajan_0'])}" data-aviso-nivel="{escape(t['aviso_nivel'])}" data-jug-n="{escape(t['jug_n'])}" data-jug-uno="{escape(t['jug_1'])}">{t['encajan_n'].format(len(todas))}</p></div>
<div class="res" id="res" aria-live="polite">{''.join(resultado(p, lang, cur) for p in todas[:POR_TANDA])}</div>
<p class="masp"><button type="button" class="ghost" id="mas"{'' if len(todas) > POR_TANDA else ' hidden'}>{t['mas']}</button></p>
<p class="note">{t['nota_buscador']}</p>
</div></div>
<div class="band line atajos"><div class="in">
<div><h2 class="q">{t['atajos_rk']}</h2><div class="links">{rk}</div></div>
<div><h2 class="q">{t['atajos_gu']}</h2><div class="links">{gu}</div></div>
</div></div>
{datos_js(lang, cur, con_tres)}"""
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": "PalaReview", "url": DOMINIO + "/" + cur, "inLanguage": lang,
          "publisher": {"@type": "Organization", "name": "Bola Pádel", "url": "https://bolapadel.es"}}
    return cur, pagina(lang, "home", None, cur, t["home_t"], t["home_d"], cuerpo, jsonld=ld, js=True)

def bloque_rejilla(lang, cur, hn):
    """Todas las palas, con filtros (página /palas/)."""
    t = T[lang]
    formas = [f for f in ("diamante", "lágrima", "híbrida", "redonda") if any(p["forma"] == f for p in PALAS)]
    chips = f'<button type="button" data-v="todas" aria-pressed="true">{t["chip_todas"]}</button>' + "".join(
        f'<button type="button" data-v="{FORMA_HASH[f]}" aria-pressed="false">{FORMA[lang][f]}</button>' for f in formas)
    marcas = "".join(f'<option value="{escape(m)}">{escape(m)}</option>' for m in sorted({p["marca"] for p in PALAS}, key=str.lower))
    niveles = "".join(f'<option value="{k}">{n}</option>' for k, n in t["niveles"])
    mats = "".join(f'<option value="{k}">{MATERIAL[lang][k]}</option>' for k in ("carbono", "mixta", "vidrio") if any(p["mat"] == k for p in PALAS))
    ords = "".join(f'<option value="{v}">{n}</option>' for v, n in t["orden"])
    cards = "".join(tarjeta(p, lang, cur) for p in sorted(PALAS, key=PRIO))
    return f"""<div class="band" id="palas"><div class="in">
<div class="gh"><div><{hn}>{t['todas']}</{hn}><p class="sub">{t['todas_sub']} <span id="cuenta" data-plantilla="{t['cuenta']}">{t['cuenta'].format(len(PALAS))}</span></p></div></div>
<div class="ctrl" style="margin-bottom:20px"><div class="chips" id="fchips" role="group" aria-label="{t['campos']['forma']}">{chips}</div>
<label class="sel" for="fmarca">{t['marca_lbl']}<select id="fmarca"><option value="">{t['todas_marcas']}</option>{marcas}</select></label>
<label class="sel" for="fnivel">{t['nivel_lbl']}<select id="fnivel"><option value="">{t['todos_niveles']}</option>{niveles}</select></label>
<label class="sel" for="fmat">{t['mat_lbl']}<select id="fmat"><option value="">{t['todos_mat']}</option>{mats}</select></label>
<label class="sel" for="orden">{t['ordenar']}<select id="orden">{ords}</select></label></div>
<div class="grid" id="grid">{cards}</div>
<p class="empty" id="vacio" hidden>{t['vacio']}</p>
</div></div>"""

def bloque_guias(lang, cur):
    t = T[lang]
    cards = "".join(f'<a class="gc" href="{rel(cur, ruta(lang, "guia", g["slug"][lang]))}"><div class="shp">'
                    + "".join(dibujo(f, g["balance"], FORMA[lang][f], lang) for f in g["formas"])
                    + f'</div><h3>{g["titulo"][lang]}</h3><p>{g["intro"][lang]}</p><span class="more">{t["leer"]}</span></a>' for g in GUIAS)
    return f"""<div class="band line" id="guias"><div class="in">
<h2>{t['guias']}</h2><p class="sub">{t['guias_sub']}</p>
<div class="gd">{cards}</div>
</div></div>"""

def bloque_about(lang, cur, hn):
    t = T[lang]
    return f"""<div class="band line"><div class="in ab">
<div class="abt"><{hn}>{t['about_h']}</{hn}>{''.join(f'<p>{x}</p>' for x in t['about'])}</div>
<div class="hw">{''.join(f'<div><h3>{h}</h3><p>{x}</p></div>' for h, x in t['como'])}</div>
</div></div>"""

def p_palas(lang):
    t = T[lang]; cur = ruta(lang, "palas")
    cuerpo = bloque_rejilla(lang, cur, "h1")
    return cur, pagina(lang, "palas", None, cur, t["palas_t"], t["palas_d"], cuerpo, nav_key="palas", js=True)

def seo_pala(p, lang):
    """Título y texto de Google de cada ficha (Luis, 30/12, con los datos de Search Console: salían sin que nadie pulsara; decían «balance No publicado»).
    Sin cifra de precio ni «agotada»: Google tarda días en releer y un dato viejo engaña. Sin texto propio, solo los datos."""
    es = lang == "es"; n = p["name"]; j = p.get("jugador")
    if j: op = [f"{n}: la pala de {j} y su precio", f"{n}: la pala de {j}"] if es else [f"{n}: {j}'s racket and its price", f"{n}: {j}'s racket"]
    elif p["si"]: op = [f"{n}: para quién es y precio"] if es else [f"{n}: who it's for and price"]
    else: op = [f"{n}: precio, forma y peso"] if es else [f"{n}: price, shape and weight"]
    op = [op[0] + " · PalaReview"] + op
    tit = next((x for x in op if len(x) <= 62), op[-1])
    d = [FORMA[lang][p["forma"]], peso_txt(p)]
    if p["mat"]: d.append(MATERIAL_LARGO[lang][p["mat"]])
    d.append(("nivel " if es else "level: ") + tr(p["nivel"], lang).lower())
    datos = ", ".join(d) + "."
    si = f"{T[lang]['si']} {minus(tr(p['si'], lang), lang)} " if p["si"] else ""
    fin = "Mira su precio de hoy con un 10 % de descuento." if es else "See today's price with 10% off."
    return tit, f"{si}{datos} {fin}"

def alternativas(p):
    """Ficha agotada: tres palas con stock que se le parecen; primero las del mismo jugador o la misma línea y forma cercana. De más a menos precio."""
    linea = p["modelo"].split()[0]
    def dist(x):
        return (abs(x["pow"] - p["pow"]) + abs(x["avg"] - p["avg"]) * .5 + (0 if tr(x["nivel"], "es") == tr(p["nivel"], "es") else 15)
                - (30 if p.get("jugador") and x.get("jugador") == p["jugador"] else 0)
                - (30 if x["marca"] == p["marca"] and x["modelo"].split()[0] == linea else 0) - (10 if x["marca"] == p["marca"] else 0) - x["prio_n"] * 8)
    return sorted(sorted((x for x in PALAS if x is not p and x["hay"]), key=dist)[:3], key=lambda x: -x["precio"])

def p_pala(p, lang):
    t = T[lang]; c = t["campos"]; cur = ruta(lang, "pala", p["slug"])
    filas = [("forma", FORMA[lang][p["forma"]]), ("peso", peso_txt(p)), ("balance", tr(p["balance"], lang)), ("cara", cara_txt(p, lang)),
             ("nucleo", tr(p.get("nucleo"), lang)), ("marco", tr(p.get("marco"), lang)), ("rugosidad", tr(p.get("rugosidad"), lang)),
             ("tacto", tr(p.get("tacto"), lang)), ("perfil", p.get("perfil")), ("superficie", p.get("superficie")),
             ("nivel", tr(p["nivel"], lang)), ("estilo", tr(p["estilo"], lang)), ("jugador", p.get("jugador")),
             ("coleccion", p.get("coleccion")), ("versiones", tr(p.get("versiones"), lang))]
    spec = "".join(f"<div><dt>{c[k]}</dt><dd>{escape(v)}</dd></div>" for k, v in filas if v)
    sim = sorted([x for x in PALAS if x is not p], key=lambda x: abs(x["pow"] - p["pow"]) + abs(x["avg"] - p["avg"]) * .5
                 + (0 if tr(x["nivel"], "es") == tr(p["nivel"], "es") else 15) + (0 if x["marca"] != p["marca"] else 4) - x["prio_n"] * 8)[:3]
    boton = t["ver_tienda"] if p.get("handle") else t["buscar_tienda"]
    pc = f'{FORMA[lang][p["forma"]]} · {peso_txt(p)}' + ("" if p["balance_mm"] else f' · balance {escape(tr(p["balance"], lang).lower())}')
    ft = img_pala(p, lang, cur, True, "foto")
    # ficha más corta (Luis, 4/12): sin dibujo de forma y balance si hay foto; la forma y el balance ya van en la ficha técnica
    plate = ft or dibujo(p["forma"], p["balance_mm"], p["name"], lang, 2)
    axes = f'<div class="axes">{ax(*t["ejes"][0], p["pow"], lang)}{ax(*t["ejes"][1], wpos(p), lang)}<p class="note">{t["ejes_nota_sin"] if p.get("bal_estimado") else t["ejes_nota"]}</p></div>'
    # agotada: las alternativas con stock, arriba (Luis, 30/12); si no, «Parecidas» abajo, como siempre
    alt = "" if p["hay"] else f'<section class="alt"><h2>{t["alt_h"]}</h2><p class="sub">{t["alt_p"].format(escape(p["name"]))}</p><div class="grid">{"".join(tarjeta(x, lang, cur, "agotada") for x in alternativas(p))}</div></section>'
    cuerpo = f"""<div class="band"><div class="in">
<a class="back" href="{rel(cur, ruta(lang, 'palas'))}">{t['volver_palas']}</a>
{alt}<div class="pg"><div class="plate">{plate}<p class="pc">{pc}</p></div>
<div class="info"><p class="br">{escape(p['marca'])}</p><h1>{escape(p['modelo'])}</h1>{f'<p class="who">{escape(t["de_jug"].format(p["jugador"]))}</p>' if p.get('jugador') else ''}
<div class="tags"><span>{FORMA[lang][p['forma']]}</span><span>{escape(tr(p['estilo'], lang))}</span><span>{escape(tr(p['nivel'], lang))}</span>{f"<span>{t['exclusiva']}</span>" if p.get('exclusiva') else ''}</div>
<div class="buyrow"><div class="precios" data-h="{escape(p.get('handle') or '')}">{f'<p class="pv">{t["pvp_l"]} <s>{eur(p["pvp"], lang)}</s> · {t["en_tienda"]} {eur(p["venta"], lang)}</p>' if p['pvp'] else f'<p class="pv">{t["en_tienda"]} {eur(p["venta"], lang)}</p>'}
<p class="fin"><span class="pr big">{eur(p['precio'], lang)}</span> <span class="dc">{t['con_codigo']}</span></p>
{f'<p class="ah">{t["ahorras"].format(eur(round(p["pvp"] - p["precio"], 2), lang))}</p>' if p['pvp'] else ''}{f'<p class="ago">{t["agotada"]}</p>' if not p['hay'] else ''}<p class="pn">{t['precio_nota']}</p></div>
<a class="buy" href="{escape(compra(p, lang))}" target="_blank" rel="sponsored noopener">{boton}</a>
<a class="ghost" href="{rel(cur, ruta(lang, 'comparar'))}#{p['id']}">{t['comparar_btn']}</a>
<p class="aff">{t['aff']}</p></div>
{bloque_samo(p, lang)}
{axes}
{f"<h2>{t['asi']}</h2>" + ''.join(f'<p>{escape(x)}</p>' for x in p['texto'][lang]) if p['texto'][lang] else ''}
{f'<div class="fit"><div><h3>{t["si"]}</h3><p>{escape(tr(p["si"], lang))}</p></div><div><h3>{t["no"]}</h3><p>{escape(tr(p["no"], lang))}</p></div></div>' if p['si'] else ''}
<h2>{t['tecnica']}</h2><dl class="spec">{spec}</dl><p class="src">{t['datos'].format(escape(tr(p['fuentes'], lang)))}</p></div></div>
{'' if alt else f'<h2 class="simh">{t["parecidas"]}</h2><div class="grid">{"".join(tarjeta(x, lang, cur) for x in sim)}</div>'}
</div></div>
<div class="buybar"><div><b>{escape(p['modelo'])}</b>{pz(p, lang)}</div><a class="buy" href="{escape(compra(p, lang))}" target="_blank" rel="sponsored noopener">{t['ver']}</a></div>"""
    tit, desc = seo_pala(p, lang)
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "PalaReview", "item": DOMINIO + "/" + ruta(lang, "home")},
        {"@type": "ListItem", "position": 2, "name": dict(t["nav"])["palas"], "item": DOMINIO + "/" + ruta(lang, "palas")},
        {"@type": "ListItem", "position": 3, "name": p["name"], "item": DOMINIO + "/" + cur}]}
    og = DOMINIO + "/" + f"img/palas/{p['handle']}.webp" if ft else None
    return cur, pagina(lang, "pala", p["slug"], cur, tit, desc, cuerpo, nav_key="palas", jsonld=ld, body_class="vp" if p["hay"] else "", og_img=og)   # agotada: sin la barra fija de comprar

def p_comparar(lang):
    t = T[lang]; c = t["campos"]; cur = ruta(lang, "comparar")
    filas = [c["forma"], c["peso"], c["balance"], t["perfil_cmp"], c["cara"], c["nucleo"], c["rugosidad"], c["tacto"], c["nivel"], c["estilo"], t["precio"], ""]
    def extra(d):
        d["filas"] = filas
        for x, p in zip(d["palas"], PALAS):
            x["celdas"] = [FORMA[lang][p["forma"]], peso_txt(p), escape(tr(p["balance"], lang)),
                           f'<div class="trk" role="img" aria-label="{escape(T[lang]["entre"].format("control", t["ejes"][0][1].lower(), p["pow"]))}"><i style="left:{p["pow"]}%"></i></div>',
                           escape(cara_txt(p, lang) or "—"), escape(tr(p.get("nucleo"), lang) or "—"), escape(tr(p.get("rugosidad"), lang) or "—"),
                           escape(tr(p.get("tacto"), lang) or "—"), escape(tr(p["nivel"], lang)), escape(tr(p["estilo"], lang)),
                           pz(p, lang),
                           f'<a class="buy sm" href="{escape(compra(p, lang))}" target="_blank" rel="sponsored noopener">{t["ver"]}</a>']
    sels = "".join(f'<label for="c{i}">{t["pala_n"].format(i+1)}<select id="c{i}"></select></label>' for i in range(3))
    cuerpo = f"""<div class="band"><div class="in">
<h1>{t['comparar_h']}</h1><p class="sub">{t['comparar_sub']}</p>
<div class="csel">{sels}</div>
<div id="cv"></div>
<p class="note">{t['aff']}</p>
</div></div>
{datos_js(lang, cur, extra)}"""
    return cur, pagina(lang, "comparar", None, cur, t["comparar_t"], t["comparar_d"], cuerpo, nav_key="comparar", js=True)

def p_rankings(lang):
    t = T[lang]; cur = ruta(lang, "rankings")
    rk = "".join(f'<article class="rkc"><h2 style="font-size:24px"><a href="{rel(cur, ruta(lang, "ranking", r["slug"][lang]))}" style="text-decoration:none">{r["t"][lang]}</a></h2><p class="mt">{r["d"][lang]}</p><ol>'
                 + "".join(f'<li><a href="{rel(cur, ruta(lang, "pala", p["slug"]))}">{escape(p["name"])}</a></li>' for p in r["f"](PALAS)[:3])
                 + f'</ol><a class="more" href="{rel(cur, ruta(lang, "ranking", r["slug"][lang]))}">{t["ver_ranking"]}</a></article>' for r in RANKINGS)
    cuerpo = f'<div class="band"><div class="in"><h1>{t["rankings"]}</h1><p class="sub">{t["rankings_sub"]}</p><div class="rk">{rk}</div></div></div>'
    return cur, pagina(lang, "rankings", None, cur, t["rankings_t"], t["rankings_d"], cuerpo, nav_key="rankings")

def p_ranking(r, lang):
    t = T[lang]; cur = ruta(lang, "ranking", r["slug"][lang]); total = r["f"](PALAS); lista = total[:TOP]
    items = "".join(f'<li data-pos="{i}" data-precio="{p["precio"]:g}"><span class="no">{i}</span><a class="mini" href="{rel(cur, ruta(lang, "pala", p["slug"]))}" aria-label="{t["ficha"]} {escape(p["name"])}">{img_pala(p, lang, cur) or dibujo(p["forma"], p["balance_mm"], p["name"], lang)}</a>'
                    f'<div><p class="br">{escape(p["marca"])}</p><h3><a href="{rel(cur, ruta(lang, "pala", p["slug"]))}">{escape(p["modelo"])}</a></h3>'
                    f'<p class="mt">{FORMA[lang][p["forma"]]} · {peso_txt(p)} · balance {escape(tr(p["balance"], lang).lower())}</p></div>'
                    f'{pz(p, lang)}<a class="buy sm" href="{escape(compra(p, lang))}" target="_blank" rel="sponsored noopener">{t["ver"]}</a></li>'
                    for i, p in enumerate(lista, 1))
    cuerpo = f"""<div class="band"><div class="in">
<a class="back" href="{rel(cur, ruta(lang, 'rankings'))}">{t['volver_rankings']}</a>
<h1>{r['t'][lang]}</h1><p class="sub">{r['d'][lang]}{' ' + t['top'].format(TOP, len(total)) if len(total) > TOP else ''}</p>
<div class="ctrl" style="margin-top:18px"><label class="sel" for="rorden" hidden>{t['ordenar']}<select id="rorden">{''.join(f'<option value="{v}">{n}</option>' for v, n in t['rk_orden'])}</select></label></div>
<ol class="rkl">{items}</ol>
<p class="note" style="margin-top:16px">{t['aff']}</p>
</div></div>"""
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": r["t"][lang], "itemListElement": [
        {"@type": "ListItem", "position": i, "url": DOMINIO + "/" + ruta(lang, "pala", p["slug"]), "name": p["name"]} for i, p in enumerate(lista, 1)]}
    desc = r["d"][lang] + " " + ", ".join(p["name"] for p in lista[:3]) + "."
    return cur, pagina(lang, "ranking", r["slug"][lang], cur, f'{r["t"][lang]} · PalaReview', desc, cuerpo, nav_key="rankings", jsonld=ld, alt=("ranking", r["slug"]), js=True)

def p_guias(lang):
    t = T[lang]; cur = ruta(lang, "guias")
    cuerpo = bloque_guias(lang, cur).replace('class="band line"', 'class="band"', 1).replace(f"<h2>{t['guias']}</h2>", f"<h1>{t['guias']}</h1>", 1)
    return cur, pagina(lang, "guias", None, cur, t["guias_t"], t["guias_d"], cuerpo, nav_key="guias")

def enlace_guia(e, lang, cur):
    tipo, v = e
    if tipo == "forma":
        n = {"es": {"redonda": "Ver redondas", "lágrima": "Ver lágrimas", "diamante": "Ver diamantes"},
             "en": {"redonda": "See round rackets", "lágrima": "See teardrops", "diamante": "See diamonds"}}[lang][v]
        return rel(cur, ruta(lang, "palas")) + "#" + FORMA_HASH[v], n
    if tipo == "pala":
        p = BY_ID[v]; return rel(cur, ruta(lang, "pala", p["slug"])), p["name"]
    if tipo == "buscador":
        return rel(cur, ruta(lang, "home")) + "#buscador", T[lang]["nav"][0][1]
    if tipo == "guia":
        gg = next(x for x in GUIAS if x["id"] == v)
        return rel(cur, ruta(lang, "guia", gg["slug"][lang])), gg["titulo"][lang]
    r = next(x for x in RANKINGS if x["id"] == v)
    return rel(cur, ruta(lang, "ranking", r["slug"][lang])), r["t"][lang]

def enlaza(x, lang, cur):
    """[texto](buscador) en el texto de una guía → enlace al buscador de la portada."""
    return re.sub(r"\[([^\]]+)\]\(buscador\)", lambda m: f'<a href="{rel(cur, ruta(lang, "home"))}#buscador">{m.group(1)}</a>', x)

# guía de regalos: en cada tramo de precio (con BOLAPADEL), una pala para cada nivel de quien la recibe
PARA = ("empieza", "regular", "avanzado")
_REGALOS = {}

def _para_ok(p, k):
    if k == "empieza":    # cómoda y que perdone: nada de diamantes, tacto duro ni palas avanzadas
        return not p["adv"] and not p["duro"] and p["forma"] != "diamante"
    if k == "regular":
        return tr(p["nivel"], "es") in ("Intermedio", "Intermedio / avanzado")
    return p["adv"]

def estrellas(g):
    """Las palas de los jugadores, lo primero de la guía (Luis, 7/12: «no hay palas de Tapia, de Lebrón, de Galán»).
    Solo con stock y de más a menos precio: nunca las baratas primero (Luis, 7/12)."""
    ids = g.get("estrellas", {}).get("ids", [])
    return sorted((p for p in PALAS if p["id"] in ids and p["hay"]), key=lambda p: (-p["precio"], ids.index(p["id"])))

def regalos(g):
    """Las de más valor con stock (Luis: primero las caras y las nuevas), sin repetir marca en un tramo
    y, si se puede, como mucho 2 por marca en toda la guía. Se rehace en cada construcción, así que sigue a los precios."""
    if g["id"] in _REGALOS:
        return _REGALOS[g["id"]]
    usadas, por_marca, out = {p["id"] for p in estrellas(g)}, {}, []
    for tm in g["tramos"]:
        cand = sorted([p for p in PALAS if p["hay"] and p["precio"] >= tm["min"] and (tm["max"] is None or p["precio"] < tm["max"])], key=PRIO)
        fila, marcas = [], set()
        for k in PARA:
            ok = [p for p in cand if _para_ok(p, k) and p["id"] not in usadas and p["marca"] not in marcas]
            p = next((p for p in ok if por_marca.get(p["marca"], 0) < 2), ok[0] if ok else None)
            if p:
                fila.append((k, p)); usadas.add(p["id"]); marcas.add(p["marca"]); por_marca[p["marca"]] = por_marca.get(p["marca"], 0) + 1
        out.append((tm, fila))
    _REGALOS[g["id"]] = out
    return out

def bloque_regalos(g, lang, cur):
    t = T[lang]
    tramos = "".join(f'<h2>{tm["t"][lang]}</h2><div class="grid">'
                     + "".join(f'<div class="rg"><p class="para">{g["para"][lang][k]}</p>{tarjeta(p, lang, cur)}</div>' for k, p in fila)
                     + "</div>" for tm, fila in regalos(g) if fila)
    return f'<div class="in rgl">{tramos}<p class="note">{t["aff"]}</p></div>'

def bloque_estrellas(g, lang, cur):
    ps = estrellas(g)
    if not ps: return ""
    t, e = T[lang], g["estrellas"]
    return (f'<div class="in rgl"><h2>{e["t"][lang]}</h2><p style="margin-bottom:20px">{e["x"][lang]}</p><div class="grid">'
            + "".join(f'<div class="rg"><p class="para">{escape(t["de_jug"].format(p["jugador"]))}</p>{tarjeta(p, lang, cur)}</div>' for p in ps) + "</div></div>")

QUE_COMPRAR = {
 "es": dict(h={"empiezo": "Si empiezas", "intermedio": "Si ya juegas cada semana", "avanzado": "Si tienes nivel o compites"},
            j={"defiendo": "Defiendes y construyes", "todo": "Un poco de todo", "ataco": "Atacas y rematas"}),
 "en": dict(h={"empiezo": "If you're starting out", "intermedio": "If you already play every week", "avanzado": "If you're advanced or compete"},
            j={"defiendo": "You defend and build", "todo": "A bit of everything", "ataco": "You attack and smash"})}

def bloque_comprar(lang, cur):
    """Guía «Qué pala comprar» (Luis, 30/12: «que PalaReview aparezca cuando una persona tenga dudas de qué pala comprar»):
    por nivel, la que mejor encaja (tres()) con cada forma de jugar. De más a menos precio: nunca la más barata primero."""
    q = QUE_COMPRAR[lang]; out = ""
    for n, h in q["h"].items():
        usadas, l = set(), []
        for j, nj in q["j"].items():
            op = dict(tres({"nivel": n, "juego": j, "marca": ""}))
            p = next(op[k] for k in ("encaja", "capricho", "facil") if k in op and op[k]["id"] not in usadas)
            usadas.add(p["id"]); l.append((nj, p))
        l.sort(key=lambda x: -x[1]["precio"])
        out += f'<div class="in qc"><h2>{h}</h2><div class="tres">{"".join(tarjeta_tres(nj, p, lang, cur, "comprar") for nj, p in l)}</div></div>'
    return out

def p_guia(g, lang):
    t = T[lang]; cur = ruta(lang, "guia", g["slug"][lang])
    figs = "".join(f'<figure>{dibujo(f, g["balance"], FORMA[lang][f], lang)}<figcaption>{FORMA[lang][f]}</figcaption></figure>' for f in g["formas"])
    bloques = "".join(f"<h2>{h}</h2><p>{enlaza(x, lang, cur)}</p>" for h, x in g["bloques"][lang])
    despues = "".join(f"<h2>{h}</h2><p>{enlaza(x, lang, cur)}</p>" for h, x in g.get("despues", {}).get(lang, []))
    regs = f'</div>\n{bloque_regalos(g, lang, cur)}\n<div class="in art">' if g.get("tramos") else ""
    ests = f'</div>\n{bloque_estrellas(g, lang, cur)}\n<div class="in art">' if g.get("estrellas") else ""
    if g.get("comprar"): ests = f'</div>\n{bloque_comprar(lang, cur)}\n<div class="in art">'
    links = "".join(f'<a href="{u}">{escape(n)}</a>' for u, n in (enlace_guia(e, lang, cur) for e in g["enlaces"]))
    pdf = g.get("pdf", {}).get(lang)   # versión en PDF para descargar o mandar por WhatsApp (solo en el idioma que la tenga)
    pdf = f'<div class="links"><a href="{rel(cur, pdf["archivo"])}" download>{escape(pdf["t"])}</a></div>' if pdf else ""
    cuerpo = f"""<div class="band"><div class="in art">
<a class="back" href="{rel(cur, ruta(lang, 'guias'))}">{t['volver_guias']}</a>
<h1>{g['titulo'][lang]}</h1><p class="lead2">{g['intro'][lang]}</p>{pdf}{ests}
{f'<div class="shp">{figs}</div>' if figs else ''}{bloques}{regs}{despues}
<div class="links">{links}</div>
</div></div>"""
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": g["titulo"][lang], "inLanguage": lang,
          "author": {"@type": "Person", "name": "Luis González"}, "publisher": {"@type": "Organization", "name": "Bola Pádel"}}
    return cur, pagina(lang, "guia", g["slug"][lang], cur, f'{g["titulo"][lang]} · PalaReview', g["intro"][lang], cuerpo, nav_key="guias", jsonld=ld, alt=("guia", g["slug"]))

def p_about(lang):
    t = T[lang]; cur = ruta(lang, "about")
    cuerpo = bloque_about(lang, cur, "h1").replace('class="band line"', 'class="band"', 1)
    return cur, pagina(lang, "about", None, cur, t["about_t"], t["about_d"], cuerpo)

# ------------------------------------------------- chollo del día y rebajas de hoy
# Luis (4/12, tras ver cómo vende la cuenta que más vende en PadelPROShop): «lo que tienen ellos es lo que quiero».
# Cada día, una de las 7 palas con más ahorro con BOLAPADEL (sobre el PVP), rotando por días; debajo, el resto de rebajas.
# js/chollo.js hace lo mismo con los precios de hoy y la fecha de Madrid; aquí solo va la versión de la construcción.
POOL_CHOLLO = 7

def ahorro(p):
    return round(p["pvp"] - p["precio"], 2) if p["pvp"] else 0

def rebajadas():
    return sorted([p for p in PALAS if p["hay"] and p["pvp"] and p.get("handle")], key=lambda p: (-ahorro(p), -p["pvp"]))

def dia_n(fecha):
    """Días desde el 1/1/1970: lo mismo que Date.UTC(…)/864e5 en js/chollo.js."""
    return datetime.date.fromisoformat(fecha).toordinal() - 719163

def fecha_txt(fecha, lang):
    d = datetime.date.fromisoformat(fecha)
    return T[lang]["fecha"].format(d=d.day, m=T[lang]["meses"][d.month - 1])

def bloque_chollo(p, lang, cur, fecha):
    t = T[lang]; url = rel(cur, ruta(lang, "pala", p["slug"]))
    pct = round(100 * (1 - p["precio"] / p["pvp"]))
    return f"""<section class="cho" id="chollo" aria-labelledby="cho-n">
<a class="chf" data-k="fl" href="{url}" tabindex="-1" aria-hidden="true">{img_pala(p, lang, cur, True, "foto") or dibujo(p["forma"], p["balance_mm"], p["name"], lang)}</a>
<div class="chi">
<p class="kick" data-k="kick">{t['cho_k'].format(fecha_txt(fecha, lang))}</p>
<div><p class="br" data-k="br">{escape(p['marca'])}</p><h2 id="cho-n"><a data-k="nm" href="{url}">{escape(p['modelo'])}</a></h2>
<p class="mt" data-k="mt">{FORMA[lang][p['forma']]} · {peso_txt(p)} · {escape(tr(p['estilo'], lang))}{mat_mt(p, lang)}</p></div>
<div data-k="pz"><p class="ahg">{t['cho_ah'].format(f'<b>{eur(ahorro(p), lang)}</b>')}</p>
<dl class="chp"><div><dt>{t['cho_pvp']}</dt><dd><s>{eur(p['pvp'], lang)}</s></dd></div><div><dt>{t['cho_tienda']}</dt><dd>{eur(p['venta'], lang)}</dd></div>
<div class="fin"><dt>{t['cho_cod']}</dt><dd><span class="pr big">{eur(p['precio'], lang)}</span> <span class="pct">{t['pct'].format(pct)}</span></dd></div></dl></div>
<p class="si" data-k="si"{'' if p['si'] else ' hidden'}>{escape(tr(p['si'], lang)) if p['si'] else ''}</p>
<div class="chb"><a class="buy" data-k="buy" href="{escape(compra(p, lang, 'chollo'))}" target="_blank" rel="sponsored noopener">{t['ver']}</a>
<a class="ghost" data-k="fi" href="{url}">{t['cho_ficha']}</a></div>
<p class="aff">{t['aff']} <a href="{rel(cur, ruta(lang, 'codigo'))}">{t['cho_como']}</a></p>
<p class="pn" data-k="pn">{t['precio_nota']} {t['cho_exp']}</p>
</div></section>"""

def p_chollo(lang):
    t = T[lang]; cur = ruta(lang, "chollo")
    fecha = PRECIOS.get("fecha") or datetime.date.today().isoformat()
    reb = rebajadas()
    if reb:
        pool = reb[:POOL_CHOLLO]; cho = pool[dia_n(fecha) % len(pool)]
        caja = bloque_chollo(cho, lang, cur, fecha)
    else:
        cho = None; caja = f'<section class="cho" id="chollo"><p class="ahg">{t["cho_ninguna"]}</p></section>'
    resto = [p for p in reb if p is not cho]
    def item(p):
        si = f' data-si="{escape(tr(p["si"], lang))}"' if p["si"] else ""
        oculto = p is cho or resto.index(p) >= POR_TANDA
        return (f'<div class="rg ofe" data-h="{escape(p["handle"])}"{si}{" data-cho" if p is cho else ""}{" hidden" if oculto else ""}>'
                f'<p class="para" data-k="ah">{t["reb_ah"].format(eur(ahorro(p), lang))}</p>{tarjeta(p, lang, cur, "chollo")}</div>')
    items = "".join(item(p) for p in reb)
    txt = {k: t[k] for k in ("cho_k", "meses", "fecha", "cho_ah", "cho_pvp", "cho_tienda", "cho_cod", "pct", "cho_viejo", "cho_ninguna", "reb_ah", "reb_sub",
                             "precio_nota", "hora_hoy", "hora_dia", "cho_exp")}
    cuerpo = f"""<div class="band"><div class="in">
<h1>{t['cho_h']}</h1><p class="sub">{t['cho_lead']}</p>
{caja}
<h2 class="ofh">{t['reb_h']}</h2><p class="sub" id="ofcuenta">{t['reb_sub'].format(len(resto))}</p>
<div class="grid ofg" id="ofertas">{items}</div>
<p class="masp"><button type="button" class="ghost" id="masof"{'' if len(resto) > POR_TANDA else ' hidden'}>{t['reb_mas']}</button></p>
<p class="note">{t['aff']}</p>
</div></div>
<script type="application/json" id="ch-txt">{json.dumps(txt, ensure_ascii=False).replace("</", "<\\/")}</script>"""
    return cur, pagina(lang, "chollo", None, cur, t["cho_t"], t["cho_d"], cuerpo, scripts=("chollo.js",))

def p_codigo(lang):
    t = T[lang]; cur = ruta(lang, "codigo")
    secs = "".join(f"<h2>{h}</h2>" + "".join(f"<p>{x}</p>" for x in ps) + (f'<ol class="pasos">{"".join(f"<li>{x}</li>" for x in pasos)}</ol>' if pasos else "")
                   for h, ps, pasos in t["cod_secs"])
    links = (f'<a href="{rel(cur, ruta(lang, "chollo"))}">{t["cho_h"]}</a><a href="{rel(cur, ruta(lang, "home"))}#buscador">{t["nav"][0][1]}</a>'
             f'<a href="{rel(cur, ruta(lang, "palas"))}">{t["ver_todas"]}</a>')
    cuerpo = f"""<div class="band"><div class="in art">
<h1>{t['cod_h']}</h1><p class="lead2">{t['cod_lead']}</p>
<p class="codg">{cod_btn(lang)}</p>
{secs}
<div class="links">{links}</div>
</div></div>"""
    return cur, pagina(lang, "codigo", None, cur, t["cod_t"], t["cod_d"], cuerpo)

def p_legal(key, lang):
    t = T[lang]; cur = ruta(lang, key); c = legales.CONTENT[lang][key]()
    toc = "".join(f'<a href="#{i}">{ti}</a>' for i, ti, _ in c["sections"])
    body = c["short"] + "".join(legales.sec(i, ti, b) for i, ti, b in c["sections"])
    trans = f'<p class="upd">{t["trans"]}</p>' if t["trans"] else ""
    cuerpo = f"""<div class="phead band"><div class="in">
<h1>{c['title']}</h1><p class="lead">{c['lead']}</p><p class="upd">{t['upd'].format(legales.FECHA[lang])}</p>{trans}
</div></div>
<div class="band"><div class="in doc">
<nav class="toc" aria-label="{t['toc']}"><b>{t['toc']}</b>{toc}</nav>
<div class="body">{body}</div>
</div></div>"""
    return cur, pagina(lang, key, None, cur, f"{c['title']} · PalaReview", c["desc"], cuerpo)

def p_404():
    t = T["es"]; te = T["en"]; cur = ""
    cuerpo = f"""<div class="band"><div class="in art">
<h1>{t['no_h']}</h1><p class="lead2">{t['no_p']}</p>
<div class="links"><a href="/#buscador">{t['nav'][0][1]}</a><a href="/palas/">{t['ver_todas']}</a></div>
<h2 lang="en">{te['no_h']}</h2><p lang="en">{te['no_p']}</p>
<div class="links" lang="en"><a href="/en/#buscador">{te['nav'][0][1]}</a><a href="/en/rackets/">{te['ver_todas']}</a></div>
</div></div>"""
    html = pagina("es", "home", None, cur, t["no_t"], t["no_p"], cuerpo)
    # GitHub Pages sirve 404.html en cualquier ruta: rutas absolutas para que los recursos carguen siempre
    html = re.sub(r'(href|src|srcset)="(?!https?:|/|#)(?:\./)?', r'\1="/', html)
    html = html.replace('<meta name="robots" content="noindex">\n', '').replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1)
    return "404.html", html


# ------------------------------------------------------- buscador de regalos
# Luis, 11/12, al ver el recomendador de regalos de PadelPROShop: «Haz el 1 y el 2 tal y como acabas de decirme».
# Cuatro preguntas: para quién, qué le regalas, cuánto juega y cuánto te quieres gastar. Al final, todas las palas que encajan (Luis, 12/12),
# primero las de jugador y después de más valor a menos.
# Lo que no es una pala (ropa, paleteros, palas junior) va a su sección de PadelPROShop con BOLAPADEL ya puesto, todo el año.
# «Sorpréndeme»: las palas de los jugadores. Todo en js/regalo.js; aquí, los textos y los datos.
JUGADORAS = {"Andrea Ustero", "Aranzazu Osoro", "Ari Sánchez", "Bea Caldera", "Bea González", "Carmen Goenaga", "Delfi Brea", "Gemma Triay",
             "Marina Guinart", "Marta Ortega", "Sofía Araújo", "Tamara Icardo", "Vero Virseda"}

def de_ella(p):
    """Pala de mujer según su nombre en la tienda (W, Woman, Women) o la jugadora que la lleva."""
    return bool(re.search(r"\b(w|woman|women|lady)\b", p["name"], re.I)) or p.get("jugador") in JUGADORAS

# Secciones fijas de PadelPROShop (colecciones sacadas de /collections.json el 12/12/2026), no la página de Navidad:
# el buscador de regalos se queda todo el año (Luis, 12/12: «cuando pase los reyes magos debe seguir ese apartado»).
SECCIONES = {
    "peque": [("palas-padel-junior", "Palas junior", "Junior rackets"), ("ropa-padel-ninos", "Ropa de niño", "Kids' clothing"), ("zapatillas-padel-ninos", "Zapatillas de niño", "Kids' shoes")],
    "ropa-el": [("ropa-padel-hombre", "Ropa de hombre", "Men's clothing"), ("zapatillas-padel-hombre", "Zapatillas de hombre", "Men's shoes")],
    "ropa-ella": [("ropa-padel-mujer", "Ropa de mujer", "Women's clothing"), ("zapatillas-padel-mujer", "Zapatillas de mujer", "Women's shoes")],
    "acc": [("paleteros-padel", "Paleteros", "Racket bags"), ("mochilas-de-padel", "Mochilas", "Backpacks"), ("accesorios-padel", "Accesorios", "Accessories")],
}

def tienda_regalo(lang, k):
    """Botones a las secciones de la tienda, con BOLAPADEL ya puesto."""
    pre = "/en" if lang == "en" else ""
    return [{"t": es if lang == "es" else en,
             "u": f"https://padelproshop.com/discount/BOLAPADEL?redirect={quote(f'{pre}/collections/{h}', safe='')}"
                  f"&utm_source=palareview&utm_medium=web&utm_campaign=regalo&utm_content={h}"} for h, es, en in SECCIONES[k]]

RG = {
 "es": dict(
    t="Pala de pádel para regalar: acierta en 4 preguntas",
    d="¿Regalas una pala y no sabes cuál? Contesta cuatro preguntas y te enseño las que encajan: para él, para ella y según lo que te quieras gastar.",
    h="¿Qué le regalo?", lead="No hace falta que sepas de palas. Contéstame cuatro cosas y te enseño las que encajan.",
    paso="Pregunta {} de 4", atras="Atrás", otra="Empezar otra vez",
    qs=[("para", "¿Para quién es?", [("el", "Para él", "Tu pareja, tu padre, un amigo…"), ("ella", "Para ella", "Tu pareja, tu madre, una amiga…"), ("peque", "Para un peque", "Primeras palas y equipación")]),
        ("que", "¿Qué le regalas?", [("pala", "Una pala", "Elegida para su juego"), ("ropa", "Ropa o zapatillas", "Camisetas, sudaderas, zapatillas…"), ("acc", "Un paletero o un accesorio", "Detalles que no fallan"), ("sorpresa", "Sorpréndeme", "Las palas de los mejores")]),
        ("nivel", "¿Cuánto juega?", [("empiezo", "Está empezando", "O juega de vez en cuando"), ("intermedio", "Una o dos veces por semana", "Ya tiene su grupo"), ("avanzado", "Tres o más, o compite", "Torneos o ligas"), ("nose", "No lo sé", "Te enseño palas que valen para casi todos")]),
        ("gasto", "¿Cuánto te quieres gastar?", [("100", "Hasta 100 €", "Con BOLAPADEL ya aplicado"), ("200", "De 100 a 200 €", "Donde hay más donde elegir"), ("mas", "Más de 200 €", "Gama alta"), ("igual", "Me da igual", "Te enseño las mejores")])],
    res_h="Estas le van a encajar", res_sor="Las palas de los mejores", res_n="{} palas.", res_1="1 pala.",  # sin explicar el orden (Luis, 12/12: «quita esto por dios!!»)
    res_vacio="No me queda ninguna más con esas respuestas.", res_aviso="Con ese presupuesto no tengo ninguna que encaje del todo. Te enseño las que más se acercan.",
    porque={"empiezo": "Cómodas y fáciles de manejar para quien empieza.", "intermedio": "Pensadas para quien ya juega con su grupo cada semana.", "avanzado": "Para quien juega mucho o compite.", "nose": "Equilibradas: valen para casi cualquier nivel."},
    tienda_h={"peque": "Para un peque, mejor en PadelPROShop", "ropa": "La ropa y las zapatillas, en PadelPROShop", "acc": "Paleteros y accesorios, en PadelPROShop"},
    tienda_x={"peque": "En PalaReview solo tengo palas de adulto. Te llevo a lo que tiene PadelPROShop para niños, con mi código BOLAPADEL ya puesto: un 10 % menos.",
              "ropa": "Aquí solo comparo palas. Te llevo a la ropa y las zapatillas de PadelPROShop, con mi código BOLAPADEL ya puesto: un 10 % menos.",
              "acc": "Aquí solo comparo palas. Te llevo a los paleteros, mochilas y accesorios de PadelPROShop, con mi código BOLAPADEL ya puesto: un 10 % menos."},
    tienda_b="Ir a PadelPROShop", o_pala="¿Al final mejor una pala?", devolver="Si no acierta, PadelPROShop te deja devolverla en 30 días.",
    home="¿Es para regalar? Prueba el buscador de regalos →"),
 "en": dict(
    t="Which racket should I give? Gift finder · PalaReview",
    d="Four questions and I'll show you the rackets you can give: for him, for her or for a kid, depending on how much they play and how much you want to spend.",
    h="What should I give?", lead="You don't need to know about rackets. Answer four questions and I'll show you the ones that fit.",
    paso="Question {} of 4", atras="Back", otra="Start again",
    qs=[("para", "Who is it for?", [("el", "For him", "Your partner, your dad, a friend…"), ("ella", "For her", "Your partner, your mum, a friend…"), ("peque", "For a kid", "First rackets and kit")]),
        ("que", "What are you giving?", [("pala", "A racket", "Chosen for their game"), ("ropa", "Clothes or shoes", "Shirts, hoodies, shoes…"), ("acc", "A bag or an accessory", "Small things that always work"), ("sorpresa", "Surprise me", "The rackets of the best")]),
        ("nivel", "How much do they play?", [("empiezo", "They're starting out", "Or play now and then"), ("intermedio", "Once or twice a week", "They have their group"), ("avanzado", "Three times or more, or compete", "Tournaments or leagues"), ("nose", "I don't know", "I'll show you rackets that suit almost anyone")]),
        ("gasto", "How much do you want to spend?", [("100", "Up to €100", "With BOLAPADEL already applied"), ("200", "€100 to €200", "The widest choice"), ("mas", "Over €200", "High end"), ("igual", "I don't mind", "I'll show you the best")])],
    res_h="These will suit them", res_sor="The rackets of the best", res_n="{} rackets.", res_1="1 racket.",
    res_vacio="There are no more with those answers.", res_aviso="I don't have one that fully fits that budget. Here are the closest.",
    porque={"empiezo": "Comfortable and easy to handle for a beginner.", "intermedio": "Made for someone who plays with their group every week.", "avanzado": "For someone who plays a lot or competes.", "nose": "Balanced: they suit almost any level."},
    tienda_h={"peque": "For a kid, PadelPROShop is the place", "ropa": "Clothes and shoes, at PadelPROShop", "acc": "Bags and accessories, at PadelPROShop"},
    tienda_x={"peque": "PalaReview only has adult rackets. I'll take you to PadelPROShop's kids' section, with my code BOLAPADEL already applied: 10% off.",
              "ropa": "Here I only compare rackets. I'll take you to PadelPROShop's clothes and shoes, with my code BOLAPADEL already applied: 10% off.",
              "acc": "Here I only compare rackets. I'll take you to PadelPROShop's bags, backpacks and accessories, with my code BOLAPADEL already applied: 10% off."},
    tienda_b="Go to PadelPROShop", o_pala="A racket after all?", devolver="If it's not right, PadelPROShop lets you return it within 30 days.",
    home="Buying a gift? Try the gift finder →"),
}

def p_regalo(lang):
    t = T[lang]; r = RG[lang]; cur = ruta(lang, "regalo")
    pasos = "".join(
        f'<section class="rgq" data-q="{k}"{"" if i == 0 else " hidden"}><p class="rgp">{r["paso"].format(i + 1)}</p><span class="rgb" style="--p:{(i + 1) * 25}%"></span>'
        f'<h2>{q}</h2><div class="rgo">'
        + "".join(f'<button type="button" data-v="{v}"><b>{n}</b><span>{x}</span></button>' for v, n, x in ops)
        + f'</div>{"" if i == 0 else f"<button type=\"button\" class=\"rgat\">← {r['atras']}</button>"}</section>'
        for i, (k, q, ops) in enumerate(r["qs"]))
    tiendas = {k: tienda_regalo(lang, k) for k in SECCIONES}
    txt = {k: r[k] for k in ("res_h", "res_sor", "res_n", "res_1", "res_vacio", "res_aviso", "porque", "tienda_h", "tienda_x", "o_pala", "otra", "devolver")}
    txt["tiendas"] = tiendas; txt["aff"] = t["aff"]
    def extra(d):
        for q in d["palas"]: q["ella"] = de_ella(BY_ID[q["id"]])
    cuerpo = f"""<div class="band"><div class="in rgw">
<h1>{r['h']}</h1><p class="sub">{r['lead']}</p>
<div class="rgc" id="regalo">{pasos}
<section class="rgr" id="rgfin" hidden aria-live="polite"></section>
</div>
<p class="note rgdev">{r['devolver']}</p>
</div></div>
<script type="application/json" id="rg-txt">{json.dumps(txt, ensure_ascii=False).replace("</", "<\\/")}</script>
{datos_js(lang, cur, extra)}"""
    return cur, pagina(lang, "regalo", None, cur, r["t"], r["d"], cuerpo, nav_key="regalo", scripts=("regalo.js",))

# ------------------------------------------------------------------- construir
def con_version(html):
    """Añade ?v=<huella> a cada CSS y JS propio: si el archivo cambia, cambia la dirección y el navegador
    no mezcla la página nueva con los estilos viejos que tenía guardados (Luis, 21/12, en su iPhone)."""
    def v(m):
        x = RAIZ / m.group(2)
        return f'{m.group(1)}{m.group(2)}?v={hashlib.md5(x.read_bytes()).hexdigest()[:8]}"' if x.exists() else m.group(0)
    return re.sub(r'((?:href|src)="(?:\.\./|\./|/)*)((?:css|js)/[a-z]+\.(?:css|js))"', v, html)

def construir():
    for n in SALIDA:
        x = RAIZ / n
        if x.is_dir(): shutil.rmtree(x)
        elif x.exists(): x.unlink()
    paginas = []
    for lang in LANGS:
        paginas += [p_home(lang), p_palas(lang), p_comparar(lang), p_rankings(lang), p_guias(lang), p_about(lang), p_chollo(lang), p_codigo(lang), p_regalo(lang)]
        paginas += [p_pala(p, lang) for p in PALAS]
        paginas += [p_ranking(r, lang) for r in RANKINGS]
        paginas += [p_guia(g, lang) for g in GUIAS]
        paginas += [p_legal(k, lang) for k in ("aviso", "priv", "cook")]
    paginas = [(cur, con_version(html)) for cur, html in paginas]
    for cur, html in paginas:
        dest = RAIZ / cur / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html, encoding="utf-8")
    # buscador por nombre de la cabecera (Luis, 21/12): un índice ligero por idioma, que js/buscar.js lee al abrirlo
    for lang in LANGS:
        idx = [{"n": p["name"], "m": p["marca"], "j": p.get("jugador") or "", "u": ruta(lang, "pala", p["slug"]),
                "f": foto(p, "") or "", "p": p["prio"], "s": 1 if p["hay"] else 0} for p in PALAS]
        (RAIZ / f"datos/buscar-{lang}.json").write_text(json.dumps(idx, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    nombre, html = p_404()
    (RAIZ / nombre).write_text(con_version(html), encoding="utf-8")
    # «Quiénes somos» pasó a «Quién soy» (Luis, 1/12: trabaja solo): la dirección vieja lleva a la nueva
    nueva = DOMINIO + "/" + ruta("es", "about")
    (RAIZ / "quienes-somos").mkdir(exist_ok=True)
    (RAIZ / "quienes-somos" / "index.html").write_text(
        f'<!DOCTYPE html>\n<html lang="es"><head><meta charset="utf-8"><title>Quién soy · PalaReview</title>'
        f'<meta name="robots" content="noindex"><link rel="canonical" href="{nueva}">'
        f'<meta http-equiv="refresh" content="0; url={nueva}"></head>'
        f'<body><p><a href="{nueva}">Quién soy</a></p></body></html>\n', encoding="utf-8")
    # sitemap con las dos versiones de cada página
    pares = {}
    for cur, html in paginas:
        m = re.search(r'hreflang="es" href="([^"]+)".*?hreflang="en" href="([^"]+)"', html, re.S)
        pares[DOMINIO + "/" + cur] = m.groups()
    urls = "".join(f'<url><loc>{loc}</loc><xhtml:link rel="alternate" hreflang="es" href="{es}"/><xhtml:link rel="alternate" hreflang="en" href="{en}"/><xhtml:link rel="alternate" hreflang="x-default" href="{es}"/></url>\n'
                   for loc, (es, en) in pares.items())
    (RAIZ / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                                      'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + "</urlset>\n", encoding="utf-8")
    (RAIZ / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {DOMINIO}/sitemap.xml\n", encoding="utf-8")
    (RAIZ / ".nojekyll").write_text("", encoding="utf-8")
    print(f"{len(paginas) + 1} páginas · {len(PALAS)} palas · {'LANZADA' if LANZADA else 'noindex (sin lanzar)'}")
    return paginas

def _idx(m):
    pre, path, h = m.group(1), m.group(2), m.group(3) or ""
    if not pre and not path:
        return m.group(0)          # enlaces solo con #ancla
    return f'href="{pre}{path}index.html{h}"'

def vista_previa(dest):
    """Copia la web con enlaces a .../index.html, para verla fuera de GitHub Pages (p. ej. en un artefacto)."""
    dest = pathlib.Path(dest)
    if dest.exists(): shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for n in SALIDA + ["css", "js", "fonts", "img", "favicon.svg"]:
        x = RAIZ / n
        if x.is_dir(): shutil.copytree(x, dest / n)
        elif x.exists(): shutil.copy2(x, dest / n)
    for f in dest.rglob("*.html"):
        s = f.read_text(encoding="utf-8")
        s = re.sub(r'href="(\./|(?:\.\./)*)((?:[a-z0-9-]+/)*)(#[a-z0-9-]*)?"', _idx, s)
        s = re.sub(r'"url": "((?:\.\./)*(?:[a-z0-9-]+/)*)"', lambda m: f'"url": "{m.group(1)}index.html"', s)
        f.write_text(s, encoding="utf-8")
    print("vista previa en", dest)

if __name__ == "__main__":
    construir()
    if "--vista-previa" in sys.argv:
        vista_previa(sys.argv[sys.argv.index("--vista-previa") + 1])
