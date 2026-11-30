# PalaReview (palareview.com)

Buscador y comparador de palas de pádel de Luis González (fundador de Bola Pádel). Marca separada de Bola Pádel.
Cada ficha lleva al enlace de afiliado de Luis en PadelPROShop.

- Contexto y decisiones: documento `palareview-contexto.md` del proyecto «PalaReview» en claude.ai.
- Render de referencia: https://claude.ai/artifact/EoDhzmDf1J9XxMKAcVQem6
- Publicación: GitHub Pages desde la raíz de `main`. Dominio: palareview.com (archivo CNAME). palareview.es redirige al .com.
- **Dos idiomas: español (raíz) e inglés (/en/)**, como bolapadel.es. Todo el contenido en los dos.
- Nada se publica sin el OK de Luis.
- **La web se genera con `python3 construir.py`** (solo Python estándar). Datos en `datos/palas.json` y `datos/guias.json`, textos legales en `contenido/legales.py`, estilos en `css/sitio.css`, JS en `js/sitio.js`. No editar a mano el HTML generado (index.html, palas/, rankings/, guias/, comparar/, quienes-somos/, legales, en/, 404.html, sitemap.xml): se borra y se rehace en cada construcción. `python3 construir.py --vista-previa DIR` deja una copia con enlaces a index.html para verla en un artefacto.
- `LANZADA = False` en construir.py pone noindex en todas las páginas. El día del lanzamiento: `LANZADA = True`, construir y publicar.
- Vista previa pública para pedir opiniones (30/11, con el OK de Luis): copia de la web del 29/11 en la carpeta `vista-previa/` de main → https://palareview.com/vista-previa/ (noindex). No se pone al día sola. **El día del lanzamiento, borrar `vista-previa/` de main.**
- **Catálogo de palas**: `datos/padelproshop-AAAA-MM-DD.txt` es la ficha técnica de todas las palas 2026-2027 disponibles en PadelPROShop (sacada desde el navegador con /products.json y la tabla «Detalles del producto» de cada ficha; el espacio de trabajo no llega a padelproshop.com). `python3 herramientas/palas_desde_catalogo.py` lo convierte en `datos/palas-catalogo.json`, con textos propios ES + EN escritos a partir de los datos y las versiones de color juntadas. No editar palas-catalogo.json a mano: para retocar una pala, pásala a `datos/palas.json`, que manda sobre el catálogo.
- Palas: cada una con `handle` de PadelPROShop comprobado (lo que va tras /products/; los handles en español también valen en /en/products/). Sin handle, el botón lleva al buscador de PadelPROShop. Precios: `herramientas/precios.py` (GitHub Actions, `.github/workflows/precios.yml`, cada mañana) guarda en `datos/precios.json` el precio de venta de PadelPROShop, el PVP tachado y si hay stock. La web enseña el PVP tachado, el precio de la tienda y, en grande, el precio con BOLAPADEL (10 % sobre el de venta, también en rebajas; redondeado hacia arriba). Sin precios.json, usa el precio de los datos.
- Fichas: datos oficiales de marca y tiendas + texto propio. Nada copiado de las tiendas. Enlaces de afiliado con rel="sponsored" y aviso de afiliación visible.
- **Fondo blanco en toda la web** (Luis, 29/11: «No me gusta el fondo de color»). Sin bandas ni cajas con fondo de color: el azul, para dibujos, líneas, enlaces y la opción elegida; el amarillo, para comprar. Excepción: la portada provisional «Muy pronto» sigue azul hasta el lanzamiento.
- Tono: frases cortas, directo, cercano, español de España. Nunca «fichaje»/«fichar».
- Páginas legales: /aviso-legal/, /privacidad/, /cookies/ y /en/legal-notice/, /en/privacy-policy/, /en/cookie-policy/ (textos en contenido/legales.py). Dicen que la web no usa cookies, ni analítica, ni formularios, y que el buscador guarda las respuestas en el navegador. **Si se añade analítica, newsletter, formularios, vídeos incrustados o cualquier cookie, actualizar privacidad y cookies antes de publicarlo (y la fecha).**
- Huecos legales sin rellenar: `<mark class="pend" data-k="nif|dom|mail">`. No publicar con huecos.
- Fuentes: Barlow y Barlow Condensed servidas desde /fonts (css/fuentes.css). No enlazar Google Fonts: enviaría la IP de cada visitante a Google y la política de privacidad dice que no.
