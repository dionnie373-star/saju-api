"""독일어 띠별 2027 SEO 페이지 12개 생성: static_site/wissen/<slug>.html (+ sitemap, wissen/index 갱신).

실행: python3 tools/build_zodiac_pages.py
규칙: 전통 해석 톤("kann", "wird verbunden"), 사건·건강·재물 단정/보장 금지.
"""
import os
import re
import html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WISSEN = os.path.join(ROOT, "static_site", "wissen")
SITEMAP = os.path.join(ROOT, "static_site", "sitemap.xml")
TEMPLATE = os.path.join(WISSEN, "jahr-des-feuer-schafs-2027.html")

# idx = (Jahr - 4) % 12  ->  子0 ... 亥11
ANIMALS = [
    # slug, Name, Hanja, Element(Zweig), Polarität, Stichworte, Artikel
    ("ratte", "Ratte", "子", "Wasser", "Yang", "Klugheit, Anpassungsfähigkeit und Aufbruch"),
    ("ochse", "Ochse", "丑", "Erde", "Yin", "Ausdauer, Verlässlichkeit und Geduld"),
    ("tiger", "Tiger", "寅", "Holz", "Yang", "Mut, Tatkraft und Eigenständigkeit"),
    ("hase", "Hase", "卯", "Holz", "Yin", "Feingefühl, Harmonie und Diplomatie"),
    ("drache", "Drache", "辰", "Erde", "Yang", "Ausstrahlung, Gestaltungswille und Weite"),
    ("schlange", "Schlange", "巳", "Feuer", "Yin", "Tiefe, Beobachtungsgabe und Konzentration"),
    ("pferd", "Pferd", "午", "Feuer", "Yang", "Bewegung, Freiheitsdrang und Begeisterung"),
    ("schaf", "Schaf", "未", "Erde", "Yin", "Sanftheit, Kreativität und Mitgefühl"),
    ("affe", "Affe", "申", "Metall", "Yang", "Erfindungsgeist, Beweglichkeit und Witz"),
    ("hahn", "Hahn", "酉", "Metall", "Yin", "Genauigkeit, Auftritt und Ordnungssinn"),
    ("hund", "Hund", "戌", "Erde", "Yang", "Treue, Gerechtigkeitssinn und Schutzbedürfnis"),
    ("schwein", "Schwein", "亥", "Wasser", "Yin", "Großzügigkeit, Genussfähigkeit und Offenheit"),
]

STEM_ELEMENT = {0: "Metall", 1: "Metall", 2: "Wasser", 3: "Wasser", 4: "Holz", 5: "Holz",
                6: "Feuer", 7: "Feuer", 8: "Erde", 9: "Erde"}

