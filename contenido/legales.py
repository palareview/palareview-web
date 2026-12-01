"""Textos legales de PalaReview (ES + EN). Los usa construir.py.
Si cambia lo que hace la web (cookies, analítica, formularios...), cambiar estos textos y FECHA antes de publicar."""
FECHA = {"es": "1 de diciembre de 2026", "en": "1 December 2026"}

PAGES = {
    "aviso":  {"es": "aviso-legal",  "en": "legal-notice"},
    "priv":   {"es": "privacidad",   "en": "privacy-policy"},
    "cook":   {"es": "cookies",      "en": "cookie-policy"},
}
NAV = {"es": [("aviso", "Aviso legal"), ("priv", "Privacidad"), ("cook", "Cookies")],
       "en": [("aviso", "Legal notice"), ("priv", "Privacy"), ("cook", "Cookies")]}

def P(k, label):  # hueco por rellenar
    return f'<mark class="pend" data-k="{k}">{label}</mark>'

H = {
 "es": {"nif": "15436152R", "dom": "Estepona (Málaga), España", "mail": '<a href="mailto:contacto@palareview.com">contacto@palareview.com</a>'},
 "en": {"nif": "15436152R", "dom": "Estepona (Málaga), Spain", "mail": '<a href="mailto:contacto@palareview.com">contacto@palareview.com</a>'},
}

CHECK = ('<svg viewBox="0 0 26 26" aria-hidden="true"><path d="M3.5 12.5L9.5 20L19 7.5" fill="none" stroke="var(--link)" '
         'stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/><circle cx="21" cy="5.5" r="4" fill="#e3f04a" '
         'stroke="#17220a" stroke-width="1.4"/></svg>')

def short(title, items):
    lis = "".join(f"<li>{CHECK}<span>{i}</span></li>" for i in items)
    return f'<section class="short" aria-labelledby="corto"><h2 id="corto">{title}</h2><ul>{lis}</ul></section>'

def data(rows):
    return '<dl class="data">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows) + "</dl>"

def sec(id_, title, body):
    return f'<section id="{id_}"><h2>{title}</h2>{body}</section>'

def link(lang, key, text):
    return f'<a href="../{PAGES[key][lang]}/">{text}</a>'

