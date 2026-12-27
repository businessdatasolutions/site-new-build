// De demo op de uitlegpagina: negen stappen, één klok en één webshop. Teksten staan in tekst/<taal>.json, tijden en producten in webshop.json.
const demo = document.querySelector('.demo');
const d = JSON.parse(demo.querySelector('script').textContent), t = d.tekst, basis = d.basis;
const vind = s => demo.querySelector(s), toneel = vind('.toneel'), kop = vind('.stap'), hoofd = vind('.hoofd'), rust = vind('.pauze'), over = vind('.resultaat'), wacht = vind('.wacht');
const stil = matchMedia('(prefers-reduced-motion: reduce)'), { tot, duur, lezen, opdracht, regels, spel } = d.klok, kleuren = Object.keys(d.kleuren);
const DOC = regels[0][1], SNEL = tot / duur; // SNEL: zoveel seconden op de klok per echte seconde
let stap, keuze, groep, verslag = false;

/* De webshop. Zonder 'live' is het alleen beeld. */
// Eén grijze foto per kledingstuk; de browser kleurt haar. Volledig adres, want een url() in een variabele telt vanaf site.css.
const foto = vorm => new URL(`${basis}beeld/kleding/${vorm}.webp`, document.baseURI).href;
const stuk = (vorm, kleur) => `<div class="stof"><i style="--kleur:${d.kleuren[kleur]};--foto:url(${foto(vorm)})"></i></div>`;
const staal = k => `<i style="background:${d.kleuren[k]}"></i>`;
const optie = (soort, naam, waarde, aan, inhoud) => `<label><input type="${soort}" name="${naam}" value="${waarde}"${aan ? ' checked' : ''}>${inhoud}</label>`;
const groepje = (klasse, naam, inhoud) => `<fieldset class="${klasse}"><legend>${naam}</legend><div>${inhoud}</div></fieldset>`;
function lijst(keus = keuze, afd = groep) {
  return d.producten.flatMap((p, i) => {
    if (afd && p.groep !== afd) return [];
    const toon = keus.length ? p.kleuren.filter(k => keus.includes(k)) : [p.kleuren[0]];
    return toon.map(k => `<li>${stuk(p.vorm, k)}<span>${t.producten[i]}${keus.length > 1 ? ` <small>${t.kleuren[k]}</small>` : ''}</span></li>`);
  }).join('');
}
function winkel({ naam = t.winkel, balk = '', live = false, afdeling = true, inhoud = `<ul>${lijst()}</ul>` } = {}) {
  const menu = !afdeling ? '' : live ? groepje('menu', t.afdeling, t.groepen.map((g, i) => optie('radio', 'groep', i, i === groep, g)).join('')) : `<p class="menu">${t.groepen.map(g => `<span>${g}</span>`).join('')}</p>`;
  return `<div class="winkel${live ? ' live' : ''}"${live ? '' : ' inert'}><p class="raam"><u></u><u></u><u></u><span>${naam}</span>${live ? `<b>${t.live}</b>` : ''}</p><div class="etalage">${menu}${balk}${inhoud}</div></div>`;
}
const balkje = n => `<p class="balkje">${kleuren.map((k, i) => `<i style="background:${d.kleuren[k]}"${i < n ? '' : ' class="weg"'}></i>`).join('')}</p>`;
const kleurbalk = meer => groepje('kleurbalk', t.kleur, optie(meer ? 'checkbox' : 'radio', 'kleur', '', !keuze.length, `<i class="alle"></i>${t.alle}`) +
  kleuren.map(k => optie(meer ? 'checkbox' : 'radio', 'kleur', k, keuze.includes(k), staal(k) + t.kleuren[k])).join(''));
// Wat de ondernemer zegt: een zwarte ballon met een poppetje, zodat hij niet op een deel van de webshop lijkt.
const zegt = (label, tekst) => `<div class="zegt"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4.2"/><path d="M3.5 21a8.5 8.5 0 0 1 17 0z"/></svg><p><b>${label}</b>${tekst}</p></div>`;
const idee = i => zegt(t.idee_kop, t.idee[i]);
const opdrachtblok = () => zegt(t.opdracht_kop, t.opdracht);