# Beziehung des Zweigs zum Jahreszweig 未 (Schaf), nach klassischer Saju-Lehre
REL = {
    0: ("Reibung (子未, Hai)", "Ratte und Schaf gelten als „Schadenspaar“ (<em>Hai</em>): keine große Gegnerschaft, eher eine leise Reibung, ein Missverständnis hier, eine unterschiedliche Geschwindigkeit dort. Die Lehre liest das als Hinweis, Absprachen im Jahr 2027 etwas klarer zu halten."),
    1: ("Gegenüberstellung (丑未, Chong) und Reibung (丑戌未)", "Ochse und Schaf liegen im Tierkreis genau gegenüber (<em>Chong</em>) und bilden mit dem Hund zusätzlich eine „Strafe“-Konstellation (<em>Xing</em>). Traditionell liest man darin Bewegung, Veränderung und manchmal Spannung. Es ist keine „schlechte“, sondern eine bewegte Konstellation."),
    2: ("Keine klassische Sonderbeziehung", "Tiger und Schaf stehen in keiner der vier klassischen Beziehungen (Harmonie, Gegenüberstellung, Dreierbund, Reibung). Die Lehre liest dann weniger das Zeichen als dein persönliches Element und deine übrigen Säulen. Genau deshalb lohnt sich ein Blick auf dein eigenes Profil."),
    3: ("Dreierbund Holz (亥卯未)", "Hase, Schwein und Schaf bilden den „Dreierbund“ (<em>Sanhe</em>), der im Saju mit dem Element Holz verbunden wird: Wachstum und Anfang. Er gilt als verbindende, stützende Konstellation."),
    4: ("Keine klassische Sonderbeziehung", "Drache und Schaf stehen in keiner der vier klassischen Beziehungen. Beide gehören zur Erde, was die Lehre als „Gleichklang im Material“ beschreibt: viel Gemeinsames, wenig Spannung durch Gegensätze. Wie sich das bei dir zeigt, hängt von deinem übrigen Profil ab."),
    5: ("Südgruppe Feuer (巳午未)", "Schlange, Pferd und Schaf bilden die „Südgruppe“ (<em>Fangge</em>), die dem Feuer und dem Sommer zugeordnet wird. Im Jahr 2027 steht dein Zeichen damit in einer Gruppe mit dem Jahres-Schaf. Das wird traditionell als Verstärkung des Feuer-Themas gelesen."),
    6: ("Harmonie (午未, Liuhe)", "Pferd und Schaf bilden eine der „Sechs Harmonien“. In der Lehre gilt sie als freundliche, unterstützende Verbindung. Zusätzlich gehören beide zur Südgruppe (巳午未), die dem Feuer zugeordnet wird."),
    7: ("Dein eigenes Zeichen-Jahr", "2027 ist das Jahr deines eigenen Zeichens. Die Lehre sieht darin keinen „schlechten“ Jahrgang, sondern ein Jahr, in dem das eigene Zeichen besonders im Vordergrund steht: eine Einladung zum Innehalten, Bilanzieren und bewussten Entscheiden."),
    8: ("Keine klassische Sonderbeziehung", "Affe und Schaf stehen in keiner der vier klassischen Beziehungen. Im Elementkreislauf nährt Erde (Schaf) das Metall (Affe), ein Bild von Unterstützung, das die Lehre aber nur als Denkanstoß versteht."),
    9: ("Keine klassische Sonderbeziehung", "Hahn und Schaf stehen in keiner der vier klassischen Beziehungen. Im Elementkreislauf nährt Erde (Schaf) das Metall (Hahn), ein Bild von Unterstützung, das die Lehre als Denkanstoß versteht."),
    10: ("Reibung (丑戌未)", "Hund, Ochse und Schaf bilden zusammen eine „Strafe“-Konstellation (<em>Xing</em>). Gemeint ist weniger Strafe als Reibung: etwas, das sich nicht sofort fügt und Klärung braucht. Die Lehre versteht das als Einladung, Dinge bewusster zu ordnen."),
    11: ("Dreierbund Holz (亥卯未)", "Schwein, Hase und Schaf bilden den „Dreierbund“ (<em>Sanhe</em>), der im Saju mit dem Element Holz verbunden wird: Wachstum und Anfang. Er gilt als verbindende, stützende Konstellation."),
}

# Elementfluss: Zweig-Element des Tieres gegenüber Feuer (Stamm 丁) und Erde (Zweig 未) des Jahres
FLOW = {
    "Wasser": "Wasser trifft 2027 auf Feuer und Erde. Im Elementkreislauf „kontrolliert“ Erde das Wasser, und Wasser „löscht“ Feuer: ein Bild für gegenläufige Kräfte, das traditionell zu bewusstem Dosieren von Tempo und Kraft einlädt.",
    "Erde": "Erde trifft 2027 auf Feuer und Erde. Im Elementkreislauf „nährt“ Feuer die Erde: ein Bild für Rückenwind durch Wärme und Gleichklang, das die Lehre als Anregung versteht, bestehende Strukturen zu pflegen.",
    "Holz": "Holz trifft 2027 auf Feuer und Erde. Holz „nährt“ das Feuer, kann aber auch Erde „durchwurzeln“: ein Bild für viel Antrieb, den man bewusst lenken darf.",
    "Feuer": "Feuer trifft 2027 auf Feuer und Erde. Feuer „nährt“ die Erde: ein Bild für viel Energie, die Halt findet. Die Lehre erinnert daran, auch Ruhephasen einzuplanen.",
    "Metall": "Metall trifft 2027 auf Feuer und Erde. Feuer „schmilzt“ Metall, Erde „nährt“ es: ein Bild für Formung und Unterstützung zugleich, das zum Nachdenken über Klarheit und Weichheit einlädt.",
}

