#!/usr/bin/env python3
# NOTE: post-processing step. build_guides.py / build_zodiac_pages*.py regenerate pages WITHOUT this content; re-run this afterwards (idempotent).
"""Adds unique German content to thin DE wissen pages (idempotent via marker)."""
import re, pathlib
W = pathlib.Path("/home/claude/saju-api/static_site/wissen")
MARK = "<!--enrich-2026-12-28-->"
CTA = '  <div class="cta">'


def insert(fn, html, extra_css=""):
    p = W / fn
    t = p.read_text(encoding="utf-8")
    if MARK in t:
        print("skip", fn)
        return
    assert t.count(CTA) == 1, fn
    t = t.replace(CTA, MARK + "\n" + html + "\n" + CTA)
    p.write_text(t, encoding="utf-8")
    print("ok", fn)


# ---------------------------------------------------------------- Neujahr
insert("chinesisches-neujahr-2027.html", """
<h2>Neujahrsdaten im Vergleich: 2025 bis 2028</h2>
<p>Das Mondneujahr springt, weil der Mondkalender nicht exakt zum Sonnenjahr passt. Zwischen dem 21. Januar und dem 20. Februar kann es liegen. Die nächsten Jahre im Überblick:</p>
<table class="t">
<tr><th>Jahr</th><th>Mondneujahr</th><th>Tier und Element</th></tr>
<tr><td>2025</td><td>29. Januar</td><td>Schlange (Holz)</td></tr>
<tr><td>2026</td><td>17. Februar</td><td>Pferd (Feuer)</td></tr>
<tr><td>2027</td><td><strong>6. Februar</strong></td><td><strong>Schaf (Feuer)</strong></td></tr>
<tr><td>2028</td><td>26. Januar</td><td>Affe (Erde)</td></tr>
</table>
<p>2026 beginnt das Jahr also relativ spät, 2027 gut elf Tage früher. Wer sich 2027 für die Feiertage verabreden will, sollte deshalb nicht vom Vorjahr ausgehen.</p>

<h2>Der Ablauf der Festtage</h2>
<p>Das Neujahrsfest dauert traditionell 15 Tage und endet mit dem Laternenfest am 15. Tag des ersten Mondmonats. 2027 fällt es auf den <strong>20. Februar</strong>. Typische Stationen:</p>
<ul>
<li><strong>Vorabend:</strong> Familienessen, oft mit Gerichten, die Glück symbolisieren, etwa Fisch oder Dumplings. In China wie in Korea ist der Vorabend der Tag der Heimreise.</li>
<li><strong>Neujahrstag:</strong> Besuche bei den älteren Verwandten, Neujahrsgrüße und kleine Geschenke in roten Umschlägen.</li>
<li><strong>Folgetage:</strong> Besuche bei Freunden und Bekannten, Tempelgänge, Straßenfeste.</li>
<li><strong>Laternenfest:</strong> Laternen, Klebereisklöße (Tangyuan) und der Abschluss der Festzeit.</li>
</ul>
<p>Das große Hausputzen findet traditionell <em>vor</em> dem Fest statt. Danach soll man nicht zu viel fegen, heißt es, damit das Glück nicht hinausgekehrt wird. Das sind Bräuche und keine Regeln.</p>

<h2>Seollal in Korea: gleiches Datum, eigene Bräuche</h2>
<p>Das koreanische Seollal fällt 2027 ebenfalls auf den 6. Februar. Meist feiert man drei Tage rund um den Neujahrstag. Statt roter Umschläge gibt es in Korea das <em>Sebaetdon</em> (세뱃돈), Taschengeld für Kinder nach dem Neujahrsgruß <em>Sebae</em>. Dazu tragen viele den traditionellen <em>Hanbok</em> und spielen Brettspiele wie <em>Yut</em> (윷놀이).</p>
<p>Früher wurde man an Seollal ein Jahr älter, weil in Korea alle am Neujahrstag zusammen älter wurden. Seit Juni 2023 gilt amtlich das internationale Alter, im Alltag hört man das alte System aber noch.</p>

<h2>Häufige Fragen</h2>
<h3>Welches Tier hat 2027?</h3>
<p>Das Schaf, genauer das Feuer-Schaf (丁未). Im Deutschen liest man auch Ziege oder Widder, gemeint ist dasselbe Zeichen (羊).</p>
<h3>Wann endet das Jahr der Schlange und das des Pferdes?</h3>
<p>Das Pferd-Jahr 2026 endet mit dem Mondneujahr am 6. Februar 2027. Im Saju endet es schon mit Lichun, rund zwei Tage früher.</p>
<h3>Zählt für mein Tierzeichen das Mondneujahr oder Lichun?</h3>
<p>Im Alltagshoroskop meist das Mondneujahr, im Saju Lichun. Nur wer zwischen den beiden Tagen geboren wurde, hat zwei verschiedene Antworten. Die Rechnung dafür steht im Beitrag <a href="/wissen/chinesisches-tierkreiszeichen-berechnen">Chinesisches Tierkreiszeichen berechnen</a>.</p>
<h3>Ist das Neujahr in Deutschland ein Feiertag?</h3>
<p>Nein. Es gibt keinen gesetzlichen Feiertag, viele chinesische und koreanische Gemeinden feiern aber öffentlich, zum Beispiel mit Umzügen oder Festen in Großstädten.</p>
""")

