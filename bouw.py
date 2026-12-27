#!/usr/bin/env python3
"""Bouwt de site in twee talen naar uit/: homepage, casussen, privacyverklaring en uitlegpagina, plus een 404-pagina.

Tekst en casussen staan in tekst/<taal>.json, vorm en beeld in bron/. Wijzig uit/ nooit met de hand.
Een casus toevoegen: één blok onder "projecten" in beide talen, plus bron/beeld/<id>.webp en casus-<id>.webp.
Gebruik: python3 bouw.py            bouwt de site zoals hij live komt
         python3 bouw.py --proef T1  bouwt met proef T1 aan, om lokaal te bekijken met ?variant=b
"""
import argparse, json, re, shutil
from html import escape as e
from pathlib import Path

HIER = Path(__file__).parent
UIT = HIER / "uit"
MAIL = "witek@businessdatasolutions.nl"
ADRES = "https://businessdatasolutions.github.io/site-new-build/"  # volledig adres, met / aan het eind
VINDBAAR = False  # True haalt noindex weg en maakt een sitemap. Pas doen op het definitieve adres.
WOORDEN = (150, 400)  # hoogste aantal woorden op de uitlegpagina na 1 en na 3 minuten, zonder de tekst die bij de lopende klok hoort
FORMSPREE = "https://formspree.io/f/xqkyqoez"  # hetzelfde formulier als op de huidige site
VINK = ('<svg class="vink" viewBox="0 0 24 24" aria-hidden="true"><rect x="1" y="1" width="22" height="22" rx="2"/>'
        '<path d="M6 12.5l4.2 4.5L18.5 7"/></svg>')


# Het logo uit het stijlboek, zonder de lege rand links, zodat de vuurtoren gelijk staat met de tekst eronder.
TOREN = ('<svg class="toren" viewBox="7.5 0 24.5 29" aria-hidden="true"><g fill="currentColor"><path d="M9 29 11 10h6l2 19zM8 8.5h12L19 10H9zM11 5h6v3.5h-6z"/><path d="M10.5 5Q10.5 1.5 14 1.5T17.5 5zM13.5 0h1v1.8h-1z"/></g>'
         '<path fill="var(--geel)" d="M13 6h2v2h-2z"/><path fill="none" stroke="var(--geel)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="m21 4 5 3-5 3m5-6 5 3-5 3"/></svg>')


def pad(taal):
    """Map van de voorpagina, de projectenpagina en de privacyverklaring en de uitlegpagina, vanaf uit/."""
    return ("", "projecten/", "privacy/", "agentic-softwaresysteem/") if taal == "nl" else ("en/", "en/projects/", "en/privacy/", "en/agentic-software-system/")


def ab(t, deel, maak):
    """Een onderdeel van de homepage. Staat er een proef op dit onderdeel aan, dan komen A en B allebei in de HTML."""
    p = t.get("proef")
    if not p or p["deel"] != deel:
        return maak(t)
    return f'<div class="v-a">{maak(t)}</div><div class="v-b">{maak(t | p["b"][t["taal"]])}</div>'


def proefkop(t):
    """Stijl en script die vóór het eerste beeld versie A of B kiezen."""
    if "proef" not in t:
        return ""
    kies = re.sub(r"^//.*\n", "", (HIER / "bron/kies.js").read_text(), flags=re.M).strip()
    return ('<style>.v-a,.versie-b .v-b{display:contents}.v-b,.versie-b .v-a{display:none}</style>\n'
            f'<script>{kies}({json.dumps(t["proef"]["nr"])});</script>\n')


