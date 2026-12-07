"""PDF «Qué pala regalar» de PalaReview: portada, una página para Galán, otra para Tapia y otra para Lebrón (dos palas de cada uno), las de ellos, las de ellas, dos niveles y cierre. 4:5 (1080 × 1350),
para descargar desde la guía, mandar por WhatsApp y subir como carrusel (PNG por página).
Sin precios (cambian cada día; Luis, 2/12): cada pala enlaza a su ficha de palareview.com, con el precio de hoy.
En cada nivel, las 4 de más valor con stock (Luis: «dar prioridad a las más caras»), sin repetir marca en una página
ni pala entre páginas. Valor y stock son los del momento en que se genera.
Necesita Playwright y Chrome (no va en GitHub Actions).
Uso: python3 herramientas/pdf_regalos.py [carpeta para los PNG]  →  descargas/que-pala-regalar.pdf"""
import pathlib, sys
from html import escape
from playwright.sync_api import sync_playwright

WEB = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WEB))
import construir as c

# Luis, 7/12: «no están las mejores palas, no hay palas de Tapia, de Lebrón, de Galán». Van lo primero y con su nombre.
# Dentro de cada página, de más a menos precio: nunca las baratas primero (Luis, 7/12).
HEROES = [   # jugador, y sus dos palas de 2027 (Luis, 7/12: las dos Metalbone de Galán «tienen que estar»)
    ("Galán", [("adidas-metalbone-hrd-plus-2027", "Con goma EVA High Memory."), ("adidas-metalbone-2027", "Con goma EVA Soft Performance.")]),
    ("Tapia", [("nox-at10-genius-18k-alum-2027", "La lágrima. Ataca y defiende."), ("nox-at10-genius-attack-12k-xtrem-2027", "La de diamante. Para atacar.")]),
    ("Lebrón", [("babolat-viper-3-1-2027", "Goma dura. Para quien tiene brazo."), ("babolat-viper-soft-3-1-2027", "Misma forma, tacto más blando.")]),
]
ELLOS = ["lok-maxx-hype-gen-3-2027", "siux-diablo-pro-2027", "bullpadel-hack-05-fip-world-cup-espana-2026", "siux-electra-pro-2027", "siux-fenix-pro-2027", "coello-pro"]
ELLAS = ["adidas-arrow-hit-light-2027", "adidas-cross-it-light-2027", "bullpadel-elite-02-fip-world-cup-espana-2026", "vertex-05-w", "head-gravity-pro-2027", "bullpadel-pearl-2027"]
POR_ID = {p["id"]: p for p in c.PALAS}

def ficha(p):
    return {"marca": p["marca"], "modelo": p["modelo"], "slug": p["slug"], "handle": p["handle"], "jugador": p.get("jugador") or "",
            "forma": c.FORMA["es"][p["forma"]], "peso": c.peso_txt(p), "estilo": c.tr(p["estilo"], "es"),
            "mat": c.MATERIAL["es"][p["mat"]] if p["mat"] else ""}

def grupo(ids):
    return [ficha(p) for p in sorted((POR_ID[i] for i in ids if POR_ID[i]["hay"]), key=lambda p: -p["precio"])]

def _datos():
    palas, usadas = {k: [] for k in c.PARA}, {i for _, ps in HEROES for i, _ in ps} | set(ELLOS) | set(ELLAS)
    for k in c.PARA:
        marcas = set()
        for p in sorted((p for p in c.PALAS if p["hay"] and c._para_ok(p, k)), key=c.PRIO):
            if len(palas[k]) == 4:
                break
            if p["id"] in usadas or p["marca"] in marcas:
                continue
            usadas.add(p["id"]); marcas.add(p["marca"])
            palas[k].append(ficha(p))
    dib = {f: c.dibujo(f, b, c.FORMA["es"][f], "es") for f, b in (("redonda", 235), ("lágrima", 255), ("diamante", 280))}
    return {"palas": palas, "dibujos": dib, "holes": c.HOLES}

D = _datos()
UTM = "utm_source=pdf&utm_medium=regalos&utm_campaign=navidad-2026"
GUIA = f"https://palareview.com/guias/que-pala-regalar/?{UTM}"

NIVELES = [
    ("regular", "Si juega cada semana", "Ya le ha cogido el gusto y quiere dar un paso más."),
    ("empieza", "Si está empezando", "Cómodas y que perdonan. Ni diamantes ni tacto duro."),
]

