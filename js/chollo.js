/* PalaReview: chollo del día y rebajas de hoy (/chollo-del-dia/, /en/deal-of-the-day/).
   Con los precios de hoy (js/precios.js los deja en window.PR_PRECIOS) y la fecha de Madrid:
   - rebajas = palas con stock y PVP mayor que el precio de venta, de más a menos ahorro con BOLAPADEL (PVP − precio con el código);
   - chollo  = una de las 7 primeras, rotando por días (igual que p_chollo() en construir.py);
   - debajo, el resto, de 12 en 12.
   Si los precios no se han podido comprobar hoy, no se enseña ningún precio ni ahorro. No guarda nada. */
{
const H = document.documentElement;
const box = document.getElementById('chollo');
const grid = document.getElementById('ofertas');
const txtEl = document.getElementById('ch-txt');
if (box && grid && txtEl) {
  const T = JSON.parse(txtEl.textContent);
  const lang = H.lang, DESC = 10, POOL = 7, TANDA = 12;
  const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const eur = n => {
    const r = Math.round(n * 100) / 100;
    const s = Number.isInteger(r) ? r.toLocaleString('en-US') : r.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2});
    return lang === 'es' ? s.replace(/,/g, 'X').replace(/\./g, ',').replace(/X/g, '.') + ' €' : '€' + s;
  };
  const final = venta => Math.floor((Math.round(venta * 100) * (100 - DESC) + 99) / 100) / 100;   // igual que construir.py
  const hoy = () => new Intl.DateTimeFormat('en-CA', {timeZone: 'Europe/Madrid'}).format(new Date());   // AAAA-MM-DD
  const diaN = f => { const [a, m, d] = f.split('-').map(Number); return Math.round(Date.UTC(a, m - 1, d) / 864e5); };
  const fechaTxt = f => { const [, m, d] = f.split('-').map(Number); return T.fecha.replace('{d}', d).replace('{m}', T.meses[m - 1]); };
  const k = s => box.querySelector(`[data-k="${s}"]`);
  const items = [...grid.querySelectorAll('.ofe')];
  const mas = document.getElementById('masof'), cuenta = document.getElementById('ofcuenta');
  let orden = items.filter(x => !x.hasAttribute('data-cho')), vistas = TANDA;

  const muestra = () => {
    orden.forEach((x, i) => { x.hidden = i >= vistas; });
    if (mas) mas.hidden = orden.length <= vistas;
  };
  if (mas) mas.addEventListener('click', () => { vistas += TANDA; muestra(); });

  // la caja del chollo, con los datos de su tarjeta (enlaces, foto, nombre) y los precios de hoy
  const pintaChollo = (v, f, d) => {
    const c = v.x, img = c.querySelector('.mini img'), ficha = c.querySelector('a.cd').getAttribute('href');
    const fl = k('fl');
    if (fl) {
      fl.href = ficha;
      fl.innerHTML = img
        ? `<img class="foto" src="${esc(img.getAttribute('src').replace(/-p\.webp$/, '.webp'))}" alt="${esc(img.alt)}" width="640" height="640" decoding="async">`
        : c.querySelector('.mini').innerHTML;
    }
    k('nm').href = ficha; k('fi').href = ficha;
    k('br').textContent = c.querySelector('.br').textContent;
    k('nm').textContent = c.querySelector('h3').textContent;
    k('mt').textContent = c.querySelector('.mt').textContent;
    k('buy').href = c.querySelector('a.buy').href;
    const si = c.dataset.si || '';
    k('si').textContent = si; k('si').hidden = !si;
    k('kick').textContent = T.cho_k.replace('{}', fechaTxt(f));
    const pct = Math.round(100 * (1 - v.fin / v.p.pvp));
    k('pz').innerHTML =
      `<p class="ahg">${esc(T.cho_ah).replace('{}', `<b>${eur(v.ah)}</b>`)}</p>` +
      `<dl class="chp"><div><dt>${esc(T.cho_pvp)}</dt><dd><s>${eur(v.p.pvp)}</s></dd></div>` +
      `<div><dt>${esc(T.cho_tienda)}</dt><dd>${eur(v.p.venta)}</dd></div>` +
      `<div class="fin"><dt>${esc(T.cho_cod)}</dt><dd><span class="pr big">${eur(v.fin)}</span> <span class="pct">${esc(T.pct.replace('{}', pct))}</span></dd></div></dl>`;
    const [a, m, dd] = d.fecha.split('-').map(Number);
    const cuando = d.hora ? (d.fecha === f ? T.hora_hoy.replace('{}', d.hora) : T.hora_dia.replace('{}', `${dd}/${m}/${a}`).replace('{}', d.hora)) : '';
    k('pn').innerHTML = T.precio_nota.replace('<span class="ph"></span>', esc(cuando)) + ' ' + esc(T.cho_exp);
  };

  const go = () => {
    const D = window.PR_PRECIOS;
    if (!D) {   // sin precios comprobados: ni precios ni ahorros
      const pz = k('pz'); if (pz) pz.innerHTML = `<p class="ahg">${esc(T.cho_viejo)}</p>`;
      const pn = k('pn'); if (pn) pn.hidden = true;
      items.forEach(x => { const a = x.querySelector('[data-k="ah"]'); if (a) a.hidden = true; });
      muestra();
      return;
    }
    const vivos = items.map(x => {
      const p = D.palas[x.dataset.h];
      if (!p || !p.hay || !(p.pvp > p.venta)) return null;
      const fin = final(p.venta);
      return {x, p, fin, ah: Math.round((p.pvp - fin) * 100) / 100};
    }).filter(Boolean).sort((a, b) => b.ah - a.ah || b.p.pvp - a.p.pvp);
    items.forEach(x => { x.hidden = true; });
    if (!vivos.length) {
      box.innerHTML = `<p class="ahg">${esc(T.cho_ninguna)}</p>`;
      orden = []; muestra();
      if (cuenta) cuenta.hidden = true;
      return;
    }
    const f = hoy(), pool = vivos.slice(0, POOL);
    const cho = pool[((diaN(f) % pool.length) + pool.length) % pool.length];
    if (k('pz')) pintaChollo(cho, f, D);
    orden = vivos.filter(v => v !== cho).map(v => {
      const a = v.x.querySelector('[data-k="ah"]');
      if (a) a.textContent = T.reb_ah.replace('{}', eur(v.ah));
      grid.appendChild(v.x);   // en el orden de hoy
      return v.x;
    });
    if (cuenta) cuenta.textContent = T.reb_sub.replace('{}', orden.length);
    vistas = TANDA;
    muestra();
  };

  if (H.dataset.preciosOk) go(); else document.addEventListener('precios', go, {once: true});
}
}
