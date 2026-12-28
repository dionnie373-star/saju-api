#!/usr/bin/env python3
# NOTE: post-processing step. build_guides.py / build_zodiac_pages*.py regenerate pages WITHOUT this content; re-run this afterwards (idempotent).
"""Per-animal unique 'Steckbrief' + related-sign links for the 12 DE zodiac pages."""
import pathlib
W = pathlib.Path("/home/claude/saju-api/static_site/wissen")
MARK = "<!--steckbrief-2026-12-28-->"
CTA = '  <div class="cta">'

# key: (Name, Zeichen, Koreanisch, Element, Polaritaet, Jahreszeit, Doppelstunde, Dreierbund, Dreier-Element, Blurb)
A = [
 ("ratte", "Ratte", "子", "쥐 (jwi)", "Wasser", "Yang", "Mitte des Winters", "23 bis 1 Uhr",
  "Die Ratte steht in der Symbolik am Beginn des Zyklus. Ihre Doppelstunde ist die Mitternacht, in der ein Tag endet und der nächste anfängt. Deshalb verbindet man sie mit Anfang, Vorrat und Aufmerksamkeit."),
 ("ochse", "Ochse", "丑", "소 (so)", "Erde", "Yin", "Ende des Winters", "1 bis 3 Uhr",
  "Der Ochse gehört in die tiefe Nacht und ans Ende des Winters. Die Lehre verbindet ihn mit Geduld, Ausdauer und dem ruhigen Weiterarbeiten, wenn noch nichts zu sehen ist."),
 ("tiger", "Tiger", "寅", "호랑이 (horangi)", "Holz", "Yang", "Anfang des Frühlings", "3 bis 5 Uhr",
  "Mit dem Tiger beginnt im Saju der Frühling und damit der Jahreslauf. Lichun, der Jahresbeginn, liegt im Tiger-Monat. Er steht daher für Aufbruch und Mut zum ersten Schritt."),
 ("hase", "Hase", "卯", "토끼 (tokki)", "Holz", "Yin", "Mitte des Frühlings", "5 bis 7 Uhr",
  "Der Hase gehört in die Morgendämmerung und zu zartem, frischem Holz. Traditionell stehen Feingefühl, Vorsicht und ein Gespür für Stimmungen im Vordergrund."),
 ("drache", "Drache", "辰", "용 (yong)", "Erde", "Yang", "Ende des Frühlings", "7 bis 9 Uhr",
  "Der Drache trägt Erde, die noch Feuchtigkeit des Frühlings in sich hat. Er steht an einem Übergang zum Sommer und gilt in der Symbolsprache als Zeichen der Wandlung."),
 ("schlange", "Schlange", "巳", "뱀 (baem)", "Feuer", "Yin", "Anfang des Sommers", "9 bis 11 Uhr",
  "Die Schlange ist Yin-Feuer: konzentriert, leise, nach innen gerichtet. Man verbindet sie mit Beobachtung, Tiefe und dem bewussten Einteilen von Kraft."),
 ("pferd", "Pferd", "午", "말 (mal)", "Feuer", "Yang", "Höhepunkt des Sommers", "11 bis 13 Uhr",
  "Das Pferd steht für den Mittag und die höchste Sonne. In der Symbolsprache sind es Bewegung, Begeisterung und Offenheit, weil das Feuer hier am stärksten ist."),
 ("schaf", "Schaf", "未", "양 (yang)", "Erde", "Yin", "Ende des Sommers", "13 bis 15 Uhr",
  "Das Schaf ist das Zeichen des Jahres 2027. Es steht für warme, trockene Erde am Ende des Sommers: Fürsorge, Zugehörigkeit und ein Hang zu ruhigeren Gesten."),
 ("affe", "Affe", "申", "원숭이 (wonsungi)", "Metall", "Yang", "Anfang des Herbstes", "15 bis 17 Uhr",
  "Der Affe gehört an den Beginn des Herbstes und ist Yang-Metall. Die Lehre verbindet ihn mit Beweglichkeit, Einfallsreichtum und dem Wunsch, Dinge praktisch zu lösen."),
 ("hahn", "Hahn", "酉", "닭 (dak)", "Metall", "Yin", "Mitte des Herbstes", "17 bis 19 Uhr",
  "Der Hahn ist Yin-Metall, fein und geschliffen. Zum Abend gehören Ordnung, Klarheit und Genauigkeit, daher werden ihm solche Stichworte zugeordnet."),
 ("hund", "Hund", "戌", "개 (gae)", "Erde", "Yang", "Ende des Herbstes", "19 bis 21 Uhr",
  "Der Hund trägt trockene Erde des späten Herbstes. In der Symbolsprache stehen Treue, Wachsamkeit und Verlässlichkeit im Mittelpunkt."),
 ("schwein", "Schwein", "亥", "돼지 (dwaeji)", "Wasser", "Yin", "Anfang des Winters", "21 bis 23 Uhr",
  "Das Schwein schließt den Kreis der zwölf Tiere ab und steht für den Abend, an dem man zur Ruhe kommt. Es wird mit Genuss, Großzügigkeit und Sammlung verbunden."),
]
ORDER = [a[0] for a in A]
NAME = {a[0]: a[1] for a in A}
# Beziehungen (Index = Position in ORDER)
SIX = {"ratte": "ochse", "ochse": "ratte", "tiger": "schwein", "schwein": "tiger", "hase": "hund", "hund": "hase",
       "drache": "hahn", "hahn": "drache", "schlange": "affe", "affe": "schlange", "pferd": "schaf", "schaf": "pferd"}