# ---------------------------------------------------------------- Feuer-Schaf
insert("jahr-des-feuer-schafs-2027.html", """
<h2>Die Zeichen 丁 und 未 im Einzelnen</h2>
<table class="t">
<tr><th></th><th>丁 (Ding), Himmelsstamm</th><th>未 (Wei), Erdzweig</th></tr>
<tr><td>Rolle</td><td>Oberes Zeichen, steht für die „Kraft“ des Jahres</td><td>Unteres Zeichen, steht für das Tier und die Jahreszeit</td></tr>
<tr><td>Element</td><td>Feuer</td><td>Erde</td></tr>
<tr><td>Polarität</td><td>Yin</td><td>Yin</td></tr>
<tr><td>Bild</td><td>Kerze, Glut, Lampe</td><td>Trockene Erde im Spätsommer</td></tr>
<tr><td>Koreanisch</td><td>Jeong (정)</td><td>Mi (미), zusammen <em>Jeongmi-nyeon</em> (정미년)</td></tr>
</table>
<p>Beide Zeichen sind Yin. Das Jahr gilt deshalb in der Symbolsprache als eher leise und nach innen gewandt. Das Element Feuer wird im Saju vom Holz genährt und nährt selbst die Erde. Feuer und Erde stehen also in einer „Erzeugungsbeziehung“, einer der freundlicheren Kombinationen.</p>

<h2>Das Schaf im Zyklus der 60 Jahre</h2>
<p>Zwölf Tiere und zehn Himmelsstämme ergeben einen Zyklus von 60 Jahren, den Gapja-Zyklus. Ein Feuer-Schaf wiederholt sich daher nur alle 60 Jahre. Das letzte war 1967, das nächste folgt 2087. Die anderen Schaf-Jahre in dieser Reihe sind Holz-Schaf (2015), Wasser-Schaf (2003), Metall-Schaf (1991) und Erd-Schaf (1979). Wer 1967 geboren wurde, feiert 2027 deshalb den 60. Geburtstag im selben Zeichen, in Korea als <em>Hwangap</em> (환갑) ein besonderer Anlass. Mehr dazu im Beitrag <a href="/wissen/gapja-60er-zyklus-hwangap">Gapja und Hwangap</a>.</p>

<h2>Das Schaf im Jahreslauf</h2>
<p>Das Zeichen 未 gehört zum sechsten Mondmonat, also in den heißen Hochsommer, und es markiert in der Lehre den Übergang zum Herbst. Die Doppelstunde des Schafs liegt zwischen 13 und 15 Uhr. Diese Zuordnungen (Jahreszeit, Tageszeit, Himmelsrichtung Süd-Südwest) werden im Saju gern als Gedächtnisstütze für das Bild des Zeichens benutzt: Wärme auf dem Höhepunkt, kurz bevor sie nachlässt.</p>

<h2>Wie liest man ein Tier-Jahr im Saju überhaupt?</h2>
<p>Ein Jahr trägt nie allein ein Tier. Entscheidend ist im Saju immer die Frage, wie das Jahreszeichen zu den Zeichen im persönlichen Geburtsdatum steht. Zwei Menschen mit dem gleichen Tier können also ein ganz anderes Jahr „lesen“, wenn ihre Elemente verschieden sind. Das Jahresbild oben ist deshalb nur der Rahmen. Der persönliche Teil kommt aus deinem eigenen Profil, das du dir kostenlos berechnen lassen kannst.</p>
""")

