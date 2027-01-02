"""Enrich three DE core guides with unique depth (tables, worked examples, FAQ + FAQPage JSON-LD).

Idempotent: every block carries a marker comment; re-running does nothing.
Usage: python3 tools/enrich_core_de2.py
"""
import json
import pathlib

W = pathlib.Path(__file__).resolve().parent.parent / "static_site" / "wissen"


def faq_ld(items):
    return ('<script type="application/ld+json">' + json.dumps({
        "@context": "https://schema.org", "@type": "FAQPage", "inLanguage": "de",
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]},
        ensure_ascii=False) + "</script>\n")


def faq_html(items):
    out = "<h2>Häufige Fragen</h2>\n"
    for q, a in items:
        out += f"<h3>{q}</h3>\n<p>{a}</p>\n"
    return out


def apply(fname, marker, body_html, faq_items, before="  <div class=\"cta\">", replace=None):
    p = W / fname
    s = p.read_text(encoding="utf-8")
    if marker in s:
        print("skip", fname)
        return
    if replace:
        old, new = replace
        assert old in s, (fname, "replace anchor missing")
        s = s.replace(old, new, 1)
    block = f"<!--{marker}-->\n{body_html}\n{faq_html(faq_items)}\n"
    assert before in s, (fname, "anchor missing")
    i = s.rindex(before)
    s = s[:i] + block + s[i:]
    s = s.replace("<style>", faq_ld(faq_items) + "<style>", 1)
    p.write_text(s, encoding="utf-8")
    print("ok", fname)


# ---------------------------------------------------------------- Seollal
SEO_FAQ = [
    ("Ist Seollal dasselbe wie das chinesische Neujahr?",
     "Beide folgen dem Mondkalender und fallen meist auf denselben Tag. Die Bräuche unterscheiden sich aber: "
     "In Korea stehen Charye, Sebae und Tteokguk im Mittelpunkt. Weil jedes Land nach seiner eigenen Ortszeit rechnet, "
     "kann das Datum in seltenen Jahren um einen Tag abweichen."),
    ("Warum ändert sich das Datum von Seollal jedes Jahr?",
     "Seollal ist der erste Tag des ersten Mondmonats. Ein Mondjahr ist kürzer als ein Sonnenjahr, deshalb wandert das "
     "Datum und liegt zwischen Ende Januar und Mitte Februar."),
    ("Welches Tierzeichen habe ich, wenn ich zwischen Ipchun und Seollal geboren bin?",
     "Das hängt vom System ab. Im Saju zählt Ipchun (um den 4. Februar), im Alltagshoroskop nach dem Mondkalender zählt Seollal. "
     "In der Tabelle oben siehst du für 2027 die Tage, an denen beide auseinanderliegen."),
]

SEO_BODY = """<h2>Seollal und Ipchun 2025 bis 2028 im Vergleich</h2>
<p>Die Lücke zwischen Seollal und Ipchun ist jedes Jahr anders. Mal kommt das Mondneujahr früher, mal später als der Frühlingsbeginn. Genau dazwischen können zwei Tierzeichen gelten.</p>
<table class="t">
<tr><th>Jahr</th><th>Seollal</th><th>Ipchun (ca.)</th><th>Neues Jahr im Saju</th><th>Wer in der Lücke geboren ist</th></tr>
<tr><td>2025</td><td>29. Januar</td><td>3. Februar</td><td>乙巳 Holz-Schlange</td><td>29. Jan. bis 2. Feb.: Mondkalender schon Schlange, Saju noch Drache</td></tr>
<tr><td>2026</td><td>17. Februar</td><td>4. Februar</td><td>丙午 Feuer-Pferd</td><td>4. bis 16. Feb.: Saju schon Pferd, Mondkalender noch Schlange</td></tr>
<tr><td>2027</td><td>6. Februar</td><td>4. Februar</td><td>丁未 Feuer-Schaf</td><td>4. und 5. Feb.: Saju schon Schaf, Mondkalender noch Pferd</td></tr>
<tr><td>2028</td><td>26. Januar</td><td>4. Februar</td><td>戊申 Erde-Affe</td><td>26. Jan. bis 3. Feb.: Mondkalender schon Affe, Saju noch Schaf</td></tr>
</table>
<p>Die Ipchun-Tage sind gerundet. Der genaue Zeitpunkt wechselt jedes Jahr um einige Stunden und ist in der Lücke entscheidend. Die Seollal-Daten sind die Neujahrstage des jeweiligen Jahres.</p>

<h2>2027 im Detail: welches Tier an welchem Tag?</h2>
<table class="t">
<tr><th>Geburtstag 2027</th><th>Saju</th><th>Mondkalender (Alltagshoroskop)</th></tr>
<tr><td>1. Januar bis 3. Februar</td><td>Feuer-Pferd (Vorjahr 2026)</td><td>Feuer-Pferd</td></tr>
<tr><td>4. und 5. Februar</td><td>Feuer-Schaf</td><td>Feuer-Pferd</td></tr>
<tr><td>ab 6. Februar</td><td>Feuer-Schaf</td><td>Feuer-Schaf</td></tr>
</table>
<p>Am 4. Februar entscheidet die Uhrzeit, wann genau Ipchun eintritt. Wenn du um diese Zeit geboren bist oder ein Kind erwartest, prüfe das Datum mit Uhrzeit, zum Beispiel im kostenlosen Profil.</p>"""


