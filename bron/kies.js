// Kiest versie A of B vóór het eerste beeld. bouw.py zet dit in de <head>, alleen als er een proef aanstaat.
// Een bezoeker houdt zijn versie. Zonder script of zonder opslag ziet hij A en telt hij niet mee.
(proef => {
  const vraag = new URLSearchParams(location.search).get('variant');
  let versie = 'a', telt = false;
  if (vraag === 'a' || vraag === 'b') versie = vraag;
  else try {
    const sleutel = 'proef-' + proef;
    versie = localStorage.getItem(sleutel);
    if (versie !== 'a' && versie !== 'b') localStorage.setItem(sleutel, versie = crypto.getRandomValues(new Uint8Array(1))[0] % 2 ? 'b' : 'a');
    telt = localStorage.getItem('proef-niet-meten') !== 'ja';
  } catch { versie = 'a'; }
  document.documentElement.classList.add('versie-' + versie);
  window.proef = { proef, versie, telt };
})
