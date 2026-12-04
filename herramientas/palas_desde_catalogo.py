#!/usr/bin/env python3
"""Convierte el catálogo sacado de PadelPROShop (datos/padelproshop-AAAA-MM-DD.txt) en datos/palas-catalogo.json.

    python3 herramientas/palas_desde_catalogo.py datos/padelproshop-2026-11-29.txt

- Solo usa datos de la ficha de la tienda (forma, peso, nivel, materiales, balance, tacto, PVP).
- Los textos («Así juega», «Para ti si…», «Mejor otra si…») se escriben aquí a partir de esos datos, con frases propias.
  Nada se copia de la tienda. Si una pala merece un texto hecho a mano, se pasa a datos/palas.json (que manda).
- Las versiones de color de la misma pala se juntan en una sola ficha.
"""
import json, re, sys, unicodedata, zlib, pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ORIGEN = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else sorted((RAIZ / "datos").glob("padelproshop-*.txt"))[-1]
MANUALES = {p.get("handle") for p in json.loads((RAIZ / "datos/palas.json").read_text())["palas"]}

# versiones de color: handle que se queda -> (otros handles, modelo que se muestra, versiones ES, versiones EN)
JUNTAR = {
    "pala-adidas-world-cup-espana-2026": (["pala-adidas-world-cup-alemania-2026", "pala-adidas-world-cup-argentina-2026", "pala-adidas-world-cup-belgica-2026", "pala-adidas-world-cup-colombia-2026", "pala-adidas-world-cup-francia-2026", "pala-adidas-world-cup-holanda-2026", "pala-adidas-world-cup-italia-2026", "pala-adidas-world-cup-mexico-2026", "pala-adidas-world-cup-usa-2026"],
                                          "World Cup 2026", "Diseños de 10 selecciones: Alemania, Argentina, Bélgica, Colombia, España, Francia, Holanda, Italia, México y EE. UU.", "Designs for 10 national teams: Germany, Argentina, Belgium, Colombia, Spain, France, Netherlands, Italy, Mexico and USA."),
    "pala-adidas-match-black-green-2026": (["pala-adidas-match-black-orange-2026"], "Match 2026", "Black/Green y Black/Orange", "Black/Green and Black/Orange"),
    "pala-adidas-drive-black-2026": (["pala-adidas-driveblue-2026"], "Drive 2026", "Black y Blue", "Black and Blue"),
    "pala-siux-electra-pro-red-2027-franco-stupaczuk": (["pala-siux-electra-pro-white-2027-franco-stupaczuk"], "Electra Pro 2027", "Red y White", "Red and White"),
    "pala-siux-fenix-pro-black-2027-leo-augsburger": (["pala-siux-fenix-pro-purple-2027-leo-augsburger"], "Fenix Pro 2027", "Black y Purple", "Black and Purple"),
    "pala-siux-pegasus-pro-black-2027": (["pala-siux-pegasus-pro-silver-2027"], "Pegasus Pro 2027", "Black y Silver", "Black and Silver"),
    "pala-siux-obsidian-pro-black-2027": (["pala-siux-obsidian-pro-silver-2027"], "Obsidian Pro 2027", "Black y Silver", "Black and Silver"),
    "pala-siux-pegasus-pro-2026-lava-orange": (["pala-siux-pegasus-pro-2026-strom-grey"], "Pegasus Pro 2026", "Lava Orange y Storm Grey", "Lava Orange and Storm Grey"),
    "pala-siux-trilogy-pro-noir-fog-2026": (["pala-siux-trilogy-pro-ash-green-2026"], "Trilogy Pro 2026", "Noir Fog y Ash Green", "Noir Fog and Ash Green"),
    "pala-siux-fenix-pro-black-2026": (["pala-siux-fenix-pro-glow-purple-2026"], "Fenix Pro 2026", "Black y Glow Purple", "Black and Glow Purple"),
    "pala-vibor-a-black-mamba-evo-pro-black": (["pala-vibor-a-black-mamba-evo-pro-white-226"], "Black Mamba Evo Pro 2026", "Black y White", "Black and White"),
    # colecciones 2027 añadidas el 4/12/2026
    "pala-adidas-match-black-2027": (["pala-adidas-match-lime-2027"], "Match 2027", "Black y Lime", "Black and Lime"),
    "pala-adidas-drive-black-2027": (["pala-adidas-drive-blue-2027"], "Drive 2027", "Black y Blue", "Black and Blue"),
    "pala-adidas-metalbone-2027-ale-galan": (["pala-adidas-metalbone-red-2027-ale-galan"], "Metalbone 2027", "Negra y blanca, o roja (Red)", "Black and white, or red (Red)"),
    "pala-lok-be-flow-gen-3-green-2027": (["pala-lok-be-flow-gen-3-pink-2027"], "Be Flow Gen 3 2027", "Green y Pink", "Green and Pink"),
    "pala-siux-diablo-pro-marine-blue-2027": (["pala-siux-diablo-pro-metallic-blue-2027"], "Diablo Pro 2027", "Marine Blue y Metallic Blue", "Marine Blue and Metallic Blue"),
    # palas de temporadas anteriores (4/12)
    "pala-head-evo-chrome-black-exclusiva-padelproshop": (["pala-head-evo-chrome-white-exclusiva-padelproshop"], "Evo Chrome", "Negra y blanca", "Black and white"),
    "pala-starvie-exodus-black": (["pala-starvie-exodus-gold"], "Exodus 2025", "Black y Gold", "Black and Gold"),
}
JUGADOR_EN_GRUPO = {"pala-siux-electra-pro-red-2027-franco-stupaczuk": "Franco Stupaczuk", "pala-siux-fenix-pro-black-2027-leo-augsburger": "Leo Augsburger",
                    "pala-siux-pegasus-pro-black-2027": "Alex Chozas", "pala-siux-pegasus-pro-2026-lava-orange": "Alex Chozas", "pala-siux-fenix-pro-black-2026": "Leo Augsburger"}
