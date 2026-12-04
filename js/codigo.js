/* PalaReview: botones «Copiar» del código BOLAPADEL (franja de arriba y página del código).
   Solo copia el texto al portapapeles: no guarda nada ni lo manda a ningún sitio. */
document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('[data-copia]');
  if (!b) return;
  const cod = b.dataset.copia;
  const hecho = () => {
    const t = b.querySelector('.cp');
    if (!t) return;
    if (!b.dataset.txt) b.dataset.txt = t.textContent;
    t.textContent = b.dataset.ok || '✓';
    clearTimeout(b._t);
    b._t = setTimeout(() => { t.textContent = b.dataset.txt; }, 1800);
  };
  const aMano = () => {   // navegadores sin portapapeles moderno
    const ta = document.createElement('textarea');
    ta.value = cod; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    try { if (document.execCommand('copy')) hecho(); } catch (_) { /* nada */ }
    ta.remove();
  };
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(cod).then(hecho, aMano);
  else aMano();
});
