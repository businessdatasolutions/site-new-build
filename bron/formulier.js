// Verstuurt het formulier zonder de pagina te verlaten. Zonder dit script doet de browser het zelf.
for (const f of document.querySelectorAll('form.idee')) {
  const knop = f.querySelector('button'), fout = f.querySelector('.fout'), dank = f.nextElementSibling, tekst = knop.textContent;
  f.addEventListener('submit', async ev => {
    ev.preventDefault();
    if (knop.disabled) return;
    knop.disabled = true;
    knop.textContent = f.dataset.bezig;
    fout.textContent = '';
    try {
      const r = await fetch(f.action, { method: 'POST', body: new FormData(f), headers: { Accept: 'application/json' }, signal: AbortSignal.timeout(15000) });
      if (!r.ok) throw new Error(r.status);
      f.hidden = true;
      dank.hidden = false;
      dank.focus();
      document.dispatchEvent(new Event('idee-verstuurd'));
    } catch {
      fout.textContent = f.dataset.fout;
      knop.disabled = false;
      knop.textContent = tekst;
    }
  });
}