def fuente(fam, peso, archivo):
    return (f"@font-face{{font-family:'{fam}';font-weight:{peso};font-style:normal;"
            f"src:url('file://{WEB}/fonts/{archivo}') format('woff2')}}")

CSS = "\n".join([
    fuente("Barlow", 400, "barlow-latin-400-normal.woff2"),
    fuente("Barlow", 600, "barlow-latin-600-normal.woff2"),
    fuente("Barlow", 700, "barlow-latin-700-normal.woff2"),
    fuente("Barlow Condensed", 700, "barlow-condensed-latin-700-normal.woff2"),
]) + """
/* PalaReview · PDF de regalos
   VOICE   cercana y directa, en primera persona
   IDEA    la hoja de un catálogo de tienda: una página, un tipo de jugador
   PICTURE la foto de cada pala sobre blanco; en la portada, tres siluetas con la bola en el punto de balance
   COLOUR  blanco, tinta #0c1626, azul pista #1d4fd6; amarillo bola #e3f04a solo para el código
   TYPE    Barlow Condensed 700 en títulos, Barlow en texto */
@page{size:1080px 1350px;margin:0}
:root{--ink:#0c1626;--mut:#4b5568;--line:#dde3ee;--blue:#1d4fd6;--ball:#e3f04a;--ballink:#17220a;--bg:#fff}
*{box-sizing:border-box;margin:0;min-width:0}
html,body{background:#fff}
body{font:400 26px/1.4 Barlow,sans-serif;color:var(--ink);-webkit-print-color-adjust:exact;print-color-adjust:exact}
a{color:inherit;text-decoration:none}
.pg{width:1080px;height:1350px;padding:64px 72px;display:flex;flex-direction:column;overflow:hidden;page-break-after:always;break-after:page;position:relative}
.pg:last-child{page-break-after:auto;break-after:auto}
h1,h2,.mod,.code{font-family:'Barlow Condensed',sans-serif;font-weight:700;line-height:1;letter-spacing:-.01em}
.top{display:flex;align-items:center;justify-content:space-between;gap:24px}
.top img{height:40px;width:auto;display:block}
.top span{font-size:22px;font-weight:600;color:var(--mut)}
.pie{margin-top:auto;display:flex;align-items:center;gap:14px;font-size:24px;font-weight:600;flex-wrap:wrap}
.pill{display:inline-block;background:var(--ball);color:var(--ballink);border:2.5px solid var(--ballink);border-radius:999px;padding:4px 18px;font-weight:700;letter-spacing:.02em}
.web{color:var(--blue)}

/* portada: los tres Reyes Magos son tres palas con corona */
.cov .marca{display:flex;align-items:center;gap:18px}
.cov .marca img{height:52px}
.cov .marca span{font-size:24px;font-weight:600;color:var(--mut);border-left:2px solid var(--line);padding-left:18px}
.cov .que{font-size:28px;font-weight:700;color:var(--blue);margin-top:52px}
.cov h1{font-size:124px;margin-top:14px;line-height:1;white-space:nowrap}
.cov .sub{font-size:38px;font-weight:600;margin-top:28px;line-height:1.2;max-width:900px}
.cov .cod{display:flex;align-items:center;gap:18px;margin-top:26px;font-size:32px;font-weight:600}
.cov .cod .pill{font-size:34px;padding:6px 24px}
.reyes{display:flex;justify-content:center;align-items:flex-end;gap:64px;margin-top:auto;color:var(--blue)}
.rey{display:flex;flex-direction:column;align-items:center}
.rey .corona{width:128px;height:auto;margin-bottom:-14px;position:relative;z-index:1}
.rey:nth-child(1) .corona{transform:rotate(-9deg) translateX(-6px)}
.rey:nth-child(3) .corona{transform:rotate(9deg) translateX(6px)}
.rey .pala svg{height:370px;width:auto;display:block}
.cov .reyes{gap:0}
.cov .pie{margin-top:36px;justify-content:space-between;border-top:2px solid var(--line);padding-top:24px}

/* páginas de nivel */
.niv h2{font-size:112px;margin-top:40px;white-space:nowrap}
.niv .sub{font-size:34px;margin-top:16px;font-weight:600}
.niv .ord{font-size:24px;color:var(--mut);margin-top:6px}
.rej{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px;margin-top:34px}
.card{border:2px solid var(--line);border-radius:26px;padding:20px 24px 22px;display:flex;flex-direction:column;height:404px}
.card>*{flex:none}
.card img{width:196px;height:196px;object-fit:contain;align-self:center;display:block;margin-top:-6px}
.br{font-size:22px;font-weight:600;color:var(--mut);margin-top:4px}
.mod{font-size:38px;line-height:1.15;margin-top:0;white-space:nowrap;overflow:hidden}
.dat{font-size:20px;color:var(--mut);margin-top:6px;line-height:1.35;white-space:nowrap}
.card .ver{margin-top:auto;font-size:21px;font-weight:700;color:var(--blue)}
.niv .pie{padding-top:24px}

/* la pala de cada jugador: foto grande, nombre enorme detrás */
.hero .de{font-size:38px;font-weight:700;color:var(--blue);margin-top:26px}
.hero h2{font-size:190px;line-height:.98;margin-top:-4px;text-transform:uppercase;letter-spacing:-.02em;white-space:nowrap}
.hero .dos{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:40px;margin-top:26px}
.hero .col{display:flex;flex-direction:column}
.hero .col img{width:100%;height:530px;object-fit:cover;display:block}
.hero .br{font-size:26px;margin-top:20px}
.hero .mo{font-family:'Barlow Condensed',sans-serif;font-weight:700;font-size:48px;line-height:1.02}
.hero .largo .mo{min-height:98px}
.hero .largo .col img{height:490px}
.hero .dat{font-size:22px;margin-top:4px}
.hero .par{font-size:27px;font-weight:600;line-height:1.25;margin-top:8px}
.hero .ver{align-self:flex-start;margin-top:18px;background:var(--ball);color:var(--ballink);border:3px solid var(--ballink);border-radius:999px;padding:10px 26px;font-size:27px;font-weight:700}
/* seis palas por página, con el jugador en grande */
.seis .rej{gap:20px}
.seis .card{height:286px;display:grid;grid-template-columns:178px minmax(0,1fr);gap:16px;align-items:center;padding:14px 18px}
.seis .card img{width:178px;height:256px;object-fit:cover;margin:0}
.seis .jg{font-family:'Barlow Condensed',sans-serif;font-weight:700;font-size:40px;line-height:1}
.seis .br{margin-top:10px}
.seis .md{font-size:24px;font-weight:600;line-height:1.15;margin-top:2px}
.seis .ver{display:block;margin-top:14px!important}
.cov .reyes{margin-top:auto}
.cov .reyes img{height:440px;width:310px;object-fit:cover;display:block}

/* cierre */
.fin h2{font-size:120px;margin-top:64px}
.fin p{font-size:36px;margin-top:26px;max-width:880px;line-height:1.35}
.fin .code{font-size:118px;margin-top:44px;align-self:flex-start;padding:14px 46px;letter-spacing:.02em;border-width:4px}
.fin .menos{font-size:32px;font-weight:600;margin-top:18px}
.fin .btn{align-self:flex-start;margin-top:48px;border:3px solid var(--ink);border-radius:999px;padding:16px 32px;font-size:30px;font-weight:700}
.fin .tip{font-size:28px;color:var(--mut);margin-top:40px;max-width:880px}
.fin .legal{margin-top:auto;font-size:20px;color:var(--mut);border-top:2px solid var(--line);padding-top:22px;line-height:1.45}
"""