# ---------------------------------------------------------------- Tierkreiszeichen berechnen
insert("chinesisches-tierkreiszeichen-berechnen.html", """
<h2>Die Rechnung Schritt für Schritt</h2>
<ol>
<li>Prüfe, ob du <em>vor</em> dem Neujahrstermin deines Geburtsjahres geboren bist. Wenn ja, nimm das Vorjahr.</li>
<li>Ziehe vom Jahr die Zahl <strong>4</strong> ab.</li>
<li>Teile das Ergebnis durch 12. Der <strong>Rest</strong> sagt dir das Tier.</li>
</ol>
<table class="t">
<tr><th>Rest</th><th>0</th><th>1</th><th>2</th><th>3</th><th>4</th><th>5</th></tr>
<tr><td>Tier</td><td>Ratte</td><td>Ochse</td><td>Tiger</td><td>Hase</td><td>Drache</td><td>Schlange</td></tr>
<tr><th>Rest</th><th>6</th><th>7</th><th>8</th><th>9</th><th>10</th><th>11</th></tr>
<tr><td>Tier</td><td>Pferd</td><td>Schaf</td><td>Affe</td><td>Hahn</td><td>Hund</td><td>Schwein</td></tr>
</table>

<h2>Drei Rechenbeispiele</h2>
<h3>Geboren am 15. März 1990</h3>
<p>1990 − 4 = 1986. 1986 geteilt durch 12 ergibt 165 Rest 6. Rest 6 ist das <strong>Pferd</strong>. Der 15. März liegt nach dem Neujahrstermin 1990 (27. Januar), die Rechnung gilt also für 1990.</p>
<h3>Geboren am 20. Januar 1990</h3>
<p>Der 20. Januar liegt <em>vor</em> dem 27. Januar 1990. Es zählt also 1989: 1989 − 4 = 1985, 1985 geteilt durch 12 ergibt 165 Rest 5. Rest 5 ist die <strong>Schlange</strong>.</p>
<h3>Geboren am 5. Februar 2027</h3>
<p>Das Mondneujahr 2027 ist am 6. Februar, Lichun am 4. Februar. Im Alltagshoroskop gilt der 5. Februar noch zum Vorjahr, dem Pferd (2026 − 4 = 2022, Rest 6). Im Saju beginnt das neue Jahr schon mit Lichun, es zählt also das Schaf (2027 − 4 = 2023, Rest 7). Dieser Fall ist die klassische Grauzone zwischen beiden Systemen.</p>

<h2>Das Element des Jahres: die letzte Ziffer</h2>
<p>Das Element eines Jahres bestimmst du an der letzten Ziffer des (Saju-)Jahres. Gerade Ziffern sind Yang, ungerade Yin.</p>
<table class="t">
<tr><th>Letzte Ziffer</th><th>Element</th><th>Beispiele</th></tr>
<tr><td>0 oder 1</td><td>Metall</td><td>1990 (Yang), 1991 (Yin)</td></tr>
<tr><td>2 oder 3</td><td>Wasser</td><td>2002, 2003</td></tr>
<tr><td>4 oder 5</td><td>Holz</td><td>1994, 1995</td></tr>
<tr><td>6 oder 7</td><td>Feuer</td><td>2026, 2027</td></tr>
<tr><td>8 oder 9</td><td>Erde</td><td>1988, 1989</td></tr>
</table>
<p>Aus Tier und Element entsteht der Jahrgang, zum Beispiel 1990 Metall-Pferd oder 2027 Feuer-Schaf. Nach 60 Jahren wiederholt sich die Kombination, wie im Beitrag <a href="/wissen/gapja-60er-zyklus-hwangap">Gapja und Hwangap</a> erklärt.</p>

<h2>Warum nicht einfach das Jahr nehmen?</h2>
<p>Weil Jahresanfang nicht gleich Jahresanfang ist. Der gregorianische Kalender beginnt am 1. Januar, der Mondkalender am Neujahrstag und der Saju an Lichun. Für Menschen, die zwischen Anfang Januar und Mitte Februar geboren sind, lohnt sich deshalb ein zweiter Blick. Wer dagegen im Sommer oder Herbst geboren ist, hat in allen drei Systemen dasselbe Tier.</p>
""")