OCULTAS = {h for v in JUNTAR.values() for h in v[0]}

JUGADORES = {"Ale Galán": "Ale Galán", "Agustín Tapia": "Agustín Tapia", "Agustin Tapia": "Agustín Tapia", "J. Lebrón": "Juan Lebrón", "Juan Lebron": "Juan Lebrón",
             "Gemma Triay": "Gemma Triay", "Paquito Navarro": "Paquito Navarro", "Bea González": "Bea González", "Delfi Brea": "Delfi Brea", "Juanlu Esbri": "Juanlu Esbri",
             "Vero Virseda": "Vero Virseda", "Mike Yanguas": "Mike Yanguas", "Edu Alonso": "Edu Alonso", "Miguel Lamperti": "Miguel Lamperti", "Marina Guinart": "Marina Guinart",
             "Aranzazu Osoro": "Aranzazu Osoro", "Tino Libaak": "Tino Libaak", "Franco Stupaczuk": "Franco Stupaczuk", "Leo Augsburger": "Leo Augsburger", "Alex Chozas": "Alex Chozas",
             "Sofía Araújo": "Sofía Araújo", "Sanyo Gutiérrez": "Sanyo Gutiérrez", "Tamara Icardo": "Tamara Icardo", "L. Campagnolo": "L. Campagnolo", "A. Sanchez": "Ari Sánchez",
             "Marta Ortega": "Marta Ortega", "Martita Ortega": "Marta Ortega", "Ari Sánchez": "Ari Sánchez", "Maxi Arce": "Maxi Arce", "Bea Caldera": "Bea Caldera",
             "Carmen Goenaga": "Carmen Goenaga", "Fran Guerrero": "Fran Guerrero", "Andrea Ustero": "Andrea Ustero", "Aimar Goñi": "Aimar Goñi",
             # palas de temporadas anteriores (4/12): el jugador sale en el título de la tienda
             "A. Tapia": "Agustín Tapia", "Seba Nerone": "Seba Nerone", "Álex Ruiz": "Álex Ruiz", "Juan Martín Díaz": "Juan Martín Díaz",
             "Jon Sanz": "Jon Sanz", "F. Stupaczuk": "Franco Stupaczuk", "Javi Garrido": "Javi Garrido",
             "Coello": "Arturo Coello", "Bela": "Fernando Belasteguín"}