# ---------------------------------------------------------------- contenido ES
def es_aviso():
    h = H["es"]
    s = [
     ("titular", "Quién está detrás",
      "<p>Estos son los datos que pide el artículo 10 de la Ley 34/2002, de servicios de la sociedad de la información y de comercio electrónico (LSSI-CE).</p>"
      + data([("Titular", "Luis González Sánchez"), ("NIF", h["nif"]), ("Domicilio", h["dom"]), ("Correo", h["mail"]), ("Web", "palareview.com")])
      + '<p>PalaReview es un proyecto de <a href="https://bolapadel.es">Bola Pádel</a>.</p>'),
     ("que-es", "Qué es PalaReview",
      "<p>Un buscador y comparador de palas de pádel. Reunimos los datos oficiales de cada pala y los explicamos con palabras normales, para que elijas la que va con tu juego.</p>"
      "<p>PalaReview no vende palas ni cobra por usar la web. Para comprar, te mandamos a la tienda.</p>"
      "<p>Al usar la web aceptas este aviso legal.</p>"),
     ("afiliacion", "Enlaces de afiliado",
      "<p>Los botones de compra son enlaces de afiliado. Llevan a PadelPROShop con el código de descuento BOLAPADEL ya aplicado.</p>"
      "<p>Si compras desde ellos, PadelPROShop paga una comisión al titular de PalaReview. Así se mantiene la web.</p>"
      "<p>A ti no te cuesta más. Al revés: el código te da un 10 % de descuento, en las condiciones que marque la tienda. Lo avisamos junto a cada botón de compra.</p>"
      "<p>La comisión no decide lo que contamos de cada pala.</p>"
      "<p>El pedido lo haces en PadelPROShop, con sus precios, sus condiciones de venta y su política de privacidad. PalaReview no interviene en el pago, el envío, la garantía ni las devoluciones. Para todo eso, habla con la tienda.</p>"),
     ("datos", "Datos de las palas y precios",
      "<p>Peso, balance, forma y materiales salen de la web de cada marca y de las tiendas. Los revisamos, pero pueden tener errores o cambiar sin aviso. Si las fuentes no coinciden, lo decimos en la ficha.</p>"
      "<p>Los precios son los de PadelPROShop y los comprobamos cada 15 minutos. Si no hemos podido comprobarlos, no los enseñamos. Aun así, pueden cambiar: el que cuenta es el que ves en la tienda al comprar.</p>"
      "<p>Lo que escribimos de cada pala es una orientación. La elección es tuya.</p>"
      f"<p>¿Has visto un dato mal? Escríbenos a {h['mail']} y lo revisamos.</p>"),
     ("propiedad", "Propiedad intelectual",
      "<p>El nombre y el logo de PalaReview, el diseño de la web, los textos y los dibujos de las palas son del titular. No puedes copiarlos ni usarlos en otra web o con fines comerciales sin permiso. Citar un fragmento corto con un enlace a la página, sí.</p>"
      "<p>Los nombres de marcas y modelos, y sus logos, son de sus dueños. Aquí solo sirven para identificar cada pala.</p>"),
     ("enlaces", "Enlaces a otras webs",
      "<p>Enlazamos a tiendas, a marcas y a bolapadel.es. No controlamos lo que hay en otras webs ni respondemos de ello. Si un enlace te lleva a algo que no debería estar ahí, avísanos y lo quitamos.</p>"),
     ("responsabilidad", "Responsabilidad",
      "<p>Cuidamos que la web funcione y que la información sea correcta. Aun así, no podemos garantizar que nunca falle ni que no haya errores.</p>"
      "<p>Dentro de lo que permite la ley, el titular no responde de los daños que vengan de usar la información de la web, de los cambios de precio o de condiciones en las tiendas, ni de las compras hechas fuera de PalaReview.</p>"
      "<p>Podemos cambiar la web y este aviso cuando haga falta. Vale la versión publicada aquí, con su fecha.</p>"),
     ("tus-datos", "Tus datos y las cookies",
      f"<p>Cómo tratamos tus datos, en la {link('es','priv','política de privacidad')}. Y por qué no ves ningún aviso de cookies, en la {link('es','cook','política de cookies')}.</p>"),
     ("ley", "Ley aplicable",
      "<p>Este aviso se rige por la ley española. Si hubiera un conflicto, lo resolverán los juzgados que correspondan según la ley. Si eres consumidor, los de tu domicilio.</p>"),
    ]
    return dict(
        title="Aviso legal", lead="Quién está detrás de PalaReview y las reglas de juego de la web.",
        desc="Aviso legal de PalaReview: titular, enlaces de afiliado, datos de las palas y condiciones de uso.",
        short=short("En corto", [
            "PalaReview es un buscador y comparador de palas. No vende nada.",
            "Los botones de compra llevan a PadelPROShop con el código BOLAPADEL. Si compras, la tienda nos paga una comisión. A ti no te cuesta más.",
            "Los datos de cada pala son los oficiales de marcas y tiendas. El texto es nuestro.",
            "La compra, el pago y el envío son cosa de la tienda."]),
        sections=s)