/* Het werk van de agents. teken(s) hoort bij precies één tijd op de klok. */
const banen = () => `<ul class="banen">${t.agents.map((a, i) => `<li><b>${a}</b><span class="spoor">${regels.map(([van, , wie], r) => wie === i ? `<i data-r="${r}" style="left:${van / tot * 100}%"></i>` : '').join('')}</span><span class="klaar"></span></li>`).join('')}</ul>`;
const klokje = () => `<p class="klok" aria-hidden="true"><b></b> ${t.minuten}</p>`;
function teken(s) {
  const cijfers = toneel.querySelector('.klok b');
  if (cijfers) cijfers.textContent = `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
  toneel.querySelectorAll('.doc div').forEach((rij, i) => rij.classList.toggle('weg', s < DOC * (i + 1) / 4 - .01));
  toneel.querySelectorAll('.banen i').forEach(i => {
    const [van, tm] = regels[i.dataset.r];
    i.style.width = `${Math.max(0, Math.min(s, tm) - van) / tot * 100}%`;
    if (s >= tm) i.closest('li').querySelector('.klaar').textContent = t.klaar[i.dataset.r];
  });
  const [van, tm] = regels[1], n = (s - van) / (tm - van) * kleuren.length;
  toneel.querySelectorAll('.balkje i').forEach((i, nr) => i.classList.toggle('weg', nr >= n));
  speel(s);
}

/* Wat er in de webshop gebeurt terwijl de agents werken: de bouwer vult de balk, de tester klikt, de verbeteraar herstelt. */
let scene;
function speel(s) {
  const bouw = toneel.querySelector('.bouw'), nr = spel.findLastIndex(([van]) => s >= van);
  if (!bouw || nr < 0 || nr === scene) return;
  scene = nr;
  const [, kleur, afd, breed, soort] = spel[nr], ul = bouw.querySelector('.etalage ul'), balk = bouw.querySelector('.balkje'), bij = bouw.querySelector('.bijschrift');
  ul.style.minHeight ||= `${ul.offsetHeight}px`; // zo verspringt de webshop niet als er minder kleding staat
  ul.innerHTML = lijst(kleur ? [kleur] : [], afd);
  balk.classList.toggle('breed', !!breed);
  balk.querySelectorAll('i').forEach((i, n) => i.classList.toggle('aan', kleuren[n] === kleur));
  bouw.querySelectorAll('.menu span').forEach((m, n) => m.classList.toggle('aan', n === afd));
  bij.textContent = t.spel[nr];
  bij.className = `bijschrift ${soort}`;
}

/* Op de plek van de knop staat wie er bezig is. De balk telt echte seconden en loopt dus door als de klok stilstaat om te lezen. */
function meld(s) {
  const wie = stap === 1 ? 0 : 1 + (stap === 2 ? 0 : regels.find(([, tm]) => s < tm)?.[2] ?? regels.at(-1)[2]), tekst = wacht.lastChild;
  wacht.style.setProperty('--vul', Math.min(1, sec / lengte));
  if (tekst.textContent !== t.bezig[wie]) tekst.textContent = t.bezig[wie];
}

/* De klok: telt echte seconden, alleen als de demo in beeld is en niet op pauze staat. */
let sec = 0, vorige = 0, loopt = false, pauze = false, inBeeld = true;
const lengte = opdracht + duur + lezen;
new IntersectionObserver(meldingen => { inBeeld = meldingen.at(-1).isIntersecting; }).observe(vind('.speel'));
new IntersectionObserver((meldingen, kijker) => { if (meldingen.some(m => m.isIntersecting)) { demo.classList.add('dichtbij'); kijker.disconnect(); } }, { rootMargin: '500px' }).observe(demo); // dan pas laden de foto's
function tik(nu) {
  if (!loopt) return;
  if (!pauze && inBeeld && !document.hidden) sec += Math.min(.5, (nu - vorige) / 1000);
  vorige = nu;
  const s = sec - opdracht, doc = DOC / SNEL;
  if (s >= 0 && stap === 1) ga(2);
  if (s >= doc + lezen && stap === 2) ga(3);
  if (sec >= lengte) return ga(4);
  const klok = s < doc ? s * SNEL : Math.max(DOC, (s - lezen) * SNEL);
  if (s >= 0) teken(klok);
  meld(klok);
  requestAnimationFrame(tik);
}
function start() {
  if (stil.matches) { verslag = true; return ga(4); }
  sec = 0; pauze = false; loopt = true; vorige = performance.now();
  ga(1);
  requestAnimationFrame(tik);
}

/* Passen: per hoek een beeld van de persoon en per kledingstuk een grijs beeld dat de browser kleurt. */
let wie, hoek, kleding;
const beelden = {}, laag = Object.assign(document.createElement('canvas'), { width: 480, height: 860 }), l = laag.getContext('2d');
function beeld(serie, h) {
  const n = `${serie}-${String(h * 15).padStart(3, '0')}`;
  return beelden[n] ??= Object.assign(new Image(), { onload: verf, src: `${basis}beeld/paspop/${n}.webp` });
}
const alleHoeken = () => { for (let h = 0; h < 24; h++) lagen(h); };
const lagen = h => [beeld(wie, h), ...d.stukken.map(s => beeld(`${wie}-${s}`, h))];
function verf() {
  const doek = toneel.querySelector('canvas');
  if (!doek) return;
  const c = doek.getContext('2d'), [lijf, ...stoffen] = lagen(hoek), draagt = kleding[wie];
  doek.setAttribute('aria-label', t.beeld.replace('{naam}', naam(wie)).replace('{kleding}', d.stukken.map(s => `${t.stukken[s]} (${t.kleuren[draagt[s]]})`).join(', ')));
  if (![lijf, ...stoffen].every(b => b.complete && b.naturalWidth)) return; // het vorige beeld blijft staan tot alles er is
  c.clearRect(0, 0, 480, 860);
  c.drawImage(lijf, 0, 0);
  stoffen.forEach((stof, i) => {
    const kleur = draagt[d.stukken[i]];
    l.globalCompositeOperation = 'copy'; l.drawImage(stof, 0, 0);
    l.globalCompositeOperation = 'multiply'; l.fillStyle = d.kleuren[kleur]; l.fillRect(0, 0, 480, 860);
    if (kleur === 'zwart') { l.globalCompositeOperation = 'screen'; l.globalAlpha = .05; l.drawImage(stof, 0, 0); l.globalAlpha = 1; }
    l.globalCompositeOperation = 'destination-in'; l.drawImage(stof, 0, 0);
    c.drawImage(laag, 0, 0);
  });
}
const naam = p => p[0].toUpperCase() + p.slice(1);
const kleurkeuzes = () => d.stukken.map(s => groepje('kleurbalk', t.stukken[s], kleuren.map(k => optie('radio', s, k, kleding[wie][s] === k, staal(k) + t.kleuren[k])).join(''))).join('');
const paskamer = () => `<div class="paskamer"><div class="figuur"><canvas width="480" height="860" role="img"></canvas><label>${t.draai}<input type="range" name="hoek" min="0" max="23" value="${hoek}"></label></div>
<div>${groepje('menu', t.persoon, Object.keys(d.personen).map(p => optie('radio', 'wie', p, p === wie, naam(p))).join(''))}<div class="keuzes">${kleurkeuzes()}</div></div></div>`;
let greep = null;
toneel.addEventListener('pointerdown', e => { if (e.target.matches('canvas')) { greep = [e.clientX, hoek]; e.target.setPointerCapture(e.pointerId); alleHoeken(); } });
toneel.addEventListener('pointermove', e => { if (greep) { hoek = ((greep[1] - Math.round((e.clientX - greep[0]) / 18)) % 24 + 24) % 24; toneel.querySelector('[name=hoek]').value = hoek; verf(); } });
for (const s of ['pointerup', 'pointercancel']) toneel.addEventListener(s, () => { greep = null; });
toneel.addEventListener('focusin', e => { if (e.target.name === 'hoek') alleHoeken(); });

toneel.addEventListener('input', ({ target: { name, value } }) => {
  if (name === 'hoek') { hoek = +value; alleHoeken(); return verf(); }
  if (name === 'wie') { wie = value; hoek = 0; toneel.querySelector('[name=hoek]').value = 0; toneel.querySelector('.keuzes').innerHTML = kleurkeuzes(); return verf(); }
  if (d.stukken.includes(name)) { kleding[wie][name] = value; return verf(); }
  if (name === 'groep') groep = +value;
  if (name === 'kleur') {
    // Geen kleur gekozen is hetzelfde als 'alle': die knop zet de andere uit en gaat vanzelf aan en uit.
    const knoppen = [...toneel.querySelectorAll('[name=kleur]')];
    keuze = value ? knoppen.filter(i => i.checked && i.value).map(i => i.value) : [];
    knoppen.forEach(i => { i.checked = i.value ? keuze.includes(i.value) : !keuze.length; });
  }
  const html = lijst();
  toneel.querySelector('.etalage ul').innerHTML = html;
  toneel.querySelector('.leeg').textContent = html ? '' : t.leeg;
});

const boom = () => `<div class="boom"><div><img src="${basis}beeld/ideeenboom.webp" width="1600" height="1209" alt=""><ul>${t.boom.map((w, i) => {
  const [x, y, maat, smal] = d.bladeren[i];
  return `<li class="${maat}${smal ? ' t' : ''}" style="left:${x / 16}%;top:${y / 12.09}%">${w.replace('|', ' <br>')}</li>`;
}).join('')}</ul></div></div><p class="slot">${t.slot}</p><p class="slotknop"><a class="knop" href="#kennismaken">${d.knop}</a></p>`;

const live = meer => winkel({ live: true, balk: kleurbalk(meer), inhoud: `<ul>${lijst()}</ul><p class="leeg" role="status"></p>` });
const beeldvan = [
  () => idee(0) + winkel(),
  opdrachtblok,
  () => opdrachtblok() + `<div class="werk">${klokje()}<dl class="doc">${t.doc.map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join('')}</dl></div>`,
  () => `<div class="twee bouw"><div class="werk">${klokje()}${banen()}</div>${winkel({ balk: balkje(0) + '<p class="bijschrift"></p>' })}</div>`,
  () => (verslag ? `<div class="werk verslag">${klokje()}${banen()}</div>` : '') + `<div class="twee">${winkel({ naam: t.nu })}${winkel({ naam: t.nieuw, balk: balkje(10) })}</div>`,
  () => live(false),
  () => idee(1) + live(true),
  () => idee(2) + winkel({ live: true, afdeling: false, inhoud: paskamer() }),
  boom,
];
function ga(n) {
  const wissel = () => {
    const opKnop = [rust, over].includes(document.activeElement), vanzelf = n > 0 && n < 4;
    if (n === 0) { keuze = []; groep = 0; verslag = false; wie = 'chloe'; hoek = 0; kleding = structuredClone(d.personen); }
    stap = n; scene = -1; loopt = loopt && vanzelf;
    demo.dataset.stap = n + 1;
    kop.textContent = t.stappen[n];
    toneel.innerHTML = beeldvan[n]();
    if (verslag && n === 4) teken(tot);
    if (n === 7) verf();
    if (n === 6) lagen(0); // de volgende stap staat dan meteen klaar
    if (n === 7) new Image().src = `${basis}beeld/ideeenboom.webp`;
    if (n === 1) meld(0);
    hoofd.hidden = vanzelf; wacht.hidden = !vanzelf; rust.hidden = over.hidden = !vanzelf;
    hoofd.textContent = t.knoppen[n]; rust.textContent = pauze ? t.verder : t.pauze;
    if (n === 1) rust.focus({ preventScroll: true });
    if (opKnop && !vanzelf) hoofd.focus({ preventScroll: true });
  };
  if (n === 5 && document.startViewTransition && !stil.matches) document.startViewTransition(wissel);
  else wissel();
}
// Staat de demo laag of valt het toneel onder de rand van het scherm, dan schuift de demo na een klik in beeld.
const inZicht = () => {
  const vak = vind('.speel'), { top: boven, bottom: onder } = vak.getBoundingClientRect();
  if (boven > innerHeight / 3 || (boven > 40 && onder > innerHeight)) vak.scrollIntoView({ behavior: stil.matches ? 'auto' : 'smooth' });
};
hoofd.addEventListener('click', () => { if (stap === 0) start(); else ga((stap + 1) % 9); requestAnimationFrame(inZicht); });
rust.addEventListener('click', () => { pauze = !pauze; rust.textContent = pauze ? t.verder : t.pauze; });
over.addEventListener('click', () => ga(4));
ga(0);
vind('.speel').hidden = false;
vind('.wens').hidden = true;