# ------------------------------------------------------------ Sternzeichen
SV_FAQ = [
    ("Kann ich Schütze und Drache sein?",
     "Ja. Sternzeichen und Saju-Tier folgen unabhängigen Regeln, deshalb sind alle zwölf mal zwölf Kombinationen möglich."),
    ("Warum steht in der Zeitung ein anderes chinesisches Tierzeichen als im Saju?",
     "Viele Horoskope wechseln das Tier mit dem Mondneujahr (Ende Januar bis Mitte Februar). Das Saju wechselt mit Ipchun um den 4. Februar. "
     "Wer in diesem Fenster geboren ist, kann zwei Tiere bekommen. Mehr dazu unter Seollal und im Beitrag zum chinesischen Neujahr."),
    ("Brauche ich die Geburtsuhrzeit?",
     "Für das Sternzeichen in der Regel nicht, außer am Tag des Wechsels. Für die Stundensäule im Saju und für Geburten um Ipchun ist die Uhrzeit wichtig."),
]

SV_BODY = """<h2>Beispiele: dasselbe Datum, zwei Lesarten</h2>
<p>Die folgenden Geburtstage zeigen, wo sich die beiden Systeme unterscheiden. Die Saju-Spalte nutzt das Jahr mit Beginn um den 4. Februar.</p>
<table class="t">
<tr><th>Geburtsdatum</th><th>Sternzeichen</th><th>Saju-Jahr</th><th>Warum</th></tr>
<tr><td>15. Januar 1995</td><td>♑ Steinbock</td><td>1994, Holz-Hund</td><td>Januar liegt vor Ipchun: im Saju noch das Vorjahr</td></tr>
<tr><td>25. Januar 2000</td><td>♒ Wassermann</td><td>1999, Erde-Hase</td><td>Neues Sternzeichen, aber noch das alte Saju-Jahr</td></tr>
<tr><td>10. Februar 1995</td><td>♒ Wassermann</td><td>1995, Holz-Schwein</td><td>Nach Ipchun gilt das neue Saju-Jahr</td></tr>
<tr><td>10. Februar 2000</td><td>♒ Wassermann</td><td>2000, Metall-Drache</td><td>Nach Ipchun gilt das neue Saju-Jahr</td></tr>
</table>

<h2>Welche Sternzeichen betrifft der Jahreswechsel?</h2>
<table class="t">
<tr><th>Sternzeichen</th><th>Zeitraum (ca.)</th><th>Saju-Jahr</th></tr>
<tr><td>♑ Steinbock</td><td>22. Dez. bis 19. Jan.</td><td>Im Januar: noch das Vorjahr</td></tr>
<tr><td>♒ Wassermann</td><td>20. Jan. bis 18. Feb.</td><td>Bis 3. Feb.: Vorjahr, ab 4. Feb.: neues Jahr</td></tr>
<tr><td>♓ Fische</td><td>19. Feb. bis 20. März</td><td>Neues Saju-Jahr</td></tr>
</table>
<p>Alle anderen Sternzeichen liegen in der Jahresmitte und haben dasselbe Saju-Jahr wie das Kalenderjahr.</p>"""