# el jugador no sale en el título pero sí en la tabla «Detalles del producto» de la tienda
JUGADOR_HANDLE = {"pala-starvie-exodus-black": "Bea González", "pala-starvie-exodus-gold": "Bea González",
                  "pala-siux-electra-st3-stupa-pro": "Franco Stupaczuk"}   # «Stupa» va en el nombre del modelo: no se quita del título
MARCA = {"Star Vie": "StarVie", "Vibor-a": "Vibor-A", "Nox": "Nox", "LOK": "LOK"}
PREFIJO = re.compile(r"^(adidas|babolat|bullpadel|drop shot|dunlop|head|joma|lacoste|lok|nox|oxdog|puma|set|siux|starvie|vibor-a|wilson)\s+", re.I)
FORMA = {"D": "diamante", "R": "redonda", "L": "lágrima", "G": "diamante"}   # geométrica (Bullpadel) va con diamante (Luis, 1/12)
NIVEL = {"A": ("Avanzado", "Advanced"), "I": ("Intermedio", "Intermediate"), "N": ("Iniciación", "Beginner")}
ESTILO = {"diamante": ("Potencia", "Power"), "geométrica": ("Potencia", "Power"), "lágrima": ("Polivalente", "All-round"), "redonda": ("Control", "Control")}
BAL = {"alto": ("Alto", "High", 3), "elevado": ("Alto", "High", 3), "medio-alto": ("Medio-alto", "Medium-high", 2.5), "medio": ("Medio", "Medium", 2),
       "equilibrado": ("Medio", "Medium", 2), "neutro": ("Medio", "Medium", 2), "medio-bajo": ("Medio-bajo", "Medium-low", 1.5), "bajo": ("Bajo", "Low", 1)}
BAL_FORMA = {"diamante": 2.5, "geométrica": 2.5, "lágrima": 2, "redonda": 1.5}   # solo para ordenar si la marca no da el balance
TACTO = {"duro": ("Duro", "Hard"), "seco": ("Seco", "Dry"), "firme": ("Firme", "Firm"), "rígido": ("Duro", "Hard"), "rigido": ("Duro", "Hard"), "medio": ("Medio", "Medium"),
         "intermedio": ("Intermedio", "Intermediate"), "blando": ("Blando", "Soft"), "suave": ("Suave", "Soft")}

