/* PalaReview: cuenta los clics en «Comprar en PadelPROShop» con Umami (sin cookies).
   Umami ya cuenta las páginas vistas solo; aquí se añade el evento «comprar» con la pala (utm_content del enlace).
   Si Umami no ha cargado (bloqueador, «No rastrear»), no pasa nada: el enlace funciona igual. */
document.addEventListener('click', e => {
  const a = e.target.closest && e.target.closest('a[href*="padelproshop.com"], a[href*="samogrip.com"], a[href*="aceprogrip.es"]');
  if (!a || !window.umami || typeof window.umami.track !== 'function') return;
  if (a.href.includes('aceprogrip.es')) {   // spray ACE PRO GRIP: evento aparte
    try { window.umami.track('spray'); } catch (_) { /* nunca romper el clic */ }
    return;
  }
  if (a.href.includes('samogrip.com')) {   // overgrips SAMO: evento aparte, con el overgrip
    try { window.umami.track('overgrip', {og: a.dataset.og || ''}); } catch (_) { /* nunca romper el clic */ }
    return;
  }
  let pala = '';
  try { pala = new URL(a.href).searchParams.get('utm_content') || ''; } catch (_) { /* enlace raro: se cuenta sin pala */ }
  try { window.umami.track('comprar', {pala}); } catch (_) { /* nunca romper el clic */ }
});
