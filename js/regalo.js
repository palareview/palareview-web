/* PalaReview: buscador de regalos (/regalo/, /en/gift-finder/).
   Luis, 11/12: cuatro preguntas (para quién, qué le regalas, cuánto juega, cuánto te quieres gastar) y tres palas.
   Ropa, paleteros y palas junior van al recomendador de regalos de PadelPROShop con BOLAPADEL ya puesto.
   «Sorpréndeme»: las palas de los jugadores, de más valor a menos. No guarda nada: ni cookies ni localStorage. */
{
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const caja = $('#regalo'), fin = $('#rgfin'), dEl = $('#pr-datos'), tEl = $('#rg-txt');
if (caja && fin && dEl && tEl) {
  const D = JSON.parse(dEl.textContent), R = JSON.parse(tEl.textContent);
  const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const pasos = $$('.rgq', caja);
  const st = {};
  let hist = [0], lista = [], vistas = 0, sorpresa = false;

  const muestra = i => {
    pasos.forEach((s, k) => s.hidden = k !== i);
    fin.hidden = i !== -1;
    const h = i === -1 ? fin.querySelector('h2') : pasos[i] && pasos[i].querySelector('h2');
    if (h) { h.tabIndex = -1; h.focus({preventScroll: true}); }
    caja.scrollIntoView({block: 'nearest', behavior: 'smooth'});
  };

  // ---------- qué palas: las de más valor que encajan, una marca por cada tres
  const NIVEL = {
    empiezo: p => !p.adv && !p.duro,
    intermedio: p => !p.exp,
    avanzado: p => !p.ini,
    nose: p => !p.duro && !p.exp && p.forma !== 'diamante',
  };
  const GASTO = {'100': x => x < 100, '200': x => x >= 100 && x < 200, mas: x => x >= 200, igual: () => true};
  const puntos = p => {
    let s = (p.prioN || 0) * 40;
    if (st.nivel === 'empiezo') s -= p.pow * .2;
    if ((st.nivel === 'intermedio' || st.nivel === 'nose') && !p.adv && !p.ini) s += 15;
    if (st.nivel === 'avanzado' && p.adv) s += 15;
    if (st.para === 'ella') { if (p.ella) s += 30; s += Math.max(0, 365 - p.avg) * .8; }   // las de mujer y las más ligeras, primero
    return s;
  };
  const variadas = l => {   // en cada tanda de tres, sin repetir marca si se puede
    const out = [], resto = l.slice();
    while (resto.length) {
      const usadas = new Set();
      for (let k = 0; k < 3 && resto.length; k++) {
        const i = resto.findIndex(p => !usadas.has(p.marca));
        const p = resto.splice(i < 0 ? 0 : i, 1)[0];
        out.push(p); usadas.add(p.marca);
      }
    }
    return out;
  };
  const palasRegalo = () => {
    const base = D.palas.filter(p => p.hay && (st.para !== 'el' || !p.ella));
    const ord = l => variadas(l.sort((a, b) => puntos(b) - puntos(a) || b.prio - a.prio));
    const g = GASTO[st.gasto] || GASTO.igual, n = NIVEL[st.nivel] || NIVEL.nose;
    let l = base.filter(p => n(p) && g(p.precio));
    if (l.length) return [ord(l), ''];
    l = base.filter(p => g(p.precio));   // nunca vacío: primero se suelta el nivel…
    if (l.length) return [ord(l), ''];
    // …y si no hay nada en ese presupuesto, las más cercanas a él
    const lim = {'100': 100, '200': 150, mas: 200}[st.gasto] || 0;
    l = base.filter(n).sort((a, b) => Math.abs(a.precio - lim) - Math.abs(b.precio - lim)).slice(0, 12);
    return [ord(l), R.res_aviso];
  };
  const palasSorpresa = () => {
    const l = D.palas.filter(p => p.hay && p.jug && (st.para === 'ella' ? p.ella : !p.ella)).sort((a, b) => b.prio - a.prio);
    return [variadas(l), ''];
  };

  // ---------- pintar
  const img = p => p.foto ? `<img src="${esc(p.foto)}" alt="${esc(p.alt)}" loading="lazy" decoding="async">` : '';
  const buy = p => p.buy.replace('utm_campaign=fichas', 'utm_campaign=regalo');
  const precio = p => `<span class="pw" data-h="${esc(p.h || '')}">${p.pvpTxt ? `<s>${esc(p.pvpTxt)}</s>` : ''}<span class="pr">${esc(p.precioTxt)}</span><small>${esc(D.txt.conCod)}</small></span>`;
  const tarjeta = p => `<article class="rc"><a class="draw" href="${esc(p.url)}" aria-label="${esc(D.txt.ficha)} ${esc(p.name)}">${img(p)}</a><div style="display:grid;gap:8px"><div><p class="br">${esc(p.marca)}</p><h3><a href="${esc(p.url)}">${esc(p.modelo)}</a></h3>${p.jug ? `<p class="jg">${esc(D.txt.deJug.replace('{}', p.jug))}</p>` : ''}<p class="mt">${esc(p.formaTxt)} · ${esc(p.pesoTxt)}${p.matTxt ? ' · ' + esc(p.matTxt) : ''}</p></div><div class="rb">${precio(p)}<a class="buy sm" href="${esc(buy(p))}" target="_blank" rel="sponsored noopener">${D.txt.ver}</a></div></div></article>`;
  const otraVez = `<button type="button" class="ghost rgotra">${esc(R.otra)}</button>`;

  const resultados = () => {
    let aviso;
    [lista, aviso] = sorpresa ? palasSorpresa() : palasRegalo();
    vistas = 3;
    fin.innerHTML = `<h2>${esc(sorpresa ? R.res_sor : R.res_h)}</h2><p class="sub">${esc(aviso || (sorpresa ? '' : R.porque[st.nivel] || R.porque.nose))}</p>`
      + `<div class="res rgres">${lista.slice(0, vistas).map(tarjeta).join('')}</div>`
      + `<p class="rgbot"><button type="button" class="ghost" id="rgmas"${lista.length > vistas ? '' : ' hidden'}>${esc(R.res_mas)}</button> <button type="button" class="rgat">← ${esc(document.documentElement.lang === 'en' ? 'Back' : 'Atrás')}</button> ${otraVez}</p>`
      + `<p class="note">${esc(R.aff)}</p>`;
    muestra(-1);
  };
  const tienda = k => {
    fin.innerHTML = `<h2>${esc(R.tienda_h[k])}</h2><p class="sub">${esc(R.tienda_x[k])}</p>`
      + `<p class="rgbot"><a class="buy" href="${esc(R.tiendas[k])}" target="_blank" rel="sponsored noopener">${esc(R.tienda_b)}</a> `
      + (k === 'peque' ? '' : `<button type="button" class="ghost" id="rgpala">${esc(R.o_pala)}</button> `)
      + `<button type="button" class="rgat">← ${esc(document.documentElement.lang === 'en' ? 'Back' : 'Atrás')}</button></p>`
      + `<p class="note">${esc(R.aff)}</p>`;
    muestra(-1);
  };

  const idx = q => pasos.findIndex(s => s.dataset.q === q);
  const ir = i => { hist.push(i); muestra(i); };
  caja.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.classList.contains('rgat')) {   // atrás
      hist.pop(); const i = hist.length ? hist[hist.length - 1] : 0; if (!hist.length) hist = [0];
      muestra(i); return;
    }
    if (b.classList.contains('rgotra')) { hist = [0]; muestra(0); return; }
    if (b.id === 'rgmas') {
      const desde = vistas; vistas += 3;
      $('.rgres', fin).insertAdjacentHTML('beforeend', lista.slice(desde, vistas).map(tarjeta).join(''));
      b.hidden = vistas >= lista.length; return;
    }
    if (b.id === 'rgpala') { st.que = 'pala'; sorpresa = false; ir(idx('nivel')); return; }
    const sec = b.closest('.rgq'); if (!sec || !b.dataset.v) return;
    const q = sec.dataset.q, v = b.dataset.v; st[q] = v;
    $$('button[data-v]', sec).forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    if (q === 'para') { if (v === 'peque') { hist.push(-1); tienda('peque'); } else ir(idx('que')); return; }
    if (q === 'que') {
      sorpresa = v === 'sorpresa';
      if (v === 'ropa' || v === 'acc') { hist.push(-1); tienda(v); }
      else if (sorpresa) { hist.push(-1); resultados(); }
      else ir(idx('nivel'));
      return;
    }
    if (q === 'nivel') { ir(idx('gasto')); return; }
    if (q === 'gasto') { hist.push(-1); resultados(); }
  });
}
}
