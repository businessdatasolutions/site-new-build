# Site Business Data Solutions

Statische site in het Nederlands en Engels. Python bouwt de pagina's, zonder extra pakketten.
Live: https://businessdatasolutions.github.io/site-new-build/

- Bouwen: `python3 bouw.py`
- Bekijken: `python3 bekijk.py`, daarna http://127.0.0.1:8766/ (Engels: /en/)
- Tekst: `tekst/nl.json` en `tekst/en.json`. Vorm: `bron/`. Wijzig `uit/` nooit met de hand.
- Voor wie de site is: `voor_wie` in beide taalbestanden, in drie regels. Staat naast het logo op elke pagina, behalve de 404.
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