def slot(t, privacy):
    """Slotblok met het formulier. Zonder script gaat het gewoon naar Formspree, met script blijft de bezoeker op de pagina."""
    f = {k: e(w) for k, w in t["formulier"].items()}
    return (f'<section id="kennismaken" class="creme"><div class="baan"><h2 id="k-kop">{e(t["k_kop"])}</h2><p class="lees">{e(t["k_tekst"])}</p>'
            f'<form class="idee" action="{FORMSPREE}" method="post" aria-labelledby="k-kop" data-bezig="{f["bezig"]}" data-fout="{f["fout"]}">'
            f'<label for="f-idee">{f["idee"]}</label><textarea id="f-idee" name="message" rows="5" placeholder="{f["hulp"]}" maxlength="5000" required></textarea>'
            f'<div class="twee"><p><label for="f-naam">{f["naam"]}</label><input id="f-naam" name="name" autocomplete="name" maxlength="100" required></p>'
            f'<p><label for="f-mail">{f["mail"]}</label><input id="f-mail" name="email" type="email" autocomplete="email" autocapitalize="none" spellcheck="false" maxlength="200" required></p>'
            f'<p class="breed"><label for="f-website">{f["website"]} <span>({f["optioneel"]})</span></label><input id="f-website" name="website" inputmode="url" autocomplete="url" autocapitalize="none" spellcheck="false" maxlength="200"></p></div>'
            f'<input type="hidden" name="_subject" value="{f["onderwerp"]}">'
            + ('<input type="hidden" name="proef" value="geen script">' if "proef" in t else "") +
            f'<p class="val" aria-hidden="true"><label>Laat leeg <input name="_gotcha" tabindex="-1" autocomplete="off"></label></p>'
            f'<button class="knop" type="submit">{e(t["k_knop"])}</button><p class="fout" role="alert"></p>'
            f'<p class="bij">{e(t["privacy"]["bij"])} <a href="{privacy}">{e(t["privacy"]["link"].lower())}</a>.</p></form>'
            f'<p class="dank" tabindex="-1" hidden>{f["dank"]}</p></div></section>')


def omhulsel(t, soort, titel, omschrijving, inhoud):
    """Kop, voet en head. soort: 0 = voorpagina, 1 = projecten, 2 = privacyverklaring (zonder formulier), 3 = uitleg."""
    if soort:
        t = {k: w for k, w in t.items() if k != "proef"}  # een proef loopt alleen op de homepage
    basis = "../" * pad(t["taal"])[soort].count("/")
    thuis = basis + pad(t["taal"])[0] or "./"
    ander = basis + pad(t["andere"])[soort] or "./"
    privacy = basis + pad(t["taal"])[2]
    eigen, vreemd = ADRES + pad(t["taal"])[soort], ADRES + pad(t["andere"])[soort]
    meet = f' data-meet="{e(t["proef"]["meetadres"] or "")}"' if "proef" in t else ""
    scripts = ["formulier.js"] * (soort != 2) + ["carrousel.js"] * (soort == 0) + ["webshop.js"] * (soort == 3) + ["meet.js"] * ("proef" in t)
    scripts = "\n".join(f'<script defer src="{basis}{s}"></script>' for s in scripts)
    return f"""<!doctype html>
<html lang="{t['taal']}"{meet}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titel)}</title>
<meta name="description" content="{e(omschrijving)}">
{"" if VINDBAAR else '<meta name="robots" content="noindex">'}
<link rel="canonical" href="{eigen}">
<link rel="alternate" hreflang="{t['taal']}" href="{eigen}">
<link rel="alternate" hreflang="{t['andere']}" href="{vreemd}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(titel)}">
<meta property="og:description" content="{e(omschrijving)}">
<meta property="og:url" content="{eigen}">
<meta property="og:image" content="{ADRES}beeld/delen-{t['taal']}.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{basis}beeld/logo.svg">
<link rel="stylesheet" href="{basis}site.css">
{proefkop(t)}{scripts}
</head>
<body>
<a class="overslaan" href="#inhoud">{e(t['overslaan'])}</a>
<header class="kop baan">
<a class="merk" href="{thuis}">{TOREN}<span>Business <br>Data <br>Solutions</span></a>
<p class="voor">{" <br>".join(map(e, t["voor_wie"]))}</p>
<nav><a href="{ander}" lang="{t['andere']}" hreflang="{t['andere']}" aria-label="{e(t['andere_naam'])} ({t['andere'].upper()})"><span class="lang">{e(t['andere_naam'])}</span><span class="kort">{t['andere'].upper()}</span></a></nav>
</header>
<main id="inhoud">
{inhoud}
{'' if soort == 2 else slot(t, privacy)}
</main>
<footer class="voet baan"><span>{e(t['voet'])}</span><a href="{privacy}">{e(t["privacy"]["link"])}</a><a href="mailto:{MAIL}">{MAIL}</a></footer>
</body>
</html>
"""