# ---------------------------------------------------------------- ddi
insert("koreanisches-tierkreiszeichen-ddi.html", """
<h2>Die zwölf Tiere auf Koreanisch</h2>
<table class="t">
<tr><th>Tier</th><th>Koreanisch</th><th>Aussprache</th><th>Zeichen</th></tr>
<tr><td>Ratte</td><td>쥐</td><td>jwi</td><td>子</td></tr>
<tr><td>Ochse</td><td>소</td><td>so</td><td>丑</td></tr>
<tr><td>Tiger</td><td>호랑이</td><td>horangi</td><td>寅</td></tr>
<tr><td>Hase</td><td>토끼</td><td>tokki</td><td>卯</td></tr>
<tr><td>Drache</td><td>용</td><td>yong</td><td>辰</td></tr>
<tr><td>Schlange</td><td>뱀</td><td>baem</td><td>巳</td></tr>
<tr><td>Pferd</td><td>말</td><td>mal</td><td>午</td></tr>
<tr><td>Schaf</td><td>양</td><td>yang</td><td>未</td></tr>
<tr><td>Affe</td><td>원숭이</td><td>wonsungi</td><td>申</td></tr>
<tr><td>Hahn</td><td>닭</td><td>dak</td><td>酉</td></tr>
<tr><td>Hund</td><td>개</td><td>gae</td><td>戌</td></tr>
<tr><td>Schwein</td><td>돼지</td><td>dwaeji</td><td>亥</td></tr>
</table>

<h2>„Mu-seun ddi-ye-yo?“ Ddi im Alltag</h2>
<p>Die Frage <em>무슨 띠예요?</em> („Welches Tier bist du?“) hört man in Korea oft schon beim Kennenlernen. Da zwischen zwei Menschen mit demselben Tier genau zwölf Jahre (oder ein Vielfaches) liegen, ist die Frage auch eine geschickte Art, nach dem Alter zu fragen, ohne es direkt zu tun. Wer dasselbe Tier hat, ist entweder gleich alt (<em>donggap</em>, 동갑) oder ein Vielfaches von zwölf Jahren älter oder jünger.</p>

<h2>Farben statt Elemente</h2>
<p>Koreanische Jahresnamen nutzen oft Farben für die Elemente: blau/grün für Holz, rot für Feuer, gelb für Erde, weiß für Metall und schwarz für Wasser. 2027 heißt deshalb im Volksmund „Jahr des roten Schafs“ (붉은 양의 해), offiziell <em>Jeongmi-nyeon</em> (정미년). Das Vorjahr 2026 war das „rote Pferd“.</p>

<h2>Ddi und Saju: wo der Unterschied liegt</h2>
<p>Das <em>Ddi</em> ist nur das Tier des Geburtsjahres, also eines von acht Zeichen im Saju. Die ganze Geburtsanalyse besteht aus vier Säulen mit je einem Stamm und einem Zweig. Das Tier des Jahres steht in der Jahressäule. Dazu kommen Monats-, Tages- und Stundentier. Mehr dazu in <a href="/wissen/vier-saeulen-saju">Die vier Säulen im Saju</a>.</p>
""")

