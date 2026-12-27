# Site Business Data Solutions

Statische site in het Nederlands en Engels. Python bouwt de pagina's, zonder extra pakketten.
Live: https://businessdatasolutions.github.io/site-new-build/

- Bouwen: `python3 bouw.py`
- Bekijken: `python3 bekijk.py`, daarna http://127.0.0.1:8766/ (Engels: /en/)
- Tekst: `tekst/nl.json` en `tekst/en.json`. Vorm: `bron/`. Wijzig `uit/` nooit met de hand.
- Voor wie de site is: `voor_wie` in beide taalbestanden, in drie regels. Staat naast het logo op elke pagina, behalve de 404.
- Demo op de uitlegpagina: teksten onder `uitlegpagina.demo` in beide taalbestanden; producten, kleuren, kloktijden en de plek van de ideeën in de boom in `webshop.json`. De tijden zijn gemeten bij een echte bouw. Wijzig ze alleen na een nieuwe meting.
- Vraag onder de casussen op de homepage ("Nu en Nieuw"): `c_vraag` in beide taalbestanden. De kleding en kleuren komen uit `webshop.json`; een nieuwe vorm vraagt ook een regel `.nunieuw .<vorm>` in `site.css`. De knop opent de uitlegpagina bovenaan, met de demo direct onder de titel.
- Wat er in de webshop gebeurt terwijl de agents werken: `klok.spel` in `webshop.json` (klokseconde, kleur, afdeling, balk op twee regels, soort) met de zinnen in `demo.spel`. De melding op de plek van de knop staat in `demo.bezig`.
- Kleding in de webshop: `bron/beeld/kleding/<vorm>.webp` (400 × 400, grijs, vrijstaand). De browser geeft elke foto haar kleur.
- Personen in de demo: `bron/beeld/paspop/<naam>-<hoek>.webp` (480 × 860, 24 hoeken) en per kledingstuk een grijs beeld `<naam>-shirt-<hoek>.webp`, dat de browser kleurt. Staat er voor elke persoon ook `<naam>-broek-<hoek>.webp`, dan kan de bezoeker ook de broek kleuren.
- Casus toevoegen: één blok onder `projecten` in beide taalbestanden, plus `bron/beeld/<id>.webp` (780 × 984) en `bron/beeld/casus-<id>.webp` (1200 × 900).
- Formulier: gaat naar Formspree (`FORMSPREE` in `bouw.py`).
- Tekst tussen `[[ ]]` in de privacyverklaring is nog niet af. De bouw stopt dan.
- Livegang: elke push naar `main` bouwt en publiceert de site.

## A/B-proeven

De proeven staan klaar in `proeven.json`. Er staat er nu geen aan, dus de site bevat geen testcode.

- Versie B bekijken: `python3 bouw.py --proef T1` en open http://127.0.0.1:8766/?variant=b. Bouw daarna opnieuw zonder `--proef`.
- Aanzetten: vul `meetadres` en `actief` in `proeven.json` in. Zonder meetadres stopt de bouw.
- Het meetadres krijgt per bezoeker hooguit drie berichten: `gezien`, `knop` en `idee`, met de proef, de versie en de taal.
- Bij een verstuurd idee gaat de versie mee in het veld `proef`.
- Eigen bezoeken uitsluiten: open de homepage één keer met `?niet-meten`.
- Staat een proef aan, dan verandert de tekst over cookies in de privacyverklaring mee.

## Naar het definitieve adres

Zet in `bouw.py` `ADRES` op het nieuwe adres en `VINDBAAR` op `True`. Dan verdwijnt `noindex` en komt er een sitemap.