def kop(t):
    """De kop met de foto. De foto is gegenereerd en gespiegeld, zodat ze naar de kop kijkt."""
    gisteren, jij, wij = map(e, t["h1"])
    basis = "../" * pad(t["taal"])[0].count("/")
    boven = f'<span class="gisteren">{gisteren}</span> ' if gisteren else ""
    return (f'<h1><span class="jij"><span class="baan">{boven}<span>{jij}</span></span>'
            f'<img class="aha" src="{basis}beeld/aha-los.webp" width="1200" height="1173" fetchpriority="high" alt=""></span> '
            f'<span class="wij"><span class="baan">{wij}</span></span></h1>')


def eerste(t):
    """Het eerste scherm. Kop, uitleg en knop kunnen elk in een proef zitten."""
    uitleg = ab(t, "uitleg", lambda t: f'<p class="uitleg">{e(t["uitleg"])}</p>')
    knop = ab(t, "knop", lambda t: f'<a class="knop" href="{t["knop_naar"]}">{e(t["knop"])}</a>')
    return ab(t, "kop", kop) + f'<div class="wij"><div class="baan">{uitleg}{knop}</div></div>'


def merk(p, basis):
    """Het merkteken van het product, met de naam. Heeft een product geen merkteken, dan staat er alleen de naam."""
    if p["id"] == "plinkie":
        return f'<img src="{basis}beeld/merk-plinkie.svg" height="36" alt="Plinkie">'
    if p["id"] == "bonnenmonster":
        return f'<img src="{basis}beeld/merk-bonnenmonster.webp" width="36" height="36" alt="">{e(p["naam"])}'
    return e(p["naam"])


def kaart(p, basis, casussen, lees):
    """Eén casus als kaart: foto, cijfer en tekstvlak. De link in de kop maakt de hele kaart klikbaar."""
    cijfer, label, kop, tekst = map(e, p["kaart"])
    return (f'<article class="casus {p["id"]}"><img src="{basis}beeld/casus-{p["id"]}.webp" width="1200" height="900" loading="lazy" alt="">'
            f'<p class="cijfer"><b>{cijfer}</b>{label and " " + label}</p><div class="vlak"><p class="product">{merk(p, basis)}</p><h3><a href="{casussen}#{p["id"]}">{kop}</a></h3>'
            f'<p>{tekst}</p><span class="lees-door" aria-hidden="true">{e(lees)}</span></div></article>')


def ambitiekaart(t, basis):
    """Kaart naast de werkwijze, in de vorm van een casuskaart. De vrouw is geen klant."""
    groot, klein = map(e, t["a_label"])
    drie = " ".join(f"<span>{VINK}{e(w)}</span>" for w in t["drie"])
    return (f'<aside class="casus ambitiekaart"><img src="{basis}beeld/ambitie.webp" width="1000" height="1000" loading="lazy" alt="">'
            f'<p class="cijfer"><b>{groot}</b>{klein and " " + klein}</p><div class="vlak"><h3>{drie}</h3>'
            f'<p class="kies">{e(t["kies"])}</p><a class="knop" href="#kennismaken">{e(t["k_knop"])}</a></div></aside>')