# ------------------------------------------------------------------ Drache
DR_FAQ = [
    ("Welches Element hat der Drache im Saju?",
     "Der Drache (辰) gehört zum Element Erde und ist Yang. Dein persönliches Element im Geburtsjahr hängt zusätzlich vom Himmelsstamm ab, "
     "also von der letzten Ziffer des Jahres."),
    ("Bin ich Drache, wenn ich im Januar geboren bin?",
     "Wenn das Drachenjahr das Vorjahr ist, gehörst du im Saju erst ab Ipchun (um den 4. Februar) zum Drachen. Beispiel: Wer im Januar 2000 geboren ist, "
     "ist im Saju noch Erde-Hase und wird erst ab Anfang Februar 2000 Metall-Drache."),
    ("Ist 2027 ein gutes oder schlechtes Jahr für den Drachen?",
     "Das Saju kennt keine pauschale Antwort pro Tierzeichen. Drache und Schaf stehen in keiner klassischen Beziehung, wie oben beschrieben. "
     "Was das Jahr für dich bedeutet, hängt von deinem ganzen Profil ab. Es sind keine Vorhersagen."),
]

DR_TABLE_OLD = ('<table class="t"><tr><th>Geburtsjahr</th><th>Element-Zeichen</th></tr><tr><td>1952</td><td>Wasser-Drache</td></tr>'
                '<tr><td>1964</td><td>Holz-Drache</td></tr><tr><td>1976</td><td>Feuer-Drache</td></tr><tr><td>1988</td><td>Erde-Drache</td></tr>'
                '<tr><td>2000</td><td>Metall-Drache</td></tr><tr><td>2012</td><td>Wasser-Drache</td></tr></table>')
DR_TABLE_NEW = """<table class="t"><tr><th>Geburtsjahr</th><th>Element-Zeichen</th><th>Jahrespaar</th><th>Farbbild in Korea</th></tr>
<tr><td>1952</td><td>Wasser-Drache</td><td>壬辰 (임진)</td><td>Schwarzer Drache</td></tr>
<tr><td>1964</td><td>Holz-Drache</td><td>甲辰 (갑진)</td><td>Blauer Drache</td></tr>
<tr><td>1976</td><td>Feuer-Drache</td><td>丙辰 (병진)</td><td>Roter Drache</td></tr>
<tr><td>1988</td><td>Erde-Drache</td><td>戊辰 (무진)</td><td>Gelber Drache</td></tr>
<tr><td>2000</td><td>Metall-Drache</td><td>庚辰 (경진)</td><td>Weißer Drache</td></tr>
<tr><td>2012</td><td>Wasser-Drache</td><td>壬辰 (임진)</td><td>Schwarzer Drache</td></tr>
<tr><td>2024</td><td>Holz-Drache</td><td>甲辰 (갑진)</td><td>Blauer Drache</td></tr>
</table>
<p>In Korea bekommt jedes Jahr zusätzlich ein Farbbild, das zum Element des Himmelsstamms passt: Holz blau-grün, Feuer rot, Erde gelb, Metall weiß, Wasser schwarz. So spricht man etwa vom „Jahr des Blauen Drachen“ (청룡) 2024 oder vom „Schwarzen Drachen“ (흑룡) 2012. Für 2027 passt entsprechend das Bild eines „Roten Schafs“, also das Feuer-Schaf.</p>"""

DR_BODY = """<h2>Wer ist wirklich Drache? Geburten im Januar und Februar</h2>
<p>Weil das Saju-Jahr erst um den 4. Februar beginnt, liegen viele Januar-Geburtstage noch im Vorjahr. Die Beispiele zeigen, wer in einem Drachenjahr im Saju noch nicht Drache ist.</p>
<table class="t">
<tr><th>Drachenjahr</th><th>Geboren von 1. Januar bis 3. Februar</th><th>Ab 4. Februar</th></tr>
<tr><td>1988</td><td>Feuer-Hase (1987)</td><td>Erde-Drache</td></tr>
<tr><td>2000</td><td>Erde-Hase (1999)</td><td>Metall-Drache</td></tr>
<tr><td>2012</td><td>Metall-Hase (2011)</td><td>Wasser-Drache</td></tr>
<tr><td>2024</td><td>Wasser-Hase (2023)</td><td>Holz-Drache</td></tr>
</table>
<p>In früheren Jahren fiel Ipchun teils auf den 5. Februar. Rund um diese Tage entscheidet die Uhrzeit, deshalb gilt die Tabelle nur als Orientierung.</p>"""


def main():
    apply("seollal-koreanisches-neujahr.html", "core-enrich-2027-01-02", SEO_BODY, SEO_FAQ)
    apply("sternzeichen-vs-saju.html", "core-enrich-2027-01-02", SV_BODY, SV_FAQ)
    apply("drache-2027-koreanisches-horoskop.html", "core-enrich-2027-01-02", DR_BODY, DR_FAQ,
          replace=(DR_TABLE_OLD, DR_TABLE_NEW))


if __name__ == "__main__":
    main()