def es_priv():
    h = H["es"]
    gh = '<a href="https://docs.github.com/es/site-policy/privacy-policies/github-general-privacy-statement">declaración de privacidad de GitHub</a>'
    s = [
     ("responsable", "Quién trata tus datos",
      data([("Responsable", "Luis González Sánchez"), ("NIF", h["nif"]), ("Domicilio", h["dom"]), ("Correo", h["mail"])])
      + f"<p>Para cualquier cosa sobre tus datos, escribe a {h['mail']}.</p>"),
     ("datos", "Qué datos tratamos y para qué",
      "<h3>Si nos escribes</h3>"
      "<p>Tratamos tu dirección de correo, tu nombre si lo pones y lo que nos cuentes.</p>"
      "<ul><li><b>Para qué:</b> contestarte y atender lo que nos pidas.</li>"
      "<li><b>Base legal:</b> nuestro interés legítimo en responder a quien nos escribe (artículo 6.1.f del RGPD).</li>"
      "<li><b>Cuánto tiempo:</b> lo necesario para resolver lo que nos plantees. Después lo borramos, salvo que una ley nos obligue a guardarlo.</li></ul>"
      "<h3>Cuando visitas la web</h3>"
      "<p>La web está alojada en GitHub Pages, un servicio de GitHub. Cuando entras, su servidor registra tu dirección IP por seguridad, tengas o no cuenta en GitHub. Nosotros no tenemos acceso a esos registros.</p>"
      "<ul><li><b>Para qué:</b> proteger la web y que funcione.</li>"
      "<li><b>Base legal:</b> el interés legítimo en mantener la web segura (artículo 6.1.f del RGPD).</li>"
      f"<li><b>Cuánto tiempo:</b> lo marca GitHub en su {gh}.</li></ul>"
      "<h3>Cómo contamos las visitas</h3>"
      "<p>Usamos Umami, un contador de visitas que no usa cookies ni guarda nada en tu navegador. Cuando abres una página, o pulsas «Comprar en PadelPROShop», a Umami le llega qué página es, desde qué web llegas, tu navegador, tu sistema, el tipo de dispositivo, el idioma y el tamaño de pantalla. Con tu dirección IP saca el país y la zona aproximada, y calcula un identificador que cambia cada mes. La IP no se guarda. No sabemos quién eres ni te seguimos por otras webs.</p>"
      "<ul><li><b>Para qué:</b> saber cuánta gente usa la web, qué páginas y palas interesan y cuántos van a la tienda.</li>"
      "<li><b>Base legal:</b> nuestro interés legítimo en saber cómo se usa la web para mejorarla (artículo 6.1.f del RGPD).</li>"
      "<li><b>Cuánto tiempo:</b> 6 meses. Después se borra.</li>"
      "<li><b>Si no quieres que te contemos:</b> activa «No rastrear» (Do Not Track) en tu navegador y Umami no registrará tus visitas.</li></ul>"
      "<h3>Si usas el buscador</h3>"
      f"<p>Tus respuestas (nivel, juego y peso) se guardan en tu propio navegador para que no tengas que repetirlas. No nos llegan. Lo contamos en la {link('es','cook','política de cookies')}.</p>"
      "<h3>Lo que no hacemos</h3>"
      "<p>No hay registro, formularios, newsletter, publicidad ni botones de redes que rastreen. Las fuentes de letra se sirven desde nuestra web, sin pasar por Google.</p>"),
     ("terceros", "Quién más interviene",
      '<table class="tbl"><thead><tr><th scope="col">Quién</th><th scope="col">Qué hace</th></tr></thead><tbody>'
      "<tr><td>GitHub, Inc.</td><td>Aloja la web.</td></tr>"
      "<tr><td>IONOS</td><td>Da el servicio de correo de palareview.com. Recibe los correos que nos mandas.</td></tr>"
      "<tr><td>Umami Software, Inc.</td><td>Cuenta las visitas, sin cookies.</td></tr>"
      "</tbody></table>"
      "<p>GitHub está en Estados Unidos y está adherida al Marco de Privacidad de Datos UE-EE. UU. Por eso la Comisión Europea considera que protege tus datos de forma adecuada.</p>"
      "<p>Umami también está en Estados Unidos. Trata los datos de las visitas solo por encargo nuestro, según su acuerdo de tratamiento de datos.</p>"
      "<p>No vendemos ni cedemos tus datos. Solo los daríamos a una autoridad si una ley nos obligara.</p>"),
     ("tienda", "Cuando vas a la tienda",
      "<p>Los botones «Comprar en PadelPROShop» llevan a PadelPROShop. El enlace incluye el código BOLAPADEL y unas etiquetas que le dicen a la tienda que vienes de PalaReview. No llevan ningún dato tuyo.</p>"
      "<p>Desde ese momento estás en la web de PadelPROShop. Qué datos recoge y cómo los usa lo decide la tienda, según su propia política de privacidad y de cookies.</p>"),
     ("derechos", "Tus derechos",
      "<p>Puedes pedirnos cuando quieras:</p>"
      "<ul><li><b>Acceso:</b> saber qué datos tuyos tenemos.</li>"
      "<li><b>Rectificación:</b> corregirlos.</li>"
      "<li><b>Supresión:</b> que los borremos.</li>"
      "<li><b>Oposición y limitación:</b> que dejemos de usarlos, o que solo los usemos para algunas cosas.</li>"
      "<li><b>Portabilidad:</b> recibirlos en un formato que puedas llevarte.</li></ul>"
      f"<p>Escribe a {h['mail']} y dinos qué quieres. Si hace falta comprobar que eres tú, te lo pediremos. Te contestamos en un mes como mucho.</p>"
      '<p>Si crees que no hemos tratado bien tus datos, puedes reclamar ante la Agencia Española de Protección de Datos, en <a href="https://www.aepd.es">aepd.es</a>.</p>'),
     ("cambios", "Seguridad y cambios",
      "<p>La web va siempre por HTTPS: lo que viaja entre tu navegador y la web va cifrado.</p>"
      "<p>Si un día añadimos newsletter o formularios, actualizaremos esta página antes y cambiaremos la fecha de arriba.</p>"),
    ]
    return dict(
        title="Política de privacidad", lead="Qué datos tuyos tratamos, que son pocos, y qué derechos tienes.",
        desc="Política de privacidad de PalaReview: qué datos tratamos, para qué y cómo ejercer tus derechos.",
        short=short("En corto", [
            "No hay registro, formularios ni newsletter.",
            "Contamos las visitas con Umami, sin cookies y sin saber quién eres.",
            "Si nos escribes, usamos tu correo solo para contestarte.",
            "GitHub, que aloja la web, guarda tu dirección IP por seguridad.",
            "No vendemos ni cedemos tus datos.",
            "Cuando pulsas «Comprar en PadelPROShop», pasas a PadelPROShop y rige su política."]),
        sections=s)