def nu_nieuw(t, uitleg):
    """Vraag onder de casussen: de webshop uit de demo, nu in kleur en nieuw nog leeg. De link gaat naar de demo."""
    w, d = json.loads((HIER / "webshop.json").read_text()), t["uitlegpagina"]["demo"]
    kop, tekst, knop = map(e, t["c_vraag"])
    def winkel(naam, balk="", kleur=None):
        stukken = "".join(f'<li><div class="stof"><i class="{p["vorm"]}" style="--kleur:{w["kleuren"][kleur or p["kleuren"][0]]}"></i></div></li>' for p in w["producten"])
        return f'<div class="winkel{" leegstaand" if balk else ""}"><p class="raam"><u></u><u></u><u></u><span>{e(naam)}</span></p><div class="etalage">{balk}<ul>{stukken}</ul></div></div>'
    balk = f'<p class="balkje">{"<i></i>" * len(w["kleuren"])}</p>'
    return (f'<div class="nunieuw"><div><h2>{kop}</h2><p>{tekst}</p><a class="hoofd" href="{uitleg}#demo">{knop}</a></div>'
            f'<div class="twee" aria-hidden="true">{winkel(d["nu"])}{winkel(d["nieuw"], balk, "wit")}</div></div>')


def voorpagina(t):
    basis = "../" * pad(t["taal"])[0].count("/")
    casussen = basis + pad(t["taal"])[1]
    stappen = "".join(f"<li><h3>{e(a)}</h3><p>{e(b)}</p><p class='voordeel'>{e(c)}</p></li>" for a, b, c in t["w_stappen"])
    uitleg = basis + pad(t["taal"])[3]
    stappen = stappen.replace(e(t["u_link"]), f'<a href="{uitleg}">{e(t["u_link"])}</a>', 1)
    soort, dia, van, terug, verder = map(e, t["cr"])
    aantal = len(t["projecten"])
    kaarten = "".join(f'<div role="group" aria-roledescription="{dia}" aria-label="{i} {van} {aantal}">{kaart(p, basis, casussen, t["c_link"])}</div>'
                      for i, p in enumerate(t["projecten"], 1))
    return omhulsel(t, 0, t["titel"], t["omschrijving"], f"""<div class="eerste">{eerste(t)}</div>
<section id="bewijs" class="carrousel" aria-roledescription="{soort}" aria-labelledby="casussen"><div class="baan"><div class="carrousel-kop"><h2 id="casussen">{e(t['c_kop'])}</h2>
<div class="pijlen" hidden><p role="status"></p><button type="button" aria-label="{terug}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 5l-7 7 7 7"/></svg></button><button type="button" aria-label="{verder}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.5 5l7 7-7 7"/></svg></button></div></div>
<div class="kaarten" role="group" aria-labelledby="casussen">{kaarten}</div>
{nu_nieuw(t, uitleg)}</div></section>
<section id="werkwijze"><div class="baan naast"><div><h2>{e(t['w_kop'])}</h2><p class="lees">{e(t['w_tekst'])}</p><ol class="stappen">{stappen}</ol></div>{ambitiekaart(t, basis)}</div></section>""")


def deel(d):
    """Eén alinea, of een alinea met een lijst van functies."""
    if isinstance(d, str):
        return e(d)
    return e(d["tekst"]) + "<ul>" + "".join(f"<li><b>{e(a)}</b> {e(b)}</li>" for a, b in d["functies"]) + "</ul>"


def projectenpagina(t):
    basis = "../" * pad(t["taal"])[1].count("/")
    kaarten = ""
    for i, p in enumerate(t["projecten"]):
        delen = "".join(f"<div><dt>{e(k)}</dt><dd>{deel(d)}</dd></div>" for k, d in zip(t["pr_koppen"], p["delen"], strict=True))
        link = f'<a class="door" href="{e(p["url"])}">{e(p["link"])}</a>' if "url" in p else ""
        laden = 'fetchpriority="high"' if i == 0 else 'loading="lazy"'
        kaarten += (f'<article class="project" id="{p["id"]}"><img src="{basis}beeld/{p["id"]}.webp" width="780" height="984" {laden} alt="{e(p["alt"])}">'
                    f'<div><h2>{e(p["naam"])}</h2><p class="wat">{e(p["wat"])}</p><dl>{delen}</dl>{link}</div></article>')
    return omhulsel(t, 1, t["pr_titel"], t["pr_omschrijving"],
                    f'<div class="eerste-kort baan"><h1>{e(t["pr_kop"])}</h1><p class="uitleg">{e(t["pr_tekst"])}</p></div><div class="baan">{kaarten}<p class="noot">{e(t["pr_noot"])}</p></div>')


