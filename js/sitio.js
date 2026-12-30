/* PalaReview: buscador, filtros de la rejilla y comparador. Sin cookies: solo guarda las respuestas del buscador en el navegador (localStorage). */
{
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const datosEl = $('#pr-datos');
const D = datosEl ? JSON.parse(datosEl.textContent) : null;
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

/* dibujo de la pala: el mismo que hace construir.py (los agujeros vienen de <g id="agujeros"> de la página) */
const SH = {'redonda':[140,78,80,92,40,70], 'lágrima':[120,70,68,110,36,62], 'híbrida':[108,58,58,118,34,58], 'diamante':[94,42,46,130,32,52]};
const GEO_HEAD = 'M130 0L205 12L252 70L256 135L198 250L162 300L98 300L62 250L4 135L8 70L55 12Z';
const GEO_OUT = 'M130 0L205 12L252 70L256 135L198 250L162 300L152 332L152 446Q152 455 143 455L117 455Q108 455 108 446L108 332L98 300L62 250L4 135L8 70L55 12Z';
let GRIP = ''; for (let y = 342; y <= 438; y += 11) GRIP += `M108 ${y + 8}L152 ${y}`;
let uid = 0;
const imagen = (p, g) => (g ? p.fotoG : p.foto) ? `<img src="${esc(g ? p.fotoG : p.foto)}" alt="${esc(p.alt)}" loading="lazy" decoding="async">` : dibujo(p);
const dibujo = p => {
  const geo = p.forma === 'geométrica', s = SH[p.forma] || SH['lágrima'];
  const [yw, k, a, b, tw, c] = geo ? [130, 0, 0, 0, 32, 0] : s;
  const head = geo ? GEO_HEAD : `M130 0C${130+k} 0 260 ${yw-a} 260 ${yw}C260 ${yw+b} ${130+tw} ${300-c} ${130+tw} 300L${130-tw} 300C${130-tw} ${300-c} 0 ${yw+b} 0 ${yw}C0 ${yw-a} ${130-k} 0 130 0Z`;
  const out = geo ? GEO_OUT : `M130 0C${130+k} 0 260 ${yw-a} 260 ${yw}C260 ${yw+b} ${130+tw} ${300-c} ${130+tw} 300L152 332L152 446Q152 455 143 455L117 455Q108 455 108 446L108 332L${130-tw} 300C${130-tw} ${300-c} 0 ${yw+b} 0 ${yw}C0 ${yw-a} ${130-k} 0 130 0Z`;
  const sc = f => `translate(130 ${yw}) scale(${f}) translate(-130 -${yw})`, id = 'j' + (++uid), r = 16;
  const by = p.bal ? 455 - p.bal : 0;
  const ball = by ? `<circle class="bp" cx="130" cy="${by}" r="${r}"/><path class="seam" d="M${130-r*.55} ${by-r*.8}Q${130+r*.35} ${by} ${130-r*.55} ${by+r*.8}"/>` : '';
  const label = D.txt.silueta.replace('{}', p.name).replace('{}', (D.txt.formas[p.forma] || '').toLowerCase());
  return `<svg viewBox="-12 -12 284 480" role="img" aria-label="${esc(label)}"><defs><clipPath id="${id}"><path d="${head}" transform="${sc(.8)}"/></clipPath></defs><path class="fc" d="${out}"/><path class="fr" d="${head}" transform="${sc(.93)}"/><g class="ho" clip-path="url(#${id})"><use href="#agujeros"/></g><path class="gr" d="${GRIP}"/><path class="ht" d="M130 264C147 282 151 302 147 324L113 324C109 302 113 282 130 264Z"/><path class="ol" d="${out}"/>${ball}</svg>`;
};

/* ---------- buscador (portada) ----------
   Todas las palas que encajan, de 12 en 12 (Luis, 4/12: «Deberían aparecer más»). Mismo orden que lista() en construir.py. */
const precioH = p => `<span class="pw" data-h="${esc(p.h || '')}">${p.pvpTxt ? `<s>${esc(p.pvpTxt)}</s>` : ''}<span class="pr">${esc(p.precioTxt)}</span><small>${esc(D.txt.conCod)}</small></span>`;
const res = $('#res');
if (res && D) {
  const T = {defiendo: 10, todo: 50, ataco: 92};
  const TANDA = 24;
  const mas = $('#mas'), cuenta = $('#rcuenta');
  const bmarca = $('#bmarca'), bjug = $('#bjug');
  let st = {nivel: 'intermedio', juego: 'todo', marca: '', jug: ''};
  let orden = [], vistas = TANDA, aviso = '';
  try { const s = JSON.parse(localStorage.getItem('pr-buscador') || 'null'); if (s && T[s.juego] !== undefined) st = {nivel: s.nivel || st.nivel, juego: s.juego, marca: s.marca || '', jug: s.jug || ''}; } catch (e) {}   // sin peso ni material (Luis, 4/12)
  const score = p => {
    let s = 100 - Math.abs(p.pow - T[st.juego]);
    // quien empieza: de las que quedan, primero las de más valor (como puntua() en construir.py)
    if (st.nivel === 'empiezo') { s -= p.pow * .35 + (p.adv ? 60 : 0); if (p.precio > 300) s -= 12; if (p.duro) s -= 40; }
    if (st.nivel === 'intermedio' && p.exp) s -= 15;
    if (st.nivel === 'intermedio' && p.ini) s -= 8;
    if (st.nivel === 'avanzado' && p.ini) s -= 20;
    if (st.nivel === 'avanzado' && p.adv) s += 6; if (!p.hay) s -= 40; s += (p.prioN || 0) * (st.nivel === 'empiezo' ? 40 : 30);
    return s;
  };
  // como encaja() en construir.py: la marca elegida; quien empieza, sin avanzadas ni tacto duro; quien es avanzado, sin las de iniciación
  // con un jugador elegido, todas sus palas, sin mirar el nivel (Luis, 4/12: «se muestren TODAS las palas de ese jugador»)
  const encaja = (p, q) => q.jug ? p.jug === q.jug : (!q.marca || p.marca === q.marca) && (q.nivelLibre || (!(q.nivel === 'empiezo' && (p.adv || p.duro)) && !(q.nivel === 'avanzado' && p.ini)));
  // como lista() en construir.py. En cada tanda de 12, los puestos 1, 5 y 9 son para palas de jugador con stock
  // (Luis, 4/12: «esas palas deben estar visibles»): las de más valor y, a igual valor, la que más encaja; un jugador por tanda y, sin marca elegida, una marca.
  // El resto, por encaje: en las tres primeras, dos como mucho de la misma marca; en cada tanda, tres como mucho.
  const ESTRELLAS = [0, 4, 8, 12, 16, 20];
  const ordena = (q = st) => {
    // jugador elegido: todas sus palas, primero las que hay en stock y, dentro, de más valor a menos (como lista() en construir.py)
    if (q.jug) return D.palas.filter(p => encaja(p, q)).sort((a, b) => (b.hay - a.hay) || (b.prio - a.prio));
    const pun = new Map(D.palas.map(p => [p.id, score(p)]));
    let resto = D.palas.filter(p => encaja(p, q)).sort((a, b) => pun.get(b.id) - pun.get(a.id));
    const cand = resto.filter(p => p.jug && p.hay).sort((a, b) => (b.prio - a.prio) || (pun.get(b.id) - pun.get(a.id)));
    const out = [];
    while (resto.length) {
      const quedan = new Set(resto.map(p => p.id)), est = [], jug = new Set(), mar = new Set();
      for (const p of cand) {
        if (est.length === ESTRELLAS.length) break;
        if (!quedan.has(p.id) || (jug.has(p.jug) && !q.jug) || (!q.marca && !q.jug && mar.has(p.marca))) continue;
        est.push(p); jug.add(p.jug); mar.add(p.marca);
      }
      const ids = new Set(est.map(p => p.id));
      const fits = resto.filter(p => !ids.has(p.id)), lote = [], n = {};
      est.forEach(p => { n[p.marca] = (n[p.marca] || 0) + 1; });   // las de jugador cuentan para el límite de marca desde el principio
      while (lote.length < TANDA && (fits.length || est.length)) {
        if (est.length && (ESTRELLAS.includes(lote.length) || !fits.length)) { lote.push(est.shift()); continue; }
        const lim = !out.length && lote.length < 3 ? 2 : 6;
        const k = fits.findIndex(x => (n[x.marca] || 0) < lim);
        const p = fits.splice(k < 0 ? 0 : k, 1)[0];
        lote.push(p); n[p.marca] = (n[p.marca] || 0) + 1;
      }
      out.push(...lote); resto = fits.concat(est);
    }
    return out;
  };
  // como busca() en construir.py: sin pantallas vacías (Luis, 4/12: «Elijo Babolat y no aparece ninguna»).
  // Si no encaja ninguna (una marca sin palas para tu nivel), sin las exclusiones de nivel. La marca elegida se respeta.
  const busca = () => {
    const l = ordena(st); if (l.length) return [l, ''];
    return [ordena(Object.assign({}, st, {nivelLibre: true})), 'nivel'];
  };
  const tarjeta = p => `<article class="rc"><a class="draw" href="${esc(p.url)}" aria-label="${esc(D.txt.ficha)} ${esc(p.name)}">${imagen(p)}</a><div style="display:grid;gap:8px"><div><p class="br">${esc(p.marca)}</p><h3><a href="${esc(p.url)}">${esc(p.modelo)}</a></h3>${p.jug ? `<p class="jg">${esc(D.txt.deJug.replace('{}', p.jug))}</p>` : ''}<p class="mt">${esc(p.formaTxt)} · ${esc(p.pesoTxt)}${p.matTxt ? ' · ' + esc(p.matTxt) : ''}</p></div>${p.si ? `<p class="si">${esc(p.si)}</p>` : ''}<div class="rb">${precioH(p)}<a class="buy sm" href="${esc(p.buy)}" target="_blank" rel="sponsored noopener">${D.txt.ver}</a></div></div></article>`;
  /* las tres de la portada (Luis, 30/12: «dentro encuentran mucho lío»): las elige tres() en construir.py; aquí solo se pintan.
     Con un jugador elegido no hay tres: salen todas sus palas. La lista larga se abre con «Ver más palas». */
  const b3 = $('#b3'), tres = $('#tres'), abre = $('#abre'), larga = $('#resultados');
  let abierta = false;
  const porId = new Map(D.palas.map(p => [p.id, p]));
  const minus = x => D.lang === 'en' && /^I[ ']/.test(x) ? x : x.charAt(0).toLowerCase() + x.slice(1);
  const tarjetaTres = ([papel, id]) => { const p = porId.get(id); return `<article class="rc t3"><p class="papel">${esc(D.txt.tresN[papel])}</p><a class="draw" href="${esc(p.url)}" aria-label="${esc(D.txt.ficha)} ${esc(p.name)}">${imagen(p)}</a><div class="tx"><p class="br">${esc(p.marca)}</p><h3><a href="${esc(p.url)}">${esc(p.modelo)}</a></h3>${p.jug ? `<p class="jg">${esc(D.txt.deJug.replace('{}', p.jug))}</p>` : ''}${p.si ? `<p class="si"><b>${esc(D.txt.si)}</b> ${esc(minus(p.si))}</p>` : ''}</div><div class="rb">${precioH(p)}<a class="buy" href="${esc(p.buy.replace('utm_campaign=fichas', 'utm_campaign=tres'))}" target="_blank" rel="sponsored noopener">${esc(D.txt.tresBtn)}</a></div></article>`; };
  const muestra = () => {
    const l = st.jug ? [] : (D.tres && D.tres[`${st.nivel}|${st.juego}|${st.marca}`]) || [];
    b3.hidden = !l.length; { const h = $('h2', b3); h.textContent = l.length < 3 ? h.dataset.menos : h.dataset.tres; } larga.hidden = !!l.length && !abierta;
    abre.parentNode.hidden = abierta; abre.setAttribute('aria-expanded', String(abierta));
    return l;
  };
  if (abre) abre.addEventListener('click', () => { abierta = true; muestra(); const h = $('h2', larga); h.tabIndex = -1; h.focus({preventScroll: true}); h.scrollIntoView({block: 'start', behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth'}); });
  const pie = () => {
    if (mas) mas.hidden = vistas >= orden.length;
    if (!cuenta) return;
    const d = cuenta.dataset;
    if (st.jug) { cuenta.textContent = (orden.length > 1 ? d.jugN : d.jugUno).replace('{jug}', st.jug).replace('{n}', orden.length); return; }
    const plantilla = aviso === 'nivel' ? d.avisoNivel : '';
    cuenta.textContent = plantilla ? plantilla.replace(/\{marca\}/g, st.jug || st.marca)
      : orden.length > 1 ? d.plantilla.replace('{}', orden.length) : orden.length ? d.uno : d.cero;
  };
  const pinta = () => {
    $$('.seg').forEach(g => $$('button', g).forEach(b => b.setAttribute('aria-pressed', String(st[g.dataset.q] === b.dataset.v))));
    if (bmarca) { if (st.marca && ![...bmarca.options].some(o => o.value === st.marca)) st.marca = ''; bmarca.value = st.marca; }
    if (bjug) { if (st.jug && ![...bjug.options].some(o => o.value === st.jug)) st.jug = ''; bjug.value = st.jug; }
    [orden, aviso] = busca(); vistas = TANDA;
    tres.innerHTML = muestra().map(tarjetaTres).join('');
    res.innerHTML = orden.slice(0, vistas).map(tarjeta).join('');
    pie();
  };
  if (mas) mas.addEventListener('click', () => {
    const desde = vistas; vistas += TANDA;
    res.insertAdjacentHTML('beforeend', orden.slice(desde, vistas).map(tarjeta).join(''));
    pie();
    const primera = res.children[desde]; if (primera) { const a = primera.querySelector('h3 a'); if (a) a.focus({preventScroll: true}); }
  });
  $$('.seg').forEach(g => g.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    st[g.dataset.q] = b.dataset.v;
    try { localStorage.setItem('pr-buscador', JSON.stringify(st)); } catch (err) {}
    pinta();
  }));
  // marca y jugador, uno u otro: elegir uno quita el otro
  if (bjug) bjug.addEventListener('change', () => {
    st.jug = bjug.value; if (st.jug) st.marca = '';
    try { localStorage.setItem('pr-buscador', JSON.stringify(st)); } catch (err) {}
    pinta();
  });
  if (bmarca) bmarca.addEventListener('change', () => {
    st.marca = bmarca.value; if (st.marca) st.jug = '';
    try { localStorage.setItem('pr-buscador', JSON.stringify(st)); } catch (err) {}
    pinta();
  });
  // la página trae las 12 primeras de las respuestas por defecto; con respuestas guardadas, se repinta. «Ver más» necesita el orden siempre.
  let guardadas = false; try { guardadas = !!localStorage.getItem('pr-buscador'); } catch (e) {}
  if (guardadas) pinta(); else { [orden, aviso] = busca(); pie(); }
}

/* ---------- todas las palas: filtrar y ordenar ---------- */
const grid = $('#grid');
if (grid && $('#fchips')) {
  const chips = $('#fchips'), orden = $('#orden'), fmarca = $('#fmarca'), fnivel = $('#fnivel'), fmat = $('#fmat'), vacio = $('#vacio'), cuenta = $('#cuenta');
  const tarjetas = $$('.card', grid);
  let forma = 'todas';
  const ORD = {destacadas: (x, y) => y.dataset.prio - x.dataset.prio, pegada: (x, y) => y.dataset.pow - x.dataset.pow, control: (x, y) => x.dataset.pow - y.dataset.pow, ligera: (x, y) => x.dataset.avg - y.dataset.avg, precio: (x, y) => x.dataset.precio - y.dataset.precio};
  const aplica = () => {
    let n = 0;
    tarjetas.sort(ORD[orden.value] || ORD.destacadas).forEach(t => {
      t.hidden = (forma !== 'todas' && t.dataset.forma !== forma) || (fmarca.value && t.dataset.marca !== fmarca.value) || (fnivel.value && t.dataset.nivel !== fnivel.value) || (fmat && fmat.value && t.dataset.mat !== fmat.value);
      if (!t.hidden) n++;
      grid.append(t);
    });
    if (vacio) vacio.hidden = n > 0;
    if (cuenta) cuenta.textContent = cuenta.dataset.plantilla.replace('{}', n);
    $$('button', chips).forEach(b => b.setAttribute('aria-pressed', String(b.dataset.v === forma)));
  };
  chips.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; forma = b.dataset.v; aplica(); });
  [orden, fmarca, fnivel, fmat].forEach(x => x && x.addEventListener('change', aplica));
  const desdeHash = () => { const h = location.hash.slice(1); if ($(`button[data-v="${h}"]`, chips)) { forma = h; aplica(); } };
  window.addEventListener('hashchange', desdeHash);
  desdeHash();
}

/* ---------- comparador ---------- */
const cv = $('#cv');
if (cv && D) {
  const sels = [0, 1, 2].map(i => $('#c' + i));
  const ids = D.palas.map(p => p.id);
  let cmp = [ids[0], ids[1] || '', ''];
  const h = location.hash.slice(1);
  if (ids.includes(h)) { cmp[0] = h; if (cmp[1] === h) cmp[1] = ids.find(x => x !== h) || ''; }
  const marcas = [...new Set(D.palas.map(p => p.marca))].sort((a, b) => a.localeCompare(b));
  const opciones = marcas.map(m => `<optgroup label="${esc(m)}">${D.palas.filter(p => p.marca === m).sort((a, b) => a.modelo.localeCompare(b.modelo)).map(p => `<option value="${esc(p.id)}">${esc(p.name)}</option>`).join('')}</optgroup>`).join('');
  sels.forEach((s, i) => {
    s.innerHTML = (i ? `<option value="">${esc(D.txt.ninguna)}</option>` : '') + opciones;
    s.addEventListener('change', () => { cmp[i] = s.value; pinta(); });
  });
  const pinta = () => {
    sels.forEach((s, i) => s.value = cmp[i]);
    const l = [...new Set(cmp.filter(Boolean))].map(id => D.palas.find(p => p.id === id));
    cv.innerHTML = `<div class="cd3" style="--n:${l.length}">${l.map(p => `<figure><a class="draw" href="${esc(p.url)}" aria-label="${esc(D.txt.ficha)} ${esc(p.name)}">${imagen(p, true)}</a><figcaption>${esc(p.name)}</figcaption></figure>`).join('')}</div><div class="scroll"><table class="ct"><tbody>${D.filas.map((f, k) => `<tr><th scope="row">${esc(f)}</th>${l.map(p => `<td>${p.celdas[k]}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  };
  pinta();
}

/* ---------- rankings: ordenar por precio, con el precio del momento ---------- */
const rkl = $('.rkl'), rorden = $('#rorden');
if (rkl && rorden) {
  const filas = $$('li', rkl), caja = rorden.closest('label');
  // el desplegable solo aparece si los precios están comprobados (precios.js)
  const listo = () => { caja.hidden = document.documentElement.dataset.preciosOk !== '1'; };
  listo();
  document.addEventListener('precios', listo);
  const agotada = li => li.dataset.hay === '0' ? 1 : 0;   // las agotadas, al final
  const ORD = {
    ranking: (a, b) => a.dataset.pos - b.dataset.pos,
    baratas: (a, b) => agotada(a) - agotada(b) || a.dataset.precio - b.dataset.precio || a.dataset.pos - b.dataset.pos,
    caras: (a, b) => agotada(a) - agotada(b) || b.dataset.precio - a.dataset.precio || a.dataset.pos - b.dataset.pos,
  };
  rorden.addEventListener('change', () => filas.sort(ORD[rorden.value] || ORD.ranking).forEach(li => rkl.append(li)));
}
}