def es_cook():
    s = [
     ("que-son", "Qué son las cookies",
      "<p>Son pequeños archivos que una web guarda en tu navegador para recordar cosas: que has iniciado sesión, qué llevas en el carrito o por qué páginas has pasado. Algunas son imprescindibles. Otras sirven para medir visitas o para enseñarte publicidad.</p>"),
     ("palareview", "Qué usa PalaReview",
      '<table class="tbl"><thead><tr><th scope="col">Qué</th><th scope="col">Para qué</th><th scope="col">Cuánto dura</th></tr></thead><tbody>'
      "<tr><td>Cookies</td><td>Ninguna. Ni nuestras ni de otros.</td><td>—</td></tr>"
      "<tr><td>Almacenamiento local del navegador</td><td>Recordar tus respuestas del buscador: nivel, juego y peso.</td><td>Hasta que lo borres</td></tr>"
      "<tr><td>Umami (contador de visitas)</td><td>Contar visitas. No instala cookies ni guarda nada en tu navegador.</td><td>—</td></tr>"
      "</tbody></table>"
      "<p>Las respuestas del buscador las eliges tú y no salen de tu navegador. La Agencia Española de Protección de Datos trata este tipo de preferencias, como elegir el idioma de una web, como técnicas: no necesitan tu permiso.</p>"
      f"<p>Las visitas las contamos con Umami, que no usa cookies ni guarda nada en tu navegador. Te lo explicamos en la {link('es','priv','política de privacidad')}. No usamos publicidad, botones de redes sociales ni vídeos incrustados. Las fuentes de letra están en nuestro servidor, no en Google. Por eso no te sale ningún aviso de cookies.</p>"),
     ("tienda", "Cuando sales a la tienda",
      "<p>Al pulsar «Comprar en PadelPROShop» pasas a PadelPROShop. Esa web usa sus propias cookies, las gestiona ella y te las explica en su aviso. Allí decides tú cuáles aceptas.</p>"),
     ("borrar", "Cómo borrarlo",
      "<p>En los ajustes de privacidad de tu navegador, busca «cookies y datos de sitios» y elimina los de palareview.com. El buscador volverá a empezar de cero.</p>"),
     ("cambios", "Cambios",
      "<p>Si algún día usamos cookies que no sean imprescindibles, lo contaremos aquí y te pediremos permiso antes de instalar ninguna.</p>"
      f"<p>Más sobre tus datos en la {link('es','priv','política de privacidad')}.</p>"),
    ]
    return dict(
        title="Política de cookies", lead="Va a ser corta: PalaReview no usa cookies.",
        desc="Política de cookies de PalaReview: no usamos cookies y por eso no hay aviso de cookies.",
        short=short("En corto", [
            "No instalamos cookies. Ni nuestras ni de otros.",
            "Contamos las visitas con Umami, que tampoco usa cookies.",
            "Por eso no te sale ningún aviso de cookies.",
            "El buscador guarda tus respuestas en tu navegador. No salen de ahí.",
            "En PadelPROShop rigen sus propias cookies."]),
        sections=s)

