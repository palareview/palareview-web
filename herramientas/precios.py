#!/usr/bin/env python3
"""Pone al día los precios de las palas con los de PadelPROShop.

Lo ejecuta GitHub Actions cada día a las 9:00 y a las 17:00 (.github/workflows/precios.yml): lee el catálogo público
de la tienda (/products.json, unas 15 peticiones) y guarda en datos/precios.json, para cada handle:
  venta  precio al que la vende hoy la tienda (el más bajo de sus versiones con stock)
  pvp    precio tachado de la tienda (compare_at_price), si lo hay
  hay    si hay stock de alguna versión
Después, construir.py calcula el precio con el código BOLAPADEL (10 % sobre el de venta).
Si una pala ya no está en la tienda, se queda con su último precio y hay = false.
Solo Python estándar.
"""
import json, pathlib, sys, time, urllib.error, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "datos/precios.json"
TIENDA = "https://padelproshop.com"
UA = {"User-Agent": "PalaReview/1.0 (+https://palareview.com)"}
MINIMO = 1000   # si la tienda devuelve menos productos que esto, algo ha ido mal: no se toca nada


def get(url, intentos=5):
    for n in range(intentos):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or n == intentos - 1:
                raise
            time.sleep(int(e.headers.get("Retry-After") or 0) or 15 * (n + 1))


def eur(x):
    return round(float(x), 2) if x not in (None, "", "0.00") else None


def main():
    # rama de trabajo «colecciones-tienda»: colecciones y páginas de la tienda para el buscador de regalos (no se fusiona)
    try:
        out = RAIZ / "datos/tienda"; out.mkdir(parents=True, exist_ok=True)
        cols, n = [], 1
        while True:
            l = get(f"{TIENDA}/collections.json?limit=250&page={n}").get("collections", [])
            if not l: break
            cols += [{"handle": c["handle"], "title": c["title"], "n": c.get("products_count")} for c in l]; n += 1; time.sleep(1)
        (out / "colecciones.json").write_text(json.dumps(cols, ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception as e:
        (RAIZ / "datos/tienda/colecciones-error.txt").write_text(repr(e), encoding="utf-8")
    handles = []
    for f in ("datos/palas.json", "datos/palas-catalogo.json"):
        handles += [p["handle"] for p in json.loads((RAIZ / f).read_text(encoding="utf-8"))["palas"] if p.get("handle")]
    handles = list(dict.fromkeys(handles))

    tienda, pagina = {}, 1
    while True:
        lote = get(f"{TIENDA}/products.json?limit=250&page={pagina}")["products"]
        if not lote:
            break
        for pr in lote:
            tienda[pr["handle"]] = pr["variants"]
        pagina += 1
        time.sleep(1)
    if len(tienda) < MINIMO:
        sys.exit(f"Solo {len(tienda)} productos en la tienda: no actualizo los precios.")

    antes = json.loads(SALIDA.read_text(encoding="utf-8"))["palas"] if SALIDA.exists() else {}
    palas, faltan = {}, []
    for h in handles:
        vs = tienda.get(h)
        if not vs:
            if h in antes:
                palas[h] = {**antes[h], "hay": False}
            faltan.append(h)
            continue
        con_stock = [v for v in vs if v.get("available")]
        usar = con_stock or vs
        venta = min(eur(v["price"]) for v in usar)
        pvps = [eur(v.get("compare_at_price")) for v in usar if eur(v.get("compare_at_price"))]
        pvp = max(pvps) if pvps else None
        palas[h] = {"venta": venta, "pvp": pvp if pvp and pvp > venta else None, "hay": bool(con_stock)}

    ahora = datetime.now(ZoneInfo("Europe/Madrid"))
    hoy = ahora.date().isoformat()
    cambios = palas != antes   # si algún precio, PVP o stock ha cambiado, hay que reconstruir la web
    import os
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"cambios={'true' if cambios else 'false'}\n")
    SALIDA.write_text(json.dumps({"fecha": hoy, "hora": ahora.strftime("%H:%M"), "comprobado": ahora.isoformat(timespec="minutes"),
                                  "fuente": "padelproshop.com/products.json", "palas": palas},
                                 ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    sin = sum(1 for p in palas.values() if not p["hay"])
    print(f"{hoy} {ahora:%H:%M}: {'hay cambios' if cambios else 'sin cambios'}. {len(palas)} palas con precio ({sin} sin stock). No están en la tienda: {len(faltan)}")
    for h in faltan:
        print("  no está:", h)


if __name__ == "__main__":
    main()