def privacypagina(t):
    """Tekst tussen [[ ]] moet nog worden ingevuld en valt daarom op de pagina op."""
    p = t["privacy"]
    alles = [[k, [p["cookies_proef"]] if "proef" in t and "cookies" in k else al] for k, al in p["delen"]]
    def rijk(w):
        w = e(w).replace(MAIL, f'<a href="mailto:{MAIL}">{MAIL}</a>')
        w = w.replace("autoriteitpersoonsgegevens.nl", '<a href="https://www.autoriteitpersoonsgegevens.nl/">autoriteitpersoonsgegevens.nl</a>')
        return re.sub(r"\[\[(.*?)\]\]", r"<mark>\1</mark>", w)
    delen = "".join(f"<section><h2>{e(kop)}</h2>" + "".join(
        "<ul>" + "".join(f"<li>{rijk(x)}</li>" for x in a) + "</ul>" if isinstance(a, list) else f"<p>{rijk(a)}</p>" for a in alineas) + "</section>"
        for kop, alineas in alles)
    return omhulsel(t, 2, p["titel"], p["omschrijving"],
                    f'<div class="baan privacy"><h1>{e(p["kop"])}</h1><p class="datum">{e(p["datum"])}</p><p>{rijk(p["intro"])}</p>{delen}</div>')


