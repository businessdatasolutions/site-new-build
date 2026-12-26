// 'Volg de wens': loopt na een klik langs de vijf stappen en staat daarna stil.
for (const knop of document.querySelectorAll('.volg')) {
  const stappen = [...knop.nextElementSibling.children], wacht = ms => new Promise(k => setTimeout(k, ms));
  const zet = n => stappen.forEach((li, i) => li.classList.toggle('bezig', i === n));
  knop.hidden = false;
  knop.addEventListener('click', async () => {
    if (knop.disabled) return;
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return zet(stappen.length - 1);
    knop.disabled = true;
    for (let i = 0; i < stappen.length; i++) { zet(i); await wacht(1500); }
    knop.disabled = false;
    knop.textContent = knop.dataset.weer;
  });
}