# ---------------------------------------------------------------- Saju vs Bazi
insert("saju-und-bazi-unterschied.html", """
<h2>Gemeinsame Wurzel, andere Aussprache</h2>
<p>Saju (사주, „vier Säulen“) und Bazi (八字, „acht Zeichen“) beschreiben dasselbe Grundsystem: Aus Jahr, Monat, Tag und Stunde der Geburt entstehen vier Säulen mit je zwei Schriftzeichen, zusammen acht. Beide Traditionen gehen auf die chinesische Ziping-Schule zurück. Korea hat das System über Jahrhunderte übernommen und mit eigener Aussprache, eigenen Fachwörtern und eigener Alltagskultur weitergeführt.</p>

<h2>Begriffe im Vergleich</h2>
<table class="t">
<tr><th>Begriff</th><th>Koreanisch (Saju)</th><th>Chinesisch (Bazi)</th></tr>
<tr><td>Vier Säulen</td><td>Sa-ju (사주)</td><td>Si Zhu (四柱) / Ba Zi (八字)</td></tr>
<tr><td>Tagesmeister</td><td>Ilgan (일간)</td><td>Rizhu (日主) / Day Master</td></tr>
<tr><td>Zehnjahres-Zyklus</td><td>Daeun (대운)</td><td>Dayun (大運)</td></tr>
<tr><td>Zehn Götter (Beziehungen)</td><td>Sipseong (십성)</td><td>Shishen (十神)</td></tr>
<tr><td>Frühlingsbeginn</td><td>Ipchun (입춘)</td><td>Lichun (立春)</td></tr>
<tr><td>60er-Zyklus</td><td>Gapja (갑자)</td><td>Jiazi (甲子)</td></tr>
</table>
<p>Die Schriftzeichen sind in beiden Fällen identisch. Nur die Aussprache und die Umschrift unterscheiden sich. Wer eine Bazi-Quelle liest, findet also dieselben Zeichen wie in einer Saju-Quelle.</p>

<h2>Wo es im Alltag Unterschiede gibt</h2>
<ul>
<li><strong>Kultur:</strong> In Korea ist Saju fester Teil des Alltags: Man fragt nach dem Tier, lässt vor einer Hochzeit das Paar-Saju („Gunghap“) lesen oder sucht zum Neujahr eine Deutung.</li>
<li><strong>Begriffe:</strong> Im deutschsprachigen Raum begegnet man häufiger dem Wort „Bazi“, oft mit englischer Fachsprache. Saju-Quellen benutzen die koreanischen Namen.</li>
<li><strong>Methode:</strong> Je nach Schule und Lehrer unterscheiden sich Detailregeln, etwa bei der Gewichtung einzelner Konstellationen. Die Grundrechnung ist dieselbe.</li>
</ul>

<h2>Was heißt das für dich?</h2>
<p>Wenn du Bazi-Bücher liest, kannst du dein Wissen für Saju weiterverwenden und umgekehrt. Bei den Zeitgrenzen (Lichun, Monatsgrenzen) gilt in beiden Systemen der Sonnenkalender, nicht das Mondneujahr. Welche Variante du bevorzugst, ist Geschmackssache. Wichtig ist nur, dass du für dein Geburtsdatum jeweils dieselbe Rechenregel benutzt.</p>
""")

