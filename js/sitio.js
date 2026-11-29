/* PalaReview: buscador, filtros de la rejilla y comparador. Sin cookies: solo guarda las respuestas del buscador en el navegador (localStorage). */
{
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const datosEl = $('#pr-datos');
const D = datosEl ? JSON.parse(datosEl.textContent) : null;
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const dibujo = id => { const s = $(`[data-dibujo="${id}"] svg`); return s ? s.outerHTML : ''; };

/* ---------- buscador (portada) ---------- */
const res = $('#res');
if (res && D) {
  const T = {defiendo: 10, todo: 50, ataco: 92};
  let st = {nivel: 'intermedio', juego: 'todo', peso: 'normal'};
  try { const s = JSON.parse(localStorage.getItem('pr-buscador') || 'null'); if (s && T[s.juego] !== undefined) st = s; } catch (e) {}
  const score = p => {
    let s = 100 - Math.abs(p.pow - T[st.juego]);
    if (st.peso === 'ligera') s -= Math.max(0, p.avg - 352) * 2.2;
    if (st.peso === 'normal') s -= Math.abs(p.avg - 366) * .8;
    if (st.nivel === 'empiezo') { s -= p.pow * .35; if (p.precio > 300) s -= 12; if (p.duro) s -= 20; }
    if (st.nivel === 'intermedio' && p.exp) s -= 15;
    if (st.nivel === 'avanzado' && p.adv) s += 6;
    return s;
  };
  const pinta = () => {
    $$('.seg').forEach(g => $$('button', g).forEach(b => b.setAttribute('aria-pressed', String(st[g.dataset.q] === b.dataset.v))));
    const top = D.palas.map(p => ({p, s: score(p)})).sort((a, b) => b.s - a.s).slice(0, 3);
    res.innerHTML = top.map(({p}) => `<article class="rc"><a class="draw" href="${esc(p.url)}" aria-label="${esc(D.txt.ficha)} ${esc(p.name)}">${dibujo(p.id)}</a><div style="display:grid;gap:8px"><div><p class="br">${esc(p.marca)}</p><h3><a href="${esc(p.url)}">${esc(p.modelo)}</a></h3><p class="mt">${esc(p.formaTxt)} · ${esc(p.pesoTxt)}</p></div><p class="si">${esc(p.si)}</p><div class="rb"><span class="pr">${esc(p.precioTxt)}</span><a class="buy sm" href="${esc(p.buy)}" target="_blank" rel="sponsored noopener">${esc(D.txt.ver)}</a></div></div></article>`).join('');
  };
  $$('.seg').forEach(g => g.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    st[g.dataset.q] = b.dataset.v;
    try { localStorage.setItem('pr-buscador', JSON.stringify(st)); } catch (err) {}
    pinta();
  }));
  pinta();
}

/* ---------- rejilla: filtrar por forma y ordenar ---------- */
const grid = $('#grid');
if (grid) {
  const chips = $('#fchips'), orden = $('#orden'), vacio = $('#vacio');
  const tarjetas = $$('.card', grid);
  let forma = 'todas';
  const ORD = {pegada: (x, y) => y.dataset.pow - x.dataset.pow, control: (x, y) => x.dataset.pow - y.dataset.pow, ligera: (x, y) => x.dataset.avg - y.dataset.avg, precio: (x, y) => x.dataset.precio - y.dataset.precio};
  const aplica = () => {
    tarjetas.sort(ORD[orden.value] || ORD.pegada).forEach(t => { t.hidden = forma !== 'todas' && t.dataset.forma !== forma; grid.append(t); });
    if (vacio) vacio.hidden = tarjetas.some(t => !t.hidden);
    $$('button', chips).forEach(b => b.setAttribute('aria-pressed', String(b.dataset.v === forma)));
  };
  chips.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; forma = b.dataset.v; aplica(); });
  orden.addEventListener('change', aplica);
  const desdeHash = () => { const h = location.hash.slice(1); if ($(`button[data-v="${h}"]`, chips)) { forma = h; aplica(); } };
  window.addEventListener('hashchange', desdeHash);
  desdeHash(); aplica();
}

/* ---------- comparador ---------- */
const cv = $('#cv');
if (cv && D) {
  const sels = [0, 1, 2].map(i => $('#c' + i));
  const ids = D.palas.map(p => p.id);
  let cmp = [ids[0], ids[1] || '', ''];
  const h = location.hash.slice(1);
  if (ids.includes(h)) { cmp[0] = h; if (cmp[1] === h) cmp[1] = ids.find(x => x !== h) || ''; }
  sels.forEach((s, i) => {
    s.innerHTML = (i ? `<option value="">${esc(D.txt.ninguna)}</option>` : '') + D.palas.map(p => `<option value="${esc(p.id)}">${esc(p.name)}</option>`).join('');
    s.addEventListener('change', () => { cmp[i] = s.value; pinta(); });
  });
  const pinta = () => {
    sels.forEach((s, i) => s.value = cmp[i]);
    const l = [...new Set(cmp.filter(Boolean))].map(id => D.palas.find(p => p.id === id));
    cv.innerHTML = `<div class="cd3" style="--n:${l.length}">${l.map(p => `<figure><a class="draw" href="${esc(p.url)}" aria-label="${esc(D.txt.ficha)} ${esc(p.name)}">${dibujo(p.id)}</a><figcaption>${esc(p.name)}</figcaption></figure>`).join('')}</div><div class="scroll"><table class="ct"><tbody>${D.filas.map((f, k) => `<tr><th scope="row">${esc(f)}</th>${l.map(p => `<td>${p.celdas[k]}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  };
  pinta();
}
}