# ---------------------------------------------------------------- contenido EN
def en_aviso():
    h = H["en"]
    s = [
     ("owner", "Who runs PalaReview",
      "<p>This is the information required by Article 10 of Spanish Law 34/2002 on Information Society Services and Electronic Commerce (LSSI-CE).</p>"
      + data([("Owner", "Luis González Sánchez"), ("Tax ID (NIF)", h["nif"]), ("Address", h["dom"]), ("Email", h["mail"]), ("Website", "palareview.com")])
      + '<p>PalaReview is a project of <a href="https://bolapadel.es/en/">Bola Pádel</a>.</p>'),
     ("what-it-is", "What PalaReview is",
      "<p>A padel racket finder and comparison site. We gather the official specs of each racket and explain them in plain words, so you can pick the one that suits your game.</p>"
      "<p>PalaReview doesn't sell rackets and using the site is free. To buy, we send you to the shop.</p>"
      "<p>By using the site you accept this legal notice.</p>"),
     ("affiliate", "Affiliate links",
      "<p>The buy buttons are affiliate links. They take you to PadelPROShop with the BOLAPADEL discount code already applied.</p>"
      "<p>If you buy through them, PadelPROShop pays a commission to the owner of PalaReview. That's how the site keeps going.</p>"
      "<p>It costs you nothing extra. The opposite: the code gives you 10% off, on the shop's terms. We say so next to every buy button.</p>"
      "<p>The commission doesn't decide what we say about each racket.</p>"
      "<p>You place your order with PadelPROShop, under its prices, terms of sale and privacy policy. PalaReview has no part in payment, delivery, warranty or returns. For all of that, contact the shop.</p>"),
     ("specs", "Racket specs and prices",
      "<p>Weight, balance, shape and materials come from each brand's website and from shops. We check them, but they may contain errors or change without notice. When sources disagree, we say so on the racket page.</p>"
      "<p>Prices are PadelPROShop's and we check them every 15 minutes. If we haven't been able to check them, we don't show them. Even so, they may change: the one that counts is the price you see in the shop when you buy.</p>"
      "<p>What we write about each racket is guidance. The choice is yours.</p>"
      f"<p>Spotted a wrong figure? Email us at {h['mail']} and we'll look into it.</p>"),
     ("ip", "Intellectual property",
      "<p>The PalaReview name and logo, the site design, the texts and the racket drawings belong to the owner. You may not copy them or use them on another site or for commercial purposes without permission. Quoting a short extract with a link to the page is fine.</p>"
      "<p>Brand and model names, and their logos, belong to their owners. Here they are only used to identify each racket.</p>"),
     ("links", "Links to other sites",
      "<p>We link to shops, brands and bolapadel.es. We don't control what's on other sites and aren't responsible for it. If a link takes you somewhere it shouldn't, let us know and we'll remove it.</p>"),
     ("liability", "Liability",
      "<p>We take care that the site works and the information is right. Even so, we can't guarantee it will never fail or be free of errors.</p>"
      "<p>As far as the law allows, the owner is not liable for any damage arising from using the information on the site, from changes to prices or terms in the shops, or from purchases made outside PalaReview.</p>"
      "<p>We may change the site and this notice when needed. The version published here, with its date, is the one that applies.</p>"),
     ("your-data", "Your data and cookies",
      f"<p>How we handle your data is in the {link('en','priv','privacy policy')}. Why you don't see a cookie banner is in the {link('en','cook','cookie policy')}.</p>"),
     ("law", "Governing law",
      "<p>This notice is governed by Spanish law. Any dispute will go to the courts that have jurisdiction under the law. If you are a consumer, those of your place of residence.</p>"),
    ]
    return dict(
        title="Legal notice", lead="Who runs PalaReview and the house rules of the site.",
        desc="PalaReview legal notice: owner, affiliate links, racket specs and terms of use.",
        short=short("In short", [
            "PalaReview is a padel racket finder and comparison site. It sells nothing.",
            "Buy buttons go to PadelPROShop with the BOLAPADEL code. If you buy, the shop pays us a commission. It costs you nothing extra.",
            "The specs are the official ones from brands and shops. The words are ours.",
            "Purchase, payment and delivery are handled by the shop."]),
        sections=s)