ART = {"ratte":"Die","ochse":"Der","tiger":"Der","hase":"Der","drache":"Der","schlange":"Die","pferd":"Das","schaf":"Das","affe":"Der","hahn":"Der","hund":"Der","schwein":"Das"}

PREFIX_END = '<div class="wrap">'


def births(idx):
    out = []
    for y in range(1948, 2021):
        if (y - 4) % 12 == idx:
            out.append(y)
    return out


def element_name(y):
    return STEM_ELEMENT[y % 10]


def page_slug(a):
    return f"{a[0]}-2027-koreanisches-horoskop"


def build(template_head, tail_tpl, idx, a):
    slug, name, hanja, el, pol, kw = a
    path = page_slug(a)
    title = f"{name} 2027: Koreanisches Horoskop im Jahr des Feuer-Schafs"
    desc = (f"Was bedeutet das Jahr des Feuer-Schafs 2027 (丁未) für das Zeichen {name}? "
            f"Saju-Symbolik, Beziehung zum Schaf, Geburtsjahre und Elemente, als traditionelle Deutung ohne Gewähr.")
    rel_title, rel_text = REL[idx]
    rows = ""
    for y in births(idx):
        rows += f"<tr><td>{y}</td><td>{element_name(y)}-{name}</td></tr>"
    others = " · ".join(
        f'<a href="/wissen/{page_slug(o)}">{o[1]}</a>' for o in ANIMALS if o[0] != slug)
    body = f"""<div class="wrap">
  <a class="back" href="/wissen/">← Alle Ratgeber</a>
  <h1>{name} im Jahr des Feuer-Schafs 2027</h1>
  <p class="lead">Das Jahr 2027 ist im koreanischen Saju das Jahr 丁未, das Feuer-Schaf. Wie dein Zeichen {name} ({hanja}) dazu steht, hängt von seinem Element, seiner Beziehung zum Schaf und von deinem persönlichen Profil ab. Dieser Beitrag erklärt die Symbolik, ohne Vorhersagen zu treffen.</p>

<h2>Das Zeichen {name} im Saju</h2>
<p>{ART[slug]} {name} (<strong>{hanja}</strong>) gehört im Saju zum Element <strong>{el}</strong> und ist <strong>{pol}</strong>. Traditionell werden mit ihm Stichworte wie {kw} verbunden. Das sind Symbole, keine festen Eigenschaften: Wie sie sich bei dir zeigen, bestimmen dein ganzes Profil und dein Leben.</p>

<h2>{name} und das Schaf: {rel_title}</h2>
<p>{rel_text}</p>

<h2>Elementfluss 2027</h2>
<p>{FLOW[el]}</p>
<p>2027 besteht aus <strong>Yin-Feuer (丁)</strong> und dem <strong>Schaf (未, Erde)</strong>. Mehr dazu: <a href="/wissen/jahr-des-feuer-schafs-2027">Das Jahr des Feuer-Schafs 2027 im Saju</a>.</p>

<h2>Geburtsjahre des Zeichens {name}</h2>
<p>Das Saju-Jahr beginnt um den 4. Februar (Ipchun). Wer im Januar oder Anfang Februar geboren wurde, gehört meist noch zum Zeichen des Vorjahres. Das Element des Jahres (Himmelsstamm) ergibt sich aus der letzten Ziffer.</p>
<table class="t"><tr><th>Geburtsjahr</th><th>Element-Zeichen</th></tr>{rows}</table>
<p>Das Element deines Geburtsjahres ist nur eine von vier Säulen. Dein Tageselement ist im Saju oft aufschlussreicher und lässt sich nicht aus dem Jahr ableiten.</p>

<h2>Was heißt das für dich?</h2>
<p>Die Symbolik lädt zu Fragen ein, etwa: Wo darf ich 2027 Tempo herausnehmen, und wo darf ich etwas anpacken? Wie die Elemente deines ganzen Profils auf das Feuer-Schaf treffen, zeigt dein persönlicher Ausblick.</p>

  <div class="cta">
    <h2>Dein kostenloser Ausblick auf 2027</h2>
    <p>Aus deinem Geburtsdatum (und, wenn du sie kennst, der Uhrzeit) berechnen wir deine Elemente und zeigen, wie sie auf das Feuer-Schaf-Jahr treffen, ohne E-Mail.</p>
    <a class="btn" href="/?src=cta-{slug}-2027">Meinen Ausblick ansehen</a>
  </div>
  <nav class="more"><strong>Andere Zeichen:</strong> {others}<br><a href="/wissen/">Alle Ratgeber</a></nav>
  <p class="note">Saju ist eine traditionelle Deutungslehre und dient hier der Unterhaltung und als persönliche Orientierung, ohne Gewähr. Es sind keine sicheren Vorhersagen und kein Ersatz für professionelle Beratung.</p>
</div>
"""
    head = template_head
    head = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)} | Palja</title>", head, flags=re.S)
    head = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{html.escape(desc, quote=True)}">', head)
    head = re.sub(r'<link rel="alternate" hreflang="[a-z]+" href="[^"]*">\n', "", head)
    head = head.replace("https://palja.de/wissen/jahr-des-feuer-schafs-2027", f"https://palja.de/wissen/{path}")
    head = re.sub(r'<meta property="og:title" content=".*?">', f'<meta property="og:title" content="{html.escape(title, quote=True)}">', head)
    head = re.sub(r'<meta property="og:description" content=".*?">', f'<meta property="og:description" content="{html.escape(desc, quote=True)}">', head)
    head = re.sub(r'"headline": ".*?", "description": ".*?",',
                  f'"headline": "{title}", "description": "{desc}",', head)
    tail = tail_tpl.replace("seo-feuer-schaf", f"seo-{slug}-2027")
    return head + body + tail


