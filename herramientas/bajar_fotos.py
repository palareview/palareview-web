#!/usr/bin/env python3
"""Baja la foto principal de cada pala desde PadelPROShop (con permiso de la tienda) y la guarda en img/palas/.

Lo ejecuta GitHub Actions (.github/workflows/fotos.yml): el espacio de trabajo de Claude no llega a padelproshop.com.
    python3 herramientas/bajar_fotos.py          # baja solo las que faltan
    python3 herramientas/bajar_fotos.py --todas  # vuelve a bajarlas todas

Para cada pala: https://padelproshop.com/products/<handle>.js -> primera foto (o la indicada en OTRA_FOTO),
pedida a 900 px al CDN de la tienda y guardada en WebP en dos tamaños: <handle>.webp (640 px) y <handle>-p.webp (260 px).
Las fotos se sirven desde palareview.com, nunca desde la tienda (lo dice la política de privacidad).
"""
import io, json, pathlib, sys, time, urllib.error, urllib.request
from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DEST = RAIZ / "img/palas"
OTRA_FOTO = {  # la primera foto de la tienda no vale (es de otro producto o un marcador)
    "pala-nox-at10-genuis-18k-alum-by-agustin-tapia": 1,
    "pala-joma-valkiria-flex-blue-white-2026": 1,
    "pala-starvie-black-titan-2026": 1,
}
UA = {"User-Agent": "PalaReview/1.0 (+https://palareview.com; fotos con permiso de PadelPROShop)"}

def get(url, intentos=5):
    """Descarga una URL. Si la tienda pide ir más despacio (429) o falla un momento, espera y lo reintenta."""
    for n in range(intentos):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or n == intentos - 1:
                raise
            time.sleep(int(e.headers.get("Retry-After") or 0) or 15 * (n + 1))

def guardar(img, ruta, lado):
    im = img.copy()
    im.thumbnail((lado, lado), Image.LANCZOS)
    fondo = Image.new("RGB", im.size, (255, 255, 255))
    fondo.paste(im, mask=im.split()[-1] if im.mode in ("RGBA", "LA") else None)
    fondo.save(ruta, "WEBP", quality=80, method=6)

def main():
    todas = "--todas" in sys.argv
    DEST.mkdir(parents=True, exist_ok=True)
    handles = []
    for f in ("datos/palas.json", "datos/palas-catalogo.json"):
        handles += [p["handle"] for p in json.loads((RAIZ / f).read_text())["palas"] if p.get("handle")]
    handles = list(dict.fromkeys(handles))
    ok = fallos = 0
    for h in handles:
        grande, peque = DEST / f"{h}.webp", DEST / f"{h}-p.webp"
        if grande.exists() and peque.exists() and not todas:
            continue
        try:
            datos = json.loads(get(f"https://padelproshop.com/products/{h}.js"))
            fotos = datos.get("images") or []
            url = fotos[min(OTRA_FOTO.get(h, 0), len(fotos) - 1)]
            url = ("https:" + url) if url.startswith("//") else url
            url = url.split("?")[0] + "?width=900"
            img = Image.open(io.BytesIO(get(url)))
            img = img.convert("RGBA") if img.mode in ("P", "LA", "RGBA") else img.convert("RGB")
            guardar(img, grande, 640)
            guardar(img, peque, 260)
            ok += 1
        except Exception as e:  # una pala sin foto no para el resto
            fallos += 1
            print(f"sin foto: {h}: {e}")
        time.sleep(0.4)
    print(f"{ok} fotos nuevas, {fallos} fallos, {len(handles)} palas")

if __name__ == "__main__":
    main()