def en_priv():
    h = H["en"]
    gh = '<a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub privacy statement</a>'
    s = [
     ("controller", "Who handles your data",
      data([("Controller", "Luis González Sánchez"), ("Tax ID (NIF)", h["nif"]), ("Address", h["dom"]), ("Email", h["mail"])])
      + f"<p>For anything about your data, email {h['mail']}.</p>"),
     ("data", "What data we handle and why",
      "<h3>If you email us</h3>"
      "<p>We handle your email address, your name if you give it, and whatever you tell us.</p>"
      "<ul><li><b>Why:</b> to reply and deal with your request.</li>"
      "<li><b>Legal basis:</b> our legitimate interest in replying to people who write to us (Article 6(1)(f) GDPR).</li>"
      "<li><b>How long:</b> as long as it takes to deal with your request. Then we delete it, unless a law requires us to keep it.</li></ul>"
      "<h3>When you visit the site</h3>"
      "<p>The site is hosted on GitHub Pages, a GitHub service. When you visit, its server logs your IP address for security, whether or not you have a GitHub account. We have no access to those logs.</p>"
      "<ul><li><b>Why:</b> to protect the site and keep it running.</li>"
      "<li><b>Legal basis:</b> the legitimate interest in keeping the site secure (Article 6(1)(f) GDPR).</li>"
      f"<li><b>How long:</b> set by GitHub in its {gh}.</li></ul>"
      "<h3>How we count visits</h3>"
      "<p>We use Umami, a visit counter that sets no cookies and stores nothing in your browser. When you open a page, or tap “Buy at PadelPROShop”, Umami receives which page it is, which site you came from, your browser, your operating system, the device type, the language and the screen size. From your IP address it works out your country and rough area, and calculates an identifier that changes every month. The IP address is not stored. We don't know who you are and we don't follow you across other sites.</p>"
      "<ul><li><b>Why:</b> to know how many people use the site, which pages and rackets they look at and how many go to the shop.</li>"
      "<li><b>Legal basis:</b> our legitimate interest in knowing how the site is used so we can improve it (Article 6(1)(f) GDPR).</li>"
      "<li><b>How long:</b> 6 months. Then it's deleted.</li>"
      "<li><b>If you don't want to be counted:</b> turn on “Do Not Track” in your browser and Umami won't record your visits.</li></ul>"
      "<h3>If you use the finder</h3>"
      f"<p>Your answers (level, playing style and weight) are saved in your own browser so you don't have to repeat them. They never reach us. More in the {link('en','cook','cookie policy')}.</p>"
      "<h3>What we don't do</h3>"
      "<p>No sign-up, forms, newsletter, advertising or tracking social buttons. Fonts are served from our own site, not from Google.</p>"),
     ("others", "Who else is involved",
      '<table class="tbl"><thead><tr><th scope="col">Who</th><th scope="col">What they do</th></tr></thead><tbody>'
      "<tr><td>GitHub, Inc.</td><td>Hosts the site.</td></tr>"
      "<tr><td>IONOS</td><td>Provides the palareview.com email service. Receives the emails you send us.</td></tr>"
      "<tr><td>Umami Software, Inc.</td><td>Counts visits, without cookies.</td></tr>"
      "</tbody></table>"
      "<p>GitHub is based in the United States and takes part in the EU-U.S. Data Privacy Framework. That's why the European Commission considers it protects your data adequately.</p>"
      "<p>Umami is also based in the United States. It handles visit data only on our behalf, under its data processing agreement.</p>"
      "<p>We don't sell or share your data. We would only hand it to an authority if a law required us to.</p>"),
     ("shop", "When you go to the shop",
      "<p>The “Buy at PadelPROShop” buttons take you to PadelPROShop. The link carries the BOLAPADEL code and some tags that tell the shop you came from PalaReview. They carry no data about you.</p>"
      "<p>From then on you're on PadelPROShop's site. What data it collects and how it uses it is up to the shop, under its own privacy and cookie policy.</p>"),
     ("rights", "Your rights",
      "<p>You can ask us at any time for:</p>"
      "<ul><li><b>Access:</b> to know what data of yours we hold.</li>"
      "<li><b>Rectification:</b> to correct it.</li>"
      "<li><b>Erasure:</b> to delete it.</li>"
      "<li><b>Objection and restriction:</b> to stop using it, or to use it only for some purposes.</li>"
      "<li><b>Portability:</b> to receive it in a format you can take with you.</li></ul>"
      f"<p>Email {h['mail']} and tell us what you want. If we need to check it's you, we'll ask. We reply within one month at the latest.</p>"
      '<p>If you think we haven\'t handled your data properly, you can complain to the Spanish Data Protection Agency (AEPD) at <a href="https://www.aepd.es">aepd.es</a>.</p>'),
     ("changes", "Security and changes",
      "<p>The site always runs over HTTPS: what travels between your browser and the site is encrypted.</p>"
      "<p>If we ever add a newsletter or forms, we'll update this page first and change the date at the top.</p>"),
    ]
    return dict(
        title="Privacy policy", lead="What data of yours we handle (not much) and what your rights are.",
        desc="PalaReview privacy policy: what data we handle, why, and how to exercise your rights.",
        short=short("In short", [
            "No sign-up, forms or newsletter.",
            "We count visits with Umami, without cookies and without knowing who you are.",
            "If you email us, we only use your address to reply.",
            "GitHub, which hosts the site, logs your IP address for security.",
            "We don't sell or share your data.",
            "When you tap “Buy at PadelPROShop”, you move to PadelPROShop and its policy applies."]),
        sections=s)