def main():
    src = open(TEMPLATE, encoding="utf-8").read()
    i = src.index(PREFIX_END)
    head = src[:i]
    j = src.index("</div>\n<script>")
    tail = src[j + len("</div>\n"):]
    for idx, a in enumerate(ANIMALS):
        out = build(head, tail, idx, a)
        with open(os.path.join(WISSEN, page_slug(a) + ".html"), "w", encoding="utf-8") as f:
            f.write(out)

    # sitemap
    sm = open(SITEMAP, encoding="utf-8").read()
    add = ""
    for a in ANIMALS:
        loc = f"https://palja.de/wissen/{page_slug(a)}"
        if loc not in sm:
            add += f"  <url><loc>{loc}</loc></url>\n"
    if add:
        sm = sm.replace("</urlset>", add + "</urlset>")
        open(SITEMAP, "w", encoding="utf-8").write(sm)

    # wissen/index: Abschnitt mit Tierzeichen-Links
    idxp = os.path.join(WISSEN, "index.html")
    h = open(idxp, encoding="utf-8").read()
    if "zodiac2027" not in h:
        items = "".join(
            f'<li><a href="/wissen/{page_slug(a)}">{a[1]} 2027: Koreanisches Horoskop</a>'
            f'<span class="d">{a[1]} ({a[2]}) im Jahr des Feuer-Schafs: Symbolik, Beziehung zum Schaf und Geburtsjahre.</span></li>'
            for a in ANIMALS)
        block = f'<h2 id="zodiac2027">Die zwölf Tierzeichen 2027</h2><ul>{items}</ul>\n'
        h = h.replace("</div><script", block + "</div><script", 1)
        open(idxp, "w", encoding="utf-8").write(h)
    print("ok", len(ANIMALS))


if __name__ == "__main__":
    main()