def webshopdemo(t, basis):
    """De demo met de webshop, plus de tekst die de bezoeker in eigen tempo leest tot en met Live. Zonder script staan er alleen de stappen."""
    d, w = t["uitlegpagina"]["demo"], json.loads((HIER / "webshop.json").read_text())
    stukken = [s for s in ("shirt", "broek") if all((HIER / f"bron/beeld/paspop/{p}-{s}-000.webp").exists() for p in w["personen"])]
    if len(d["boom"]) != len(w["bladeren"]) or len(d["producten"]) != len(w["producten"]) or d["kleuren"].keys() != w["kleuren"].keys() or len(d["spel"]) != len(w["klok"]["spel"]):
        raise SystemExit(f"De demo ({t['taal']}) past niet bij webshop.json: ideeën, producten, kleuren of spel")
    data = json.dumps(w | {"tekst": d, "basis": basis, "stukken": stukken, "knop": t["k_knop"]}, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    html = (f'<script type="application/json">{data}</script><div class="speel" hidden><h3 class="stap" role="status"></h3>'
            f'<div class="bediening"><p class="wacht" hidden><i></i><span></span></p><button type="button" class="hoofd"></button><button type="button" class="volg pauze"></button><button type="button" class="volg resultaat">{e(d["resultaat"])}</button></div>'
            '<div class="toneel"></div></div>')
    return html, " ".join([*(d["stappen"][i] for i in (0, 1, 4, 5)), d["idee"][0], d["opdracht"]])


def uitlegpagina(t):
    """Wat het is en wat het oplevert, elk binnen een woordbudget. Het deel over de investering volgt als er bedragen zijn."""
    u, basis = t["uitlegpagina"], "../" * pad(t["taal"])[3].count("/")
    winst, drie = u["oplevert"]
    klant = u["wens"][0][0]
    stappen = "".join(f'<li{" class=klant" if a == klant else ""}><span class="wie">{e(a)}</span> {e(b)}</li>' for a, b in u["wens"])
    langst = max(d for *_, d in u["duur"])
    demo, zelf = webshopdemo(t, basis)
    deel1 = (f'<h1>{e(u["kop"])}</h1>' + "".join(f'<p class="uitleg">{e(a)}</p>' for a in u["wat"]),
             f'<h2>{e(u["wens_kop"])}</h2><p>{e(u["wens_tekst"])}</p>')
    deel2 = (f'<h2>{e(winst)}</h2><dl class="winst">' + "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in u["winst"]) + "</dl>"
             f'<h3>{e(u["duur_kop"])}</h3><ul class="duur">'
             + "".join(f'<li>{e(a)} <span class="balk" style="--deel:{d / langst:.3f}">{e(b)}</span></li>' for a, b, d in u["duur"]) + "</ul>")
    tel = lambda h: len(re.sub(r"<[^>]+>", " ", h).split())
    een_w = tel(" ".join(deel1) + zelf); drie_w = een_w + tel(deel2)
    if een_w > WOORDEN[0] or drie_w > WOORDEN[1]:
        raise SystemExit(f"Uitlegpagina ({t['taal']}) is te lang: {een_w} en {drie_w} woorden, hoogstens {WOORDEN}")
    tijden = f'<p class="leestijd"><a href="#oplevert">{e(winst)} ({e(drie)})</a></p>'
    return omhulsel(t, 3, u["titel"], u["omschrijving"],
                    f'<div class="eerste-kort baan">{deel1[0]}{tijden}</div>'
                    f'<div class="baan"><section class="uitlegdeel demo" id="demo">{deel1[1]}{demo}<ol class="wens">{stappen}</ol></section>'
                    f'<section class="uitlegdeel" id="oplevert">{deel2}<a class="door" href="{basis}{pad(t["taal"])[1]}">{e(u["casussen"])}</a></section></div>')


def nietgevonden(talen):
    """GitHub Pages toont deze pagina op elk onbekend adres. Daarom zijn de links hier volledig."""
    delen = "".join(f'<div lang="{t["taal"]}"><h1>{e(t["niet_gevonden"][0])}</h1><p><a href="{ADRES}{pad(t["taal"])[0]}">{e(t["niet_gevonden"][1])}</a></p></div>' for t in talen)
    return f"""<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>404 · Business Data Solutions</title>
<meta name="robots" content="noindex">
<link rel="icon" href="{ADRES}beeld/logo.svg">
<link rel="stylesheet" href="{ADRES}site.css">
</head>
<body>
<header class="kop baan"><a class="merk" href="{ADRES}">{TOREN}<span>Business <br>Data <br>Solutions</span></a></header>
<main class="baan nietgevonden">{delen}</main>
</body>
</html>
"""


def kies_proef(nr):
    """De proef die meegebouwd wordt. Live mag alleen met een meetadres, want zonder telling is er geen uitslag."""
    instel = json.loads((HIER / "proeven.json").read_text())
    if not nr and instel["actief"] and not instel["meetadres"]:
        raise SystemExit("proeven.json: een proef kan pas live als meetadres is ingevuld")
    nr = nr or instel["actief"]
    return {"proef": instel["proeven"][nr] | {"nr": nr, "meetadres": instel["meetadres"]}} if nr else {}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--proef", help="nummer uit proeven.json, alleen om lokaal te bekijken")
    proef = kies_proef(p.parse_args().proef)
    talen = [proef | json.loads((HIER / "tekst" / f"{x}.json").read_text()) for x in ("nl", "en")]
    a, b = talen
    if a.keys() != b.keys() or [p["id"] for p in a["projecten"]] != [p["id"] for p in b["projecten"]]:
        raise SystemExit(f"De talen lopen niet gelijk: {a.keys() ^ b.keys() or 'projecten'}")
    shutil.rmtree(UIT, ignore_errors=True)
    shutil.copytree(HIER / "bron", UIT)
    (UIT / "kies.js").unlink()
    if not proef:
        (UIT / "meet.js").unlink()
    paden = []
    for t in talen:
        for map_, maak in zip(pad(t["taal"]), (voorpagina, projectenpagina, privacypagina, uitlegpagina), strict=True):
            p = UIT / map_ / "index.html"
            p.parent.mkdir(parents=True, exist_ok=True)
            html = maak(t)
            if "<mark>" in html:
                raise SystemExit(f"Nog in te vullen tekst tussen [[ ]] op {map_ or '/'}")
            p.write_text(html)
            paden.append(map_)
    (UIT / "404.html").write_text(nietgevonden(talen))
    if VINDBAAR:
        (UIT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                         + "".join(f"<url><loc>{ADRES}{x}</loc></url>" for x in paden) + "</urlset>\n")
    print(f"Gebouwd: {len(paden)} pagina's en een 404 in uit/, proef: {proef['proef']['nr'] if proef else 'geen'}")


if __name__ == "__main__":
    main()
