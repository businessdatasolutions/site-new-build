// Pijlen en teller bij de casussen. Scrollen zelf doet de browser, dus zonder script werkt vegen nog.
for (const c of document.querySelectorAll('.carrousel')) {
  const baan = c.querySelector('.kaarten'), dias = [...baan.children];
  const knoppen = c.querySelector('.pijlen'), [terug, verder] = knoppen.querySelectorAll('button'), teller = knoppen.querySelector('p');
  const max = () => baan.scrollWidth - baan.clientWidth;
  const plek = d => Math.min(d.offsetLeft - dias[0].offsetLeft, max());
  const nu = () => dias.reduce((b, d, i) => Math.abs(plek(d) - baan.scrollLeft) < Math.abs(plek(dias[b]) - baan.scrollLeft) - 1 ? i : b, 0);
  let doel = null, klok;
  const stand = () => {
    doel = null;
    const past = max() < 2, i = nu(), eind = baan.scrollLeft >= max() - 2;
    knoppen.hidden = past;
    past ? baan.removeAttribute('tabindex') : (baan.tabIndex = 0);
    // Verdwijnt de knop met focus, geef de focus dan aan de andere.
    if (eind && document.activeElement === verder) { terug.disabled = false; terug.focus(); }
    if (i === 0 && document.activeElement === terug) { verder.disabled = false; verder.focus(); }
    terug.disabled = i === 0;
    verder.disabled = eind;
    const breed = Math.max(1, dias.filter(d => d.offsetLeft - dias[0].offsetLeft + d.offsetWidth <= baan.clientWidth + 2).length);
    const tekst = breed > 1 ? `${i + 1}–${Math.min(i + breed, dias.length)} / ${dias.length}` : `${(eind ? dias.length - 1 : i) + 1} / ${dias.length}`;
    if (teller.textContent !== tekst) teller.textContent = tekst;
  };
  const ga = stap => {
    doel = Math.max(0, Math.min(dias.length - 1, (doel ?? nu()) + stap));
    baan.scrollTo({ left: plek(dias[doel]) });
  };
  terug.addEventListener('click', () => ga(-1));
  verder.addEventListener('click', () => ga(1));
  if ('onscrollend' in window) baan.addEventListener('scrollend', stand);
  else baan.addEventListener('scroll', () => { clearTimeout(klok); klok = setTimeout(stand, 150); }, { passive: true });
  new ResizeObserver(stand).observe(baan);
}