def en_cook():
    s = [
     ("what-they-are", "What cookies are",
      "<p>Small files a website saves in your browser to remember things: that you're logged in, what's in your basket or which pages you've seen. Some are essential. Others are used to count visits or to show you ads.</p>"),
     ("palareview", "What PalaReview uses",
      '<table class="tbl"><thead><tr><th scope="col">What</th><th scope="col">Why</th><th scope="col">How long</th></tr></thead><tbody>'
      "<tr><td>Cookies</td><td>None. Neither ours nor anyone else's.</td><td>—</td></tr>"
      "<tr><td>Browser local storage</td><td>Remembering your finder answers: level, playing style and weight.</td><td>Until you delete it</td></tr>"
      "<tr><td>Umami (visit counter)</td><td>Counting visits. Sets no cookies and stores nothing in your browser.</td><td>—</td></tr>"
      "</tbody></table>"
      "<p>You choose the finder answers yourself and they never leave your browser. The Spanish Data Protection Agency treats preferences like this, such as choosing a site's language, as technical: they don't need your consent.</p>"
      f"<p>We count visits with Umami, which sets no cookies and stores nothing in your browser. More in the {link('en','priv','privacy policy')}. We use no advertising, social media buttons or embedded videos. Fonts are on our own server, not Google's. That's why you don't see a cookie banner.</p>"),
     ("shop", "When you leave for the shop",
      "<p>When you tap “Buy at PadelPROShop” you move to PadelPROShop. That site uses its own cookies, manages them itself and explains them in its own notice. There, you choose which ones to accept.</p>"),
     ("delete", "How to delete it",
      "<p>In your browser's privacy settings, look for “cookies and site data” and remove the data for palareview.com. The finder will start from scratch.</p>"),
     ("changes", "Changes",
      "<p>If we ever use cookies that aren't essential, we'll explain it here and ask your permission before setting any.</p>"
      f"<p>More about your data in the {link('en','priv','privacy policy')}.</p>"),
    ]
    return dict(
        title="Cookie policy", lead="This will be short: PalaReview doesn't use cookies.",
        desc="PalaReview cookie policy: we use no cookies, so there is no cookie banner.",
        short=short("In short", [
            "We set no cookies. Neither ours nor anyone else's.",
            "We count visits with Umami, which doesn't use cookies either.",
            "That's why there's no cookie banner.",
            "The finder keeps your answers in your browser. They stay there.",
            "PadelPROShop has its own cookies."]),
        sections=s)

CONTENT = {"es": {"aviso": es_aviso, "priv": es_priv, "cook": es_cook},
           "en": {"aviso": en_aviso, "priv": en_priv, "cook": en_cook}}