def logo(h=40):
    return f'<img src="file://{WEB}/img/palareview-logo.svg" alt="PalaReview" style="height:{h}px">'

def top():
    return f'<div class="top">{logo()}<span>Qué pala regalar</span></div>'

PIE = '<div class="pie">Precio de hoy con mi código <span class="pill">BOLAPADEL</span> en <span class="web">palareview.com</span></div>'

def tarjeta(p):
    datos = " · ".join((p["forma"], p["peso"])) + "<br>" + escape(" · ".join(x for x in (p["estilo"], p["mat"]) if x))
    url = f'https://palareview.com/palas/{p["slug"]}/?{UTM}'
    return (f'<a class="card" href="{escape(url)}"><img src="file://{WEB}/img/palas/{p["handle"]}.webp" alt="">'
            f'<p class="br">{escape(p["marca"])}</p><p class="mod">{escape(p["modelo"])}</p><p class="dat">{datos}</p>'
            f'<span class="ver">Ver ficha y precio →</span></a>')

# corona de Rey Mago: tres puntas rematadas con una bola de pádel
CORONA = ('<svg class="corona" viewBox="-4 -4 128 88" aria-hidden="true">'
          '<path d="M8 62 L14 20 L38 44 L60 8 L82 44 L106 20 L112 62 Z" fill="var(--ball)" stroke="var(--ballink)" stroke-width="5" stroke-linejoin="round"/>'
          '<rect x="6" y="58" width="108" height="20" rx="5" fill="var(--ball)" stroke="var(--ballink)" stroke-width="5"/>'
          '<circle cx="34" cy="68" r="4.5" fill="var(--blue)"/><circle cx="60" cy="68" r="4.5" fill="var(--blue)"/><circle cx="86" cy="68" r="4.5" fill="var(--blue)"/>'
          '<circle cx="14" cy="16" r="7" fill="#fff" stroke="var(--ballink)" stroke-width="4"/>'
          '<circle cx="60" cy="6" r="7" fill="#fff" stroke="var(--ballink)" stroke-width="4"/>'
          '<circle cx="106" cy="16" r="7" fill="#fff" stroke="var(--ballink)" stroke-width="4"/></svg>')

