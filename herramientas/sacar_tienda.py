#!/usr/bin/env python3
"""Saca de PadelPROShop la lista de todas las palas y la ficha técnica de las que se pidan.

Luis (4/12): «Tienen que estar todas, es pura lógica» (todas las palas que vende la tienda, no solo 2026 y 2027).
El espacio de trabajo no llega a padelproshop.com; GitHub Actions sí. Este script lo lanza precios.py en una rama de trabajo
(gh workflow run precios.yml --ref <rama>) y deja:
  datos/tienda/palas.json   todas las palas de la tienda: handle, título, marca, tipo, etiquetas, variantes (precio, PVP, stock)
  datos/tienda/fichas.json  para cada handle de datos/tienda/pedir.txt, la tabla «Detalles del producto» de su página
No guarda la descripción de la tienda (no se copia nada). Solo Python estándar.
"""
import html, json, pathlib, re, sys, time, urllib.error, urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DIR = RAIZ / "datos/tienda"
TIENDA = "https://padelproshop.com"
UA = {"User-Agent": "PalaReview/1.0 (+https://palareview.com)"}
LIMITE = 780   # segundos: precios.yml tiene 20 minutos en total


def get(url, intentos=5, crudo=False):
    for n in range(intentos):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                b = r.read()
                return b.decode("utf-8", "replace") if crudo else json.loads(b)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or n == intentos - 1:
                raise
            time.sleep(int(e.headers.get("Retry-After") or 0) or 10 * (n + 1))


def texto(s):
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<br\s*/?>|</(p|li|tr|div|dt|dd|th|td|h\d)>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    return "\n".join(x for x in (re.sub(r"[ \t\xa0]+", " ", l).strip() for l in s.splitlines()) if x)


def tabla(pagina):
    """La tabla de detalles: pares (campo, valor) de <tr><th|td>…</th|td><td>…</td></tr> o de <dt>…</dt><dd>…</dd>, cerca de «Detalles»."""
    i = pagina.find("Detalles del producto")
    if i < 0: i = pagina.find("Detalles")
    trozo = pagina[i:i + 30000] if i >= 0 else ""
    pares = re.findall(r"<tr[^>]*>\s*<t[hd][^>]*>(.*?)</t[hd]>\s*<td[^>]*>(.*?)</td>", trozo, flags=re.S | re.I)
    pares += re.findall(r"<dt[^>]*>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>", trozo, flags=re.S | re.I)
    pares = [(texto(a), texto(b)) for a, b in pares]
    return [[a, b] for a, b in pares if a and len(a) < 60], texto(trozo[:12000])


def main():
    t0 = time.time()
    DIR.mkdir(parents=True, exist_ok=True)
    todo, pagina = [], 1
    while True:
        lote = get(f"{TIENDA}/products.json?limit=250&page={pagina}")["products"]
        if not lote: break
        todo += lote; pagina += 1; time.sleep(1)
    palas = [{"handle": p["handle"], "titulo": p["title"], "marca": p.get("vendor"), "tipo": p.get("product_type"), "tags": p.get("tags"),
              "creado": p.get("created_at", "")[:10], "publicado": p.get("published_at", "")[:10],
              "variantes": [{"t": v.get("title"), "precio": v.get("price"), "pvp": v.get("compare_at_price"), "hay": v.get("available")} for v in p.get("variants", [])],
              "foto": (p.get("images") or [{}])[0].get("src")}
             for p in todo if "pala" in (p.get("product_type") or "").lower()]
    (DIR / "palas.json").write_text(json.dumps({"productos": len(todo), "palas": palas}, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"sacar_tienda: {len(todo)} productos, {len(palas)} palas")
    pedir = DIR / "pedir.txt"
    if not pedir.exists(): return
    fichas_f = DIR / "fichas.json"
    fichas = json.loads(fichas_f.read_text(encoding="utf-8")) if fichas_f.exists() else {}
    muestra = "--muestra" in sys.argv or (DIR / "muestra").exists()
    for h in [l.strip() for l in pedir.read_text().splitlines() if l.strip()]:
        if h in fichas: continue
        if time.time() - t0 > LIMITE: print("sacar_tienda: me paro por tiempo; quedan fichas"); break
        try:
            pg = get(f"{TIENDA}/products/{h}", crudo=True)
        except Exception as e:
            fichas[h] = {"error": str(e)}; continue
        filas, plano = tabla(pg)
        fichas[h] = {"tabla": filas}
        if muestra: fichas[h]["plano"] = plano[:4000]
        time.sleep(0.7)
    fichas_f.write_text(json.dumps(fichas, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"sacar_tienda: {len(fichas)} fichas")


if __name__ == "__main__":
    main()
