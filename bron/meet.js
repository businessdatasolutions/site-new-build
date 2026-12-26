// Telt per bezoeker één keer 'gezien', 'knop' en 'idee', en stuurt alleen proef, versie, stap en taal mee.
// Eigen bezoeken: open de pagina één keer met ?niet-meten, of bekijk een versie met ?variant=b.
(() => {
  const p = window.proef, adres = document.documentElement.dataset.meet;
  if (!p) return;
  if (new URLSearchParams(location.search).has('niet-meten')) try { localStorage.setItem('proef-niet-meten', 'ja'); p.telt = false; } catch {}
  const veld = document.querySelector('form.idee [name=proef]');
  if (veld) veld.value = `${p.proef}-${p.versie}${p.telt ? '' : '-telt-niet'}`;
  const tel = stap => {
    if (!p.telt || !adres) return;
    const sleutel = `proef-${p.proef}-${stap}`;
    try { if (localStorage.getItem(sleutel)) return; localStorage.setItem(sleutel, '1'); } catch { return; }
    navigator.sendBeacon(adres, JSON.stringify({ proef: p.proef, versie: p.versie, stap, taal: document.documentElement.lang }));
  };
  tel('gezien');
  document.querySelectorAll('.eerste .knop').forEach(k => k.addEventListener('click', () => tel('knop')));
  document.addEventListener('idee-verstuurd', () => tel('idee'));
})();
