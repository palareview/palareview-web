// Buscador por nombre de la cabecera (Luis, 21/12): marca, modelo o jugador.
// Lee datos/buscar-<idioma>.json al abrirlo. No guarda nada ni manda nada: busca en tu navegador.
(() => {
  const ab = document.querySelector('.bus-ab'), caja = document.getElementById('bus');
  if (!ab || !caja) return;
  const q = document.getElementById('bus-q'), lista = document.getElementById('bus-r'), x = caja.querySelector('.bus-x');
  const src = caja.dataset.src, up = src.replace(/datos\/buscar-[a-z]+\.json$/, '');
  let palas = null, cargando = null, sel = -1;
  ab.hidden = false;
  const norm = s => (s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
  const esc = s => s.replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const carga = () => cargando || (cargando = fetch(src).then(r => r.json()).then(d => {
    palas = d.map(p => Object.assign(p, {k: norm(p.n + ' ' + p.m + ' ' + p.j), kn: norm(p.n)}));
    pinta();
  }).catch(() => { cargando = null; }));
  // en el móvil la barra está siempre a la vista (Luis, 21/12); en el ordenador se abre con la lupa
  const fija = () => getComputedStyle(ab).display === 'none';
  const abre = () => { caja.classList.add('on'); ab.setAttribute('aria-expanded', 'true'); carga(); q.focus(); };
  const cierra = () => { caja.classList.remove('on'); ab.setAttribute('aria-expanded', 'false'); q.value = ''; pinta(); if (fija()) q.focus(); else ab.focus(); };
  function busca(t) {
    const w = norm(t).split(' ').filter(Boolean);
    if (!w.length || !palas) return [];
    const r = palas.filter(p => w.every(v => p.k.includes(v)));
    const ini = p => (p.kn.startsWith(w[0]) || norm(p.m).startsWith(w[0]) ? 2 : 0) + (p.kn.split(' ').some(v => v.startsWith(w[w.length - 1])) ? 1 : 0);
    // primero las que tienen stock y empiezan por lo que escribes; después, de más valor a menos
    return r.sort((a, b) => (b.s - a.s) || (ini(b) - ini(a)) || (b.p - a.p));
  }
  function pinta() {
    const t = q.value.trim(); sel = -1; q.removeAttribute('aria-activedescendant'); caja.classList.toggle('lleno', !!q.value);
    if (!t) { lista.innerHTML = ''; q.setAttribute('aria-expanded', 'false'); return; }
    if (!palas) return;
    const r = busca(t), max = 8;
    lista.innerHTML = r.length
      ? r.slice(0, max).map((p, i) => `<li role="option" id="bus-o${i}"><a href="${up + p.u}">${p.f ? `<img src="${up + p.f}" alt="" width="40" height="40" loading="lazy">` : '<span class="bus-sf"></span>'}<span><b>${esc(p.n)}</b>${p.j ? `<small>${esc(p.j)}</small>` : ''}</span></a></li>`).join('')
        + (r.length > max ? `<li class="bus-mas">+${r.length - max} · <a href="${caja.dataset.todasUrl}">${caja.dataset.todas}</a></li>` : '')
      : `<li class="bus-no">${esc(caja.dataset.nada.replace('{}', t))} <a href="${caja.dataset.todasUrl}">${caja.dataset.todas}</a></li>`;
    q.setAttribute('aria-expanded', 'true');
  }
  function mueve(d) {
    const o = [...lista.querySelectorAll('[role=option]')];
    if (!o.length) return;
    sel = (sel + d + o.length) % o.length;
    o.forEach((e, i) => e.classList.toggle('on', i === sel));
    q.setAttribute('aria-activedescendant', o[sel].id);
  }
  ab.addEventListener('click', () => caja.classList.contains('on') ? cierra() : abre());
  x.addEventListener('click', cierra);
  q.addEventListener('focus', carga);
  q.addEventListener('input', () => { carga(); pinta(); });
  document.addEventListener('click', e => { if (!caja.contains(e.target) && !ab.contains(e.target)) lista.innerHTML = ''; });
  q.addEventListener('click', () => { if (q.value && !lista.innerHTML) pinta(); });
  q.addEventListener('keydown', e => {
    if (e.key === 'ArrowDown') { e.preventDefault(); mueve(1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); mueve(-1); }
    else if (e.key === 'Escape') cierra();
    else if (e.key === 'Enter') {
      const a = lista.querySelectorAll('[role=option] a')[sel < 0 ? 0 : sel];
      if (a) { e.preventDefault(); location.href = a.href; }
    }
  });
  document.addEventListener('keydown', e => {
    if (e.key === '/' && !/input|textarea|select/i.test(document.activeElement.tagName)) { e.preventDefault(); abre(); }
  });
})();