def portada():
    reyes = "".join(f'<div class="rey">{CORONA}<img src="file://{WEB}/img/palas/{POR_ID[h[1][0][0]]["handle"]}.webp" alt=""></div>' for h in (HEROES[1], HEROES[0], HEROES[2]))
    return f"""<section class="pg cov">
<div class="marca">{logo(52)}<span>de Bola Pádel</span></div>
<p class="que">Qué pala regalar · Reyes 2027</p>
<h1>Este año, los Reyes<br>traen pala</h1>
<p class="sub">La de Galán, la de Tapia y la de Lebrón. Y las mejores para cada nivel.</p>
<p class="cod"><span class="pill">BOLAPADEL</span> 10 % menos en PadelPROShop</p>
<div class="reyes">{reyes}</div>
<div class="pie"><span>Pídela con tiempo: el 6 de enero llega rápido.</span><a class="web" href="{escape(GUIA)}">palareview.com</a></div>
</section>"""

def heroe(nombre, palas):
    cols = ""
    for i, que in palas:
        if not POR_ID[i]["hay"]: continue
        p = ficha(POR_ID[i]); url = f'https://palareview.com/palas/{p["slug"]}/?{UTM}'
        cols += (f'<a class="col" href="{escape(url)}"><img src="file://{WEB}/img/palas/{p["handle"]}.webp" alt=""><p class="br">{escape(p["marca"])}</p>'
                 f'<p class="mo">{escape(p["modelo"])}</p><p class="dat">{p["forma"]} · {p["peso"]} · {p["mat"]}</p><p class="par">{que}</p><span class="ver">Ver precio de hoy →</span></a>')
    return f"""<section class="pg hero">
{top()}
<p class="de">Las palas de</p>
<h2>{nombre}</h2>
<div class="dos{' largo' if any(len(POR_ID[i]["modelo"]) > 21 for i, _ in palas) else ''}">{cols}</div>
<div class="pie">Para quien ya juega bien. Con mi código <span class="pill">BOLAPADEL</span> 10 % menos</div>
</section>"""

def seis(ids, titulo, sub):
    cards = "".join(f'<a class="card" href="{escape(f"https://palareview.com/palas/{p['slug']}/?{UTM}")}"><img src="file://{WEB}/img/palas/{p["handle"]}.webp" alt="">'
                    f'<div><p class="jg">{escape(p["jugador"])}</p><p class="br">{escape(p["marca"])}</p><p class="md">{escape(p["modelo"])}</p><span class="ver">Ver precio →</span></div></a>' for p in grupo(ids))
    return f"""<section class="pg niv seis">
{top()}
<h2>{titulo}</h2>
<p class="sub">{sub}</p>
<div class="rej">{cards}</div>
{PIE}
</section>"""

def nivel(k, titulo, sub):
    cards = "".join(tarjeta(p) for p in D["palas"][k])
    return f"""<section class="pg niv">
{top()}
<h2>{titulo}</h2>
<p class="sub">{sub}</p>
<div class="rej">{cards}</div>
{PIE}
</section>"""

