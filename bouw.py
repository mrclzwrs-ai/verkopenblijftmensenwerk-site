#!/usr/bin/env python3
"""Maakt van index.html per taal een eigen pagina met de tekst er echt in: /nl/ /en/ /de/ /fr/ /es/, plus sitemap.xml.

Zoekmachines en AI-zoekers lezen vaak geen scripts. Daarom moet de tekst in de pagina zelf staan.
NA ELKE WIJZIGING aan index.html: python3 bouw.py, en alles samen opslaan. Nooit in de mappen nl/ en/ de/ fr/ es/ zelf werken.
"""
import html, json, re
from datetime import date
from pathlib import Path

HIER = Path(__file__).resolve().parent
SITE, TALEN = "https://verkopenblijftmensenwerk.nl", ["nl", "en", "de", "fr", "es"]
KOP = {
    "nl": ("Online verkopen leren? Verkoopcursus met gratis les 0 · Marcel Zweers", "Leer online verkopen van Marcel Zweers, met 50 jaar verkoopervaring. Verkopen blijft mensenwerk: tien lessen, stap voor stap. Begin gratis met les 0."),
    "en": ("Learn to sell online · Sales course with a free lesson 0 · Sell Like a Human", "Learn to sell online from Marcel Zweers, with 50 years of sales experience. An honest method, step by step. Lesson 0 is free and in English."),
    "de": ("Online verkaufen lernen · Verkaufskurs mit kostenloser Lektion 0", "Online verkaufen lernen mit Marcel Zweers und 50 Jahren Verkaufserfahrung. Eine ehrliche Methode, Schritt für Schritt. Lektion 0 ist kostenlos."),
    "fr": ("Apprendre à vendre en ligne · Cours de vente, leçon 0 gratuite", "Apprenez à vendre en ligne avec Marcel Zweers et ses 50 ans d'expérience de la vente. Une méthode honnête, pas à pas. La leçon 0 est gratuite."),
    "es": ("Aprender a vender por internet · Curso de ventas con lección 0 gratis", "Aprende a vender por internet con Marcel Zweers y sus 50 años de experiencia en ventas. Un método honesto, paso a paso. La lección 0 es gratis."),
}
e = lambda s: html.escape(s, quote=False)
a = lambda s: html.escape(s, quote=True)


def gegevens(taal, i, T):
    """Dezelfde feiten als op de pagina, in de vorm die Google en AI-zoekers direct begrijpen."""
    naam = "Sell Like a Human" if taal == "en" else "Verkopen blijft mensenwerk"
    marcel = {"@type": "Person", "@id": SITE + "/#marcel", "name": "Marcel Zweers", "jobTitle": "Sales Coach", "image": SITE + "/marcel.jpg", "url": SITE + "/",
              "description": T["a5"][i], "sameAs": ["https://www.instagram.com/verkopenblijftmensenwerk/", "https://www.instagram.com/sell.like.a.human/"]}
    cursus = {"@type": "Course", "@id": SITE + "/#cursus", "name": naam, "alternateName": "Verkopen blijft mensenwerk" if taal == "en" else "Sell Like a Human",
              "description": KOP[taal][1], "url": f"{SITE}/{taal}/", "inLanguage": "nl", "provider": {"@id": SITE + "/#marcel"}, "teaches": T["a1"][i],
              "offers": [{"@type": "Offer", "category": "Paid", "price": "67", "priceCurrency": "EUR", "url": "https://payhip.com/b/8xYko"}],
              "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "Online", "instructor": {"@id": SITE + "/#marcel"}}}
    paren = [("v%d" % n, "a%d" % n) for n in range(1, 6)] + [("p_t", "p_p")]
    faq = {"@type": "FAQPage", "inLanguage": taal, "mainEntity": [{"@type": "Question", "name": T[v][i], "acceptedAnswer": {"@type": "Answer", "text": T[w][i]}} for v, w in paren]}
    return {"@context": "https://schema.org", "@graph": [marcel, cursus, faq]}


def pagina(bron, T, taal, plek):
    i = TALEN.index(taal)
    s = re.sub(r"<!--seo-->.*?<!--/seo-->\n?", "", bron, flags=re.S)
    s = re.sub(r'<html lang="\w+">', f'<html lang="{taal}">', s, count=1)
    s = re.sub(r"<title>.*?</title>", lambda _: f"<title>{e(KOP[taal][0])}</title>", s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', lambda _: f'<meta name="description" content="{a(KOP[taal][1])}">', s, count=1)
    r = ["<!--seo-->", f'<link rel="canonical" href="{SITE}/{taal}/">'] + [f'<link rel="alternate" hreflang="{t}" href="{SITE}/{t}/">' for t in TALEN]
    r += [f'<link rel="alternate" hreflang="x-default" href="{SITE}/">', f'<meta property="og:title" content="{a(KOP[taal][0])}">', f'<meta property="og:description" content="{a(KOP[taal][1])}">',
          '<meta property="og:type" content="website">', f'<meta property="og:url" content="{SITE}/{taal}/">', f'<meta property="og:image" content="{SITE}/marcel.jpg">',
          '<script type="application/ld+json">' + json.dumps(gegevens(taal, i, T), ensure_ascii=False).replace("</", "<\\/") + "</script>", "<!--/seo-->"]
    s = s.replace("</head>", "\n".join(r) + "\n</head>", 1)
    deel = s.index("<script>\n(function(){")
    lijf, n = re.subn(r'(<(\w+)\b[^>]*\sdata-t="(\w+)"[^>]*>)([^<]*)(</\2>)', lambda m: m.group(1) + e(T[m.group(3)][i]) + m.group(5), s[:deel])
    assert n == len(re.findall(r'\sdata-t="', s[:deel])), "niet elk data-t-vak is gevuld"
    naam = "Sell Like a Human" if taal == "en" else "Verkopen blijft mensenwerk"
    lijf = re.sub(r'(class="cnaam"[^>]*>)[^<]*', lambda m: m.group(1) + naam, lijf)
    les = "https://payhip.com/b/Ryw2M" if taal == "nl" else "/lesson-0/"
    lijf = re.sub(r'(class="les0" href=")[^"]*', lambda m: m.group(1) + les, lijf)
    insta = "sell.like.a.human" if taal == "en" else "verkopenblijftmensenwerk"
    lijf = re.sub(r'(id="insta" href=")[^"]*("[^>]*>)[^<]*', lambda m: f"{m.group(1)}https://www.instagram.com/{insta}/{m.group(2)}@{insta}", lijf)
    lijf = re.sub(r'(id="taalnoot" style="display:)\w+', lambda m: m.group(1) + ("none" if taal == "nl" else "block"), lijf)
    return lijf + s[deel:]


def bouw():
    bron = (HIER / "index.html").read_text()
    T = json.JSONDecoder().raw_decode(bron[bron.index("var T=") + 6:])[0]
    for plek in [""] + TALEN:
        (HIER / plek).mkdir(exist_ok=True)
        (HIER / plek / "index.html").write_text(pagina(bron, T, plek or "nl", plek))
    nu = date.today().isoformat()
    alt = "".join(f'<xhtml:link rel="alternate" hreflang="{t}" href="{SITE}/{t}/"/>' for t in TALEN) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}/"/>'
    rijen = [f"  <url><loc>{SITE}/{t}/</loc><lastmod>{nu}</lastmod>{alt}</url>" for t in TALEN] + [f"  <url><loc>{SITE}/{p}/</loc></url>" for p in ("lesson-0", "start")]
    (HIER / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(rijen) + "\n</urlset>\n")


if __name__ == "__main__":
    bouw(); print("klaar")
