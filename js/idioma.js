/* PalaReview en inglés: si el navegador está en español, ofrece la misma página en español
   (Luis, 30/12: Google enseña la versión inglesa a quien busca «pala review»). No redirige, no guarda y no manda nada. */
{
const l = (navigator.languages && navigator.languages[0]) || navigator.language || '';
const es = document.querySelector('link[rel="alternate"][hreflang="es"]'), a0 = document.querySelector('header a.lang');
if (/^es\b/i.test(l) && es && a0) {
  const d = document.createElement('div'); d.className = 'idi'; d.lang = 'es';
  const a = document.createElement('a'); a.href = a0.href; a.textContent = 'Ver esta página en español →';
  d.append(a); document.body.prepend(d);
}
}