def cierre():
    return f"""<section class="pg fin">
{top()}
<h2>El precio,<br>el de hoy</h2>
<p>Los precios cambian. Por eso no los pongo aquí. En palareview.com tienes el de hoy de cada pala.</p>
<span class="pill code">BOLAPADEL</span>
<p class="menos">Con mi código pagas un 10 % menos en PadelPROShop.</p>
<a class="btn" href="{escape(GUIA)}">palareview.com/guias/que-pala-regalar →</a>
<p class="tip">Antes de Reyes, mira los plazos de envío. No lo dejes para el último día.</p>
<p class="legal">Algunos enlaces son de afiliado: si compras desde ellos, gano una comisión que hace viable el proyecto, y a ti no te cuesta más.<br>PalaReview es un proyecto de Bola Pádel.</p>
</section>"""

def html():
    hoyos = f'<svg width="0" height="0" style="position:absolute"><defs><g id="agujeros">{D["holes"]}</g></defs></svg>'
    svgcss = """svg .fc{fill:currentColor;fill-opacity:.1}svg .fr{fill:none;stroke:currentColor;stroke-opacity:.45;stroke-width:2}
svg .ho{fill:currentColor;fill-opacity:.42}svg .ht{fill:#fff;stroke:currentColor;stroke-width:4}
svg .ol{fill:none;stroke:currentColor;stroke-width:7;stroke-linejoin:round}svg .gr{fill:none;stroke:currentColor;stroke-opacity:.55;stroke-width:2.5}
svg .bp{fill:var(--ball);stroke:var(--ballink);stroke-width:2.5}svg .seam{fill:none;stroke:var(--ballink);stroke-width:2}"""
    paginas = [portada()] + [heroe(*h) for h in HEROES if any(POR_ID[i]["hay"] for i, _ in h[1])] + [
        seis(ELLOS, "Las palas de ellos", "Nivel avanzado. Para quien ya juega bien."),
        seis(ELLAS, "Las palas de ellas", "Nivel avanzado. Y varias, más ligeras."),
    ] + [nivel(*n) for n in NIVELES] + [cierre()]
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><title>Qué pala regalar · PalaReview</title>
<style>{CSS}{svgcss}</style></head><body>{hoyos}{''.join(paginas)}</body></html>"""

if __name__ == "__main__":
    import tempfile
    tmp = pathlib.Path(tempfile.mkdtemp())
    png = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if png: png.mkdir(parents=True, exist_ok=True)
    (tmp / "regalos.html").write_text(html(), encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto(f"file://{tmp}/regalos.html", wait_until="networkidle")
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(500)
        # los títulos de nivel, todos del mismo tamaño y en una línea: el del más largo que cabe
        # nombres de pala largos: en una línea, un poco más pequeños
        print("nombres:", pg.evaluate("""[...document.querySelectorAll('.mod')].filter(m=>{let px=38;while(m.scrollWidth>m.clientWidth&&px>26){px--;m.style.fontSize=px+'px'}return px<38}).map(m=>m.textContent+' '+m.style.fontSize).join(', ')"""))
        print("título:", pg.evaluate("""(()=>{const hs=[...document.querySelectorAll('.niv h2')];const k=Math.min(1,...hs.map(h=>h.parentElement.clientWidth-144>=h.scrollWidth?1:(h.parentElement.clientWidth-144)/h.scrollWidth));const px=Math.floor(112*k);hs.forEach(h=>h.style.fontSize=px+'px');return px})()"""))
        # comprobar que nada se sale de su página
        print(pg.evaluate("""[...document.querySelectorAll('.pg')].map((s,i)=>{const r=s.getBoundingClientRect();
            const fuera=[...s.querySelectorAll('*')].filter(e=>{const q=e.getBoundingClientRect();return q.bottom>r.bottom+1||q.right>r.right+1}).length;
            return `p${i+1}:${fuera}`}).join(' ')"""))
        (WEB / "descargas").mkdir(exist_ok=True)
        pg.pdf(path=str(WEB / "descargas/que-pala-regalar.pdf"), width="1080px", height="1350px", print_background=True, prefer_css_page_size=True)
        for i, s in enumerate(pg.query_selector_all(".pg"), 1):
            if png: s.screenshot(path=str(png / f"regalos-{i}.png"))
        b.close()
    print("listo")