# ---------------------------------------------------------------- 4 Saeulen
insert("vier-saeulen-saju.html", """
<h2>Aufbau der Säulen im Überblick</h2>
<table class="t">
<tr><th>Säule</th><th>Wonach sie berechnet wird</th><th>Traditionelles Stichwort</th></tr>
<tr><td>Jahressäule</td><td>Jahr, Wechsel an Lichun</td><td>Herkunft, soziales Umfeld, frühe Jahre</td></tr>
<tr><td>Monatssäule</td><td>Sonnenmonat, bestimmt durch die zwölf Jahrespunkte (Jeolgi)</td><td>Familie, Lebensmitte, Beruf</td></tr>
<tr><td>Tagessäule</td><td>Der Tag, Zählung im 60er-Zyklus</td><td>Das Selbst und die engste Beziehung</td></tr>
<tr><td>Stundensäule</td><td>Doppelstunde der Geburt</td><td>Spätere Jahre, Ausdruck, Kinder</td></tr>
</table>
<p>Die Stichworte sind Überlieferung. Sie dienen der Orientierung beim Lesen und sind keine feste Aussage über ein Leben.</p>

<h2>Die Doppelstunden der Stundensäule</h2>
<p>Die Stunde der Geburt wird in zwölf Doppelstunden eingeteilt, jede mit einem Tier. Die Ratte beginnt um 23 Uhr und reicht bis 1 Uhr, danach folgt der Ochse (1 bis 3 Uhr) und so fort, bis das Schwein den Tag mit 21 bis 23 Uhr abschließt. Wer die genaue Geburtszeit nicht kennt, kann trotzdem drei Säulen berechnen lassen, es fehlt dann nur die Stundensäule.</p>

<h2>Warum der Monat nicht der Kalendermonat ist</h2>
<p>Die Monatsgrenzen folgen dem Sonnenstand, nicht dem Datum auf dem Kalender. Ein „Saju-Monat“ beginnt jeweils mit einem von zwölf Jahrespunkten, etwa mit Lichun (um den 4. Februar), dem Frühlingsbeginn. Wer um den Monatswechsel geboren ist, kann deshalb eine andere Monatssäule haben, als man von einem Kalendermonat erwartet. Deshalb braucht eine genaue Berechnung das Geburtsdatum, nicht nur den Monatsnamen.</p>

<h2>Acht Zeichen, fünf Elemente</h2>
<p>Jede Säule besteht aus einem Himmelsstamm (Element und Yin oder Yang) und einem Erdzweig (Tier und Element). Zählt man alle acht Zeichen, ergibt sich eine persönliche Mischung aus Holz, Feuer, Erde, Metall und Wasser. Manche Elemente kommen mehrfach vor, andere gar nicht. Genau dieses Verhältnis wird im Saju gedeutet. Eine Einführung findest du im Beitrag <a href="/wissen/fuenf-elemente-saju">Die fünf Elemente im Saju</a>.</p>
""")

# ---------------------------------------------------------------- Wissen-Index
p = W / "index.html"
t = p.read_text(encoding="utf-8")
if MARK not in t:
    m = re.search(r"(<h1>.*?</h1>\s*<p class=\"lead\">.*?</p>)", t, flags=re.S)
    if m:
        intro = (m.group(1) + MARK +
                 "\n<p>Die Ratgeber auf dieser Seite erklären die koreanische Saju-Lehre in verständlicher Sprache: "
                 "von den Grundlagen (vier Säulen, fünf Elemente, Yin und Yang) über die Berechnung des eigenen Tierzeichens "
                 "bis zu Beiträgen zum Jahr 2027, dem Jahr des Feuer-Schafs. Wer neu ist, beginnt am besten mit "
                 "<a href=\"/wissen/vier-saeulen-saju\">den vier Säulen</a> und "
                 "<a href=\"/wissen/chinesisches-tierkreiszeichen-berechnen\">der Berechnung des eigenen Tieres</a>. "
                 "Alle Texte sind als Orientierung und zur Unterhaltung gedacht und ersetzen keine professionelle Beratung.</p>")
        t = t.replace(m.group(1), intro, 1)
        p.write_text(t, encoding="utf-8")
        print("ok index")
    else:
        print("index pattern not found")
else:
    print("skip index")
