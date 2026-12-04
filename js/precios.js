/* PalaReview: precios al día.
   GitHub Actions comprueba los precios de PadelPROShop cada día a las 9:00 y a las 17:00 (Luis, 2/12) y los deja en datos/precios.json.
   Este script los lee al abrir la página y pone al día cada precio (marcado con data-h = handle de la tienda).
   Si los precios tienen más de 18 horas (de 17:00 a 9:00 van 16; si falta una comprobación), no se enseñan: se manda a mirar la tienda.
   Mismo dominio: no sale nada hacia terceros. */
{
const H = document.documentElement;
const url = H.dataset.precios;
const lang = H.lang;
const txtEl = document.getElementById('pr-ptxt');
if (url && txtEl) {
  const T = JSON.parse(txtEl.textContent);
  const MAX = 18 * 3600 * 1000;
  const DESC = 10;   // % del código BOLAPADEL sobre el precio de venta
  const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const eur = n => {
    const r = Math.round(n * 100) / 100;
    let s = Number.isInteger(r) ? r.toLocaleString('en-US') : r.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2});
    return lang === 'es' ? s.replace(/,/g, 'X').replace(/\./g, ',').replace(/X/g, '.') + ' €' : '€' + s;
  };
  const final = venta => Math.floor((Math.round(venta * 100) * (100 - DESC) + 99) / 100) / 100;   // igual que construir.py
  const hoyMadrid = () => new Intl.DateTimeFormat('en-CA', {timeZone: 'Europe/Madrid'}).format(new Date());
  let datos = null, viejo = false;

  const pinta = (root = document) => {
    root.querySelectorAll('.pw[data-h]').forEach(el => {
      if (viejo) { el.innerHTML = `<small>${esc(T.sin_precio)}</small>`; return; }
      const p = datos && datos.palas[el.dataset.h];
      if (!p) return;
      const pvp = p.pvp && p.pvp > p.venta ? p.pvp : null;
      const fila = el.closest('[data-precio]');   // tarjeta de /palas/ o fila de un ranking: para ordenar por precio
      if (fila) { fila.dataset.precio = final(p.venta); fila.dataset.hay = p.hay ? '1' : '0'; }
      el.innerHTML = `${pvp ? `<s>${eur(pvp)}</s>` : ''}<span class="pr">${eur(final(p.venta))}</span><small>${esc(T.con_cod)}</small>`;
    });
    root.querySelectorAll('.precios[data-h]').forEach(el => {
      if (viejo) { el.innerHTML = `<p class="pv">${esc(T.sin_precio_f)}</p>`; return; }
      const p = datos && datos.palas[el.dataset.h];
      if (!p) return;
      const pvp = p.pvp && p.pvp > p.venta ? p.pvp : null, fin = final(p.venta);
      const [a, m, d] = datos.fecha.split('-').map(Number);
      const cuando = datos.hora ? (datos.fecha === hoyMadrid() ? T.hora_hoy.replace('{}', datos.hora)
        : T.hora_dia.replace('{}', lang === 'es' ? `${d}/${m}/${a}` : `${d}/${m}/${a}`).replace('{}', datos.hora)) : '';
      el.innerHTML =
        `<p class="pv">${pvp ? `${esc(T.pvp_l)} <s>${eur(pvp)}</s> · ` : ''}${esc(T.en_tienda)} ${eur(p.venta)}</p>` +
        `<p class="fin"><span class="pr big">${eur(fin)}</span> <span class="dc">${esc(T.con_codigo)}</span></p>` +
        (pvp ? `<p class="ah">${esc(T.ahorras.replace('{}', eur(Math.round((pvp - fin) * 100) / 100)))}</p>` : '') +
        (p.hay ? '' : `<p class="ago">${esc(T.agotada)}</p>`) +
        `<p class="pn">${T.precio_nota.replace('<span class="ph"></span>', esc(cuando))}</p>`;
    });
  };

  const caduco = iso => !iso || isNaN(Date.parse(iso)) || Date.now() - Date.parse(iso) > MAX;

  fetch(url, {cache: 'no-store'})
    .then(r => r.ok ? r.json() : Promise.reject())
    .then(d => { datos = d; viejo = caduco(d.comprobado); })
    .catch(() => { viejo = true; })   // si no se puede leer el archivo, no se enseña ningún precio sin comprobar
    .finally(() => {
      window.PR_PRECIOS = viejo ? null : datos;   // para el chollo del día (js/chollo.js): solo precios comprobados
      pinta();
      // para ordenar por precio solo con precios comprobados (rankings)
      H.dataset.preciosOk = viejo ? '0' : '1';
      document.dispatchEvent(new CustomEvent('precios'));
      // el buscador y el comparador pintan tarjetas después: se ponen al día al aparecer
      new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(n => { if (n.nodeType === 1) pinta(n.parentNode || n); })))
        .observe(document.body, {childList: true, subtree: true});
    });
}
}