CHONG = {k: ORDER[(i + 6) % 12] for i, k in enumerate(ORDER)}
HAI = {"ratte": "schaf", "schaf": "ratte", "ochse": "pferd", "pferd": "ochse", "tiger": "schlange", "schlange": "tiger",
       "hase": "drache", "drache": "hase", "affe": "schwein", "schwein": "affe", "hahn": "hund", "hund": "hahn"}
TRI = [("ratte", "drache", "affe", "Wasser"), ("ochse", "schlange", "hahn", "Metall"),
       ("tiger", "pferd", "hund", "Feuer"), ("hase", "schaf", "schwein", "Holz")]


def tri_of(k):
    for g in TRI:
        if k in g[:3]:
            return g
    raise KeyError(k)


def link(k):
    return f'<a href="/wissen/{k}-2027-koreanisches-horoskop">{NAME[k]} 2027</a>'


for key, name, hanja, kor, elem, yy, season, hour, blurb in A:
    p = W / f"{key}-2027-koreanisches-horoskop.html"
    t = p.read_text(encoding="utf-8")
    if MARK in t:
        print("skip", key)
        continue
    assert t.count(CTA) == 1, key
    g = tri_of(key)
    others = [x for x in g[:3] if x != key]
    html = f"""{MARK}
<h2>Steckbrief: {name} ({hanja}) im Saju</h2>
<table class="t">
<tr><th>Merkmal</th><th>{name}</th></tr>
<tr><td>Koreanischer Name</td><td>{kor}</td></tr>
<tr><td>Element und Polarität</td><td>{elem}, {yy}</td></tr>
<tr><td>Jahreszeit</td><td>{season}</td></tr>
<tr><td>Doppelstunde</td><td>{hour}</td></tr>
<tr><td>Dreierbund (Samhap)</td><td>{NAME[g[0]]}, {NAME[g[1]]}, {NAME[g[2]]} (Element {g[3]})</td></tr>
<tr><td>Sechs Harmonien (Yukhap)</td><td>{NAME[SIX[key]]}</td></tr>
<tr><td>Gegenüber (Chung)</td><td>{NAME[CHONG[key]]}</td></tr>
<tr><td>Schadenspaar (Hai)</td><td>{NAME[HAI[key]]}</td></tr>
</table>
<p>{blurb} Auch das ist Symbolsprache: Sie beschreibt ein Bild des Zeichens, keine Eigenschaft eines bestimmten Menschen.</p>

<h2>Verwandte Zeichen im Jahr 2027</h2>
<ul>
<li><strong>Harmoniepartner:</strong> {link(SIX[key])}</li>
<li><strong>Dreierbund:</strong> {link(others[0])} und {link(others[1])}</li>
<li><strong>Gegenüber:</strong> {link(CHONG[key])}</li>
<li><strong>Das Jahrestier:</strong> <a href="/wissen/jahr-des-feuer-schafs-2027">Feuer-Schaf 2027</a>, dazu die Übersicht im <a href="/wissen/chinesisches-horoskop-2027">chinesischen Horoskop 2027</a></li>
</ul>
<p>Wie du dein eigenes Tier genau bestimmst, auch wenn du im Januar oder Februar geboren bist, steht im Beitrag <a href="/wissen/chinesisches-tierkreiszeichen-berechnen">Chinesisches Tierkreiszeichen berechnen</a>.</p>
"""
    t = t.replace(CTA, html + "\n" + CTA)
    p.write_text(t, encoding="utf-8")
    print("ok", key)