def slug(s):
    s = unicodedata.normalize("NFD", s.replace("+", " plus ")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def elige(h, opciones, sal=0):
    return opciones[(zlib.crc32(h.encode()) + sal) % len(opciones)]

def en_material(s):
    if not s: return s
    t = s
    for a, b in [(r"Fibra de vidrio aluminizada", "Aluminised fibreglass"), (r"Fibra de vidrio (\S+)", r"\1 fibreglass"), (r"Fibra de [Vv]idrio", "Fibreglass"),
                 (r"Fibra de carbono (\S+)", r"\1 carbon fibre"), (r"Fibra (de )?carbono", "Carbon fibre"), (r"Composición híbrida", "Hybrid composite"),
                 (r"Carbono [Aa]luminizado (\S+)", r"\1 aluminised carbon"), (r"Carbono (\d+ ?K)\b", r"\1 carbon"), (r"Soft Carbono", "Soft carbon"),
                 (r"Carbono", "Carbon"), (r"Doble Patrón Hexagonal", "double hexagonal pattern"), (r"Goma dura", "Hard rubber"), (r"Goma media-dura", "Medium-hard rubber"),
                 (r"Goma media", "Medium rubber"), (r"EVA media", "Medium EVA"), (r"EVA negra", "Black EVA"), (r"Rugosa 3D", "3D rough"), (r"Rugosa", "Rough"), (r"Lisa", "Smooth")]:
        t = re.sub(a, b, t)
    return t

def nucleo(g):
    g = g.strip()
    g = {"Dura": "Goma dura", "Media": "Goma media", "Media+": "Goma media-dura", "Medium+": "Goma media-dura", "EVA · media": "EVA media"}.get(g, g)
    g = re.sub(r"(?i)\bmulti ?eva\b", "MultiEVA", g)
    g = re.sub(r"(?i)\beva\b", "EVA", g)
    g = re.sub(r"(?i)hardeva", "Hard EVA", g)
    g = re.sub(r"(?i)softeva", "Soft EVA", g)
    return g

def peso(s):
    n = [int(x) for x in re.findall(r"\d{3}", s)]
    return [n[0], n[-1]] if n else None

def txt_peso(p, lang):
    a, b = p
    if a == b: return f"{a} g"
    return f"entre {a} y {b} g" if lang == "es" else f"{a} to {b} g"

def frases(d):
    h = d["handle"]; f = d["forma"]; a, b = d["peso"]; avg = (a + b) / 2
    bal = d["_bal"]; mat_cara = d.get("cara"); g = d.get("nucleo", ""); sup = d.get("_sup", ""); niv = d["_niv"]
    es, en = [], []
    # 1. la forma
    F = {"diamante": (["Diamante: el peso y el punto dulce se van hacia arriba, donde se remata.", "Forma de diamante. La zona buena está en la parte alta: está hecha para atacar.", "Diamante. Más pegada arriba y menos margen cuando la bola te pilla baja."],
                      ["Diamond: weight and sweet spot move up the head, where you smash.", "Diamond shape. The sweet spot sits high: it's built to attack.", "Diamond. More punch up top and less margin when the ball catches you low."]),
         "redonda": (["Redonda: punto dulce grande y centrado. Es la forma que más perdona.", "Forma redonda. Control antes que pegada.", "Redonda. Perdona más cuando no le das justo en el centro."],
                     ["Round: a big, central sweet spot. It's the most forgiving shape.", "Round shape. Control before power.", "Round. It forgives more when you don't hit dead centre."]),
         "lágrima": (["Lágrima: a medio camino entre la redonda y el diamante.", "Forma de lágrima. Algo de pegada arriba sin perder el control.", "Lágrima. Para el que hace un poco de todo."],
                     ["Teardrop: halfway between round and diamond.", "Teardrop shape. Some punch up top without losing control.", "Teardrop. For players who do a bit of everything."]),
         "geométrica": (["Forma geométrica: una cabeza de líneas rectas, distinta al diamante de siempre."], ["Geometric shape: a head with straight lines, different from the classic diamond."])}[f]
    i = (zlib.crc32(h.encode())) % len(F[0]); es.append(F[0][i]); en.append(F[1][i])
    # 2. peso y balance
    if bal:
        f_es, f_en, cat = bal
        imp = {3: (" El peso arriba ayuda en el remate.", " Weight up top helps on the smash."), 2.5: ("", ""), 2: (" Ni arriba ni abajo.", " Neither head-heavy nor head-light."),
               1.5: (" Se mueve rápido en la red.", " It moves quickly at the net."), 1: (" El peso cerca de la mano: se mueve rápido.", " Weight close to the hand: it moves quickly.")}[cat]
        es.append(f"Pesa {txt_peso(d['peso'], 'es')}, con {f_es}.{imp[0]}")
        en.append(f"It weighs {txt_peso(d['peso'], 'en')}, with {f_en}.{imp[1]}")
    else:
        es.append(f"Pesa {txt_peso(d['peso'], 'es')}. La tienda no publica el balance.")
        en.append(f"It weighs {txt_peso(d['peso'], 'en')}. The shop doesn't publish the balance.")
    if avg <= 352: es[-1] += " Es ligera."; en[-1] += " It's light."
    elif avg >= 368: es[-1] += " Peso de competición."; en[-1] += " Competition weight."
    # 3. materiales
    partes_es, partes_en = [], []
    gen = lambda x: (x[0].lower() + x[1:]).replace("Vidrio", "vidrio") if re.match(r"(Fibra|Carbono|Composición|Goma|Carbon fibre|Fibreglass|Hybrid composite|Hard rubber|Medium|Aluminised)", x) else x
    if mat_cara: partes_es.append(f"cara de {gen(mat_cara)}"); partes_en.append(f"{gen(en_material(mat_cara))} face")
    if g: partes_es.append(("núcleo de " if g.startswith("Goma") else "núcleo ") + gen(g)); partes_en.append(f"{gen(en_material(g))} core")
    if sup: partes_es.append(f"superficie {sup[0]}"); partes_en.append(f"{sup[1]} surface")
    if partes_es:
        s_es = ", ".join(partes_es[:-1]) + (" y " if len(partes_es) > 1 else "") + partes_es[-1]
        s_en = ", ".join(partes_en[:-1]) + (" and " if len(partes_en) > 1 else "") + partes_en[-1]
        es.append(s_es[0].upper() + s_es[1:] + "."); en.append(s_en[0].upper() + s_en[1:] + ".")
    extra = ("", "")
    cara = (mat_cara or "").lower()
    if "vidrio" in cara and "aluminizada" not in cara: extra = (" La fibra de vidrio la hace más flexible y cómoda.", " Fibreglass makes it more flexible and comfortable.")
    elif re.search(r"soft|blanda|s-eva", g, re.I): extra = (" Goma blanda: más salida de bola en los golpes suaves.", " Soft rubber: more ball exit on gentle shots.")
    elif re.search(r"\bhard|^goma dura$|h-eva", g, re.I): extra = (" Goma dura: más control cuando le pegas fuerte.", " Hard rubber: more control when you hit hard.")
    if d.get("_tacto"): extra = (extra[0] + f" La tienda habla de tacto {d['_tacto'][0].lower()}.", extra[1] + f" The shop describes the feel as {d['_tacto'][1].lower()}.")
    if es and extra[0]: es[-1] += extra[0]; en[-1] += extra[1]
    # para ti si / mejor otra si (varias formas de decirlo, para que las fichas no se repitan)
    ataque = f in ("diamante", "geométrica")
    k = "ataque" if ataque else f
    SI = {
     ("A", "ataque"): [("Tienes técnica, atacas mucho y quieres cerrar los puntos por arriba.", "You have the technique, attack a lot and want to finish points overhead."),
                      ("Juegas a buen nivel y te gusta terminar el punto con el remate.", "You play at a good level and like to finish the point with a smash."),
                      ("Subes a la red a definir y quieres que la pala empuje.", "You go to the net to finish and want the racket to drive the ball.")],
     ("A", "lágrima"): [("Juegas a buen nivel y quieres una pala que responda en ataque y en defensa.", "You play at a good level and want a racket that works in attack and defence."),
                       ("Tienes un juego completo y no quieres renunciar ni al control ni a la pegada.", "You have an all-round game and won't give up control or power."),
                       ("Pasas de defender a atacar en el mismo punto y quieres una pala para las dos cosas.", "You switch from defence to attack in the same point and want a racket for both.")],
     ("A", "redonda"): [("Juegas a buen nivel y ganas los puntos con control y paciencia.", "You play at a good level and win points with control and patience."),
                       ("Construyes el punto desde atrás y quieres precisión.", "You build the point from the back and want precision."),
                       ("Eres más de colocar que de rematar.", "You'd rather place the ball than smash it.")],
     ("I", "ataque"): [("Juegas con regularidad y quieres más pegada por arriba.", "You play regularly and want more punch up top."),
                      ("Ya tienes golpes y quieres empezar a atacar más.", "You've got your strokes and want to start attacking more.")],
     ("I", "lágrima"): [("Juegas con regularidad y haces un poco de todo.", "You play regularly and do a bit of everything."),
                       ("Ya tienes golpes y quieres una pala que valga para todo.", "You've got your strokes and want a racket for everything.")],
     ("I", "redonda"): [("Juegas con regularidad y quieres control y comodidad.", "You play regularly and want control and comfort."),
                       ("Ya tienes golpes y prefieres colocar a pegar.", "You've got your strokes and prefer placing to hitting.")],
     ("N", "ataque"): [("Estás empezando y quieres una pala fácil de llevar.", "You're starting out and want an easy racket."), ("Juegas de vez en cuando y quieres algo cómodo y sin complicaciones.", "You play now and then and want something comfortable and simple.")],
     ("N", "lágrima"): [("Estás empezando y quieres una pala fácil de llevar.", "You're starting out and want an easy racket."), ("Juegas de vez en cuando y quieres algo cómodo y sin complicaciones.", "You play now and then and want something comfortable and simple.")],
     ("N", "redonda"): [("Estás empezando y quieres una pala fácil, que perdone.", "You're starting out and want an easy, forgiving racket."), ("Juegas de vez en cuando y quieres algo cómodo y sin complicaciones.", "You play now and then and want something comfortable and simple.")],
    }
    NO = {
     "N": [("Ya compites o buscas una pala de gama alta.", "You already compete or want a high-end racket."), ("Ya juegas a buen nivel y quieres más prestaciones.", "You already play at a good level and want more performance.")],
     "I": [("Estás empezando de cero o compites a alto nivel.", "You're a complete beginner or compete at a high level."), ("Compites a alto nivel y buscas una pala más exigente.", "You compete at a high level and want a more demanding racket.")],
     "ataque": [("Estás empezando o tu juego es defender desde el fondo.", "You're starting out or your game is defending from the back."), ("Tu juego es aguantar desde atrás y esperar el error.", "Your game is hanging in from the back and waiting for the error."), ("Buscas una pala que perdone los golpes descentrados.", "You want a racket that forgives off-centre hits.")],
     "lágrima": [("Quieres una pala muy especialista: solo control o solo pegada.", "You want a specialist racket: pure control or pure power."), ("Buscas la máxima pegada o el máximo control, sin términos medios.", "You want maximum power or maximum control, nothing in between.")],
     "redonda": [("Buscas pegada fácil por arriba.", "You want easy power overhead."), ("Quieres rematar fuerte sin esfuerzo.", "You want to smash hard without effort.")],
    }
    si = elige(h, SI[(niv, k)], 1)
    no = elige(h, NO[niv] if niv in ("N", "I") else NO[k], 2)
    if avg <= 352: si = (si[0] + " Sin cargar el brazo.", si[1] + " Without tiring your arm.")
    if avg >= 368 and niv != "N": no = (no[0] + " También si buscas algo ligero.", no[1] + " Also if you want something light.")
    return {"es": es, "en": en}, {"es": si[0], "en": si[1]}, {"es": no[0], "en": no[1]}

def main():
    filas = [l.rstrip("\n").split("|") for l in ORIGEN.read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")]
    salida, slugs = [], set()
    for c in filas:
        h, titulo, vendor, pvp, F, P, N, marco, cara, goma, sup, bal, mm, tac, col, gen = c
        if h in MANUALES or h in OCULTAS: continue
        forma = FORMA[F]; pp = peso(P)
        marca = MARCA.get(vendor, vendor)
        t = re.sub(r"\s*\(Exclusiva PadelPROShop\)\s*", " ", titulo).strip()
        exclusiva = "Exclusiva PadelPROShop" in titulo
        jugador = JUGADOR_HANDLE.get(h) or next((v for k, v in JUGADORES.items() if k in t), "")
        modelo = PREFIJO.sub("", t)
        for k in JUGADORES:
            modelo = modelo.replace(" by " + k, "").replace(" " + k, "")
        modelo = re.sub(r"\s+", " ", modelo).strip()
        versiones = None
        if h in JUNTAR:
            _, modelo, v_es, v_en = JUNTAR[h]; versiones = {"es": v_es, "en": v_en}
            jugador = JUGADOR_EN_GRUPO.get(h, jugador)
        s = slug(f"{marca} {modelo}")
        while s in slugs: s += "-2"
        slugs.add(s)
        w = BAL.get(bal)
        bmm = 0
        m = re.match(r"(\d\d)[,.](\d)cm|(\d{3})mm", mm or "")
        if m: bmm = int(m.group(1) + m.group(2)) if m.group(1) else int(m.group(3))
        if w:
            bal_txt = ({"es": f"≈ {bmm/10:g} cm · ".replace(".", ",") + w[0].lower(), "en": f"≈ {bmm/10:g} cm · " + w[1].lower()} if bmm else {"es": w[0], "en": w[1]})
            bal_cat = w[2]; bal_est = False
        elif bmm:
            bal_txt = {"es": f"≈ {bmm/10:g} cm".replace(".", ","), "en": f"≈ {bmm/10:g} cm"}
            bal_cat = 3 if bmm >= 265 else 2.5 if bmm >= 258 else 2 if bmm >= 250 else 1.5; bal_est = False
        else:
            bal_txt = {"es": "No publicado", "en": "Not published"}; bal_cat = BAL_FORMA[forma]; bal_est = True
        supl = sup.strip()
        sup_pair = None
        if supl:
            if supl.lower().startswith("rugosa"): sup_pair = (supl.lower() if supl.lower() != "rugosa 3d" else "rugosa 3D", en_material(supl).lower().replace("3d", "3D"))
            elif supl.lower() == "lisa": sup_pair = ("lisa", "smooth")
            else: sup_pair = (supl, supl)
        t_pair = TACTO.get(tac)
        d = {"id": s, "slug": s, "marca": marca, "modelo": modelo, "jugador": jugador, "forma": forma, "peso": pp,
             "balance_mm": bmm, "balance": bal_txt, "bal_cat": bal_cat, "bal_estimado": bal_est,
             "marco": {"es": marco, "en": en_material(marco)} if marco else None,
             "cara": {"es": cara, "en": en_material(cara)} if cara else None,
             "nucleo": {"es": nucleo(goma), "en": en_material(nucleo(goma))} if goma else None,
             "rugosidad": {"es": sup_pair[0][0].upper() + sup_pair[0][1:], "en": sup_pair[1][0].upper() + sup_pair[1][1:]} if sup_pair else None,
             "tacto": {"es": t_pair[0], "en": t_pair[1]} if t_pair else None,
             "nivel": {"es": NIVEL[N][0], "en": NIVEL[N][1]}, "estilo": {"es": ESTILO[forma][0], "en": ESTILO[forma][1]},
             "coleccion": col, "versiones": versiones, "exclusiva": exclusiva,
             "precio": float(pvp), "handle": h, "fuentes": {"es": "PadelPROShop", "en": "PadelPROShop"}, "auto": True}
        cm_es, cm_en = f"{bmm/10:g}".replace(".", ","), f"{bmm/10:g}"
        if w and bmm: bf = (f"balance {w[0].lower()} (unos {cm_es} cm)", f"a {w[1].lower()} balance (about {cm_en} cm)", w[2])
        elif w: bf = (f"balance {w[0].lower()}", f"a {w[1].lower()} balance", w[2])
        elif bmm: bf = (f"un balance de unos {cm_es} cm", f"a balance of about {cm_en} cm", bal_cat)
        else: bf = None
        d["_bal"] = bf; d["_sup"] = sup_pair; d["_niv"] = N; d["_tacto"] = t_pair
        texto, si, no = frases({**d, "cara": cara, "nucleo": nucleo(goma) if goma else ""})
        if versiones:
            texto["es"].append("Hay varias versiones de diseño con las mismas especificaciones.")
            texto["en"].append("It comes in several designs with the same specs.")
        d.update(texto=texto, si=si, no=no)
        for k in ("_bal", "_sup", "_niv", "_tacto"): d.pop(k, None)
        salida.append({k: v for k, v in d.items() if v not in (None, "", False) or k in ("balance_mm", "bal_estimado")})
    dest = RAIZ / "datos/palas-catalogo.json"
    dest.write_text(json.dumps({"_nota": f"Generado con herramientas/palas_desde_catalogo.py desde {ORIGEN.name}. No editar a mano: para retocar una pala, pásala a datos/palas.json.",
                                "palas": salida}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(salida)} palas -> {dest.relative_to(RAIZ)}")

if __name__ == "__main__":
    main()
