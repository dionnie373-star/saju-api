#!/usr/bin/env python3
"""FR/EN versions of the Seollal guide and the Sign-vs-Saju tool page, then sets 4-language hreflang on all 8 pages.
Run after add_seollal_posts.py and add_sign_vs_saju.py (it copies the tool JS/CSS from the DE page), before add_top_cta.py."""
import pathlib, re, json, html
ROOT = pathlib.Path(__file__).resolve().parent.parent / "static_site"
URL = {  # slug per language and page
 "seollal": {"de": "https://palja.de/wissen/seollal-koreanisches-neujahr", "es": "https://palja.es/guias/seollal-ano-nuevo-coreano",
             "fr": "https://palja.fr/guides/seollal-nouvel-an-coreen", "en": "https://palja.one/en/guides/seollal-korean-new-year"},
 "sign": {"de": "https://palja.de/wissen/sternzeichen-vs-saju", "es": "https://palja.es/guias/signo-zodiacal-vs-saju",
          "fr": "https://palja.fr/guides/signe-astrologique-vs-saju", "en": "https://palja.one/en/guides/zodiac-sign-vs-saju"}}
FILE = {"seollal": {"de": "wissen/seollal-koreanisches-neujahr", "es": "es/guias/seollal-ano-nuevo-coreano", "fr": "fr/guides/seollal-nouvel-an-coreen", "en": "en/guides/seollal-korean-new-year"},
        "sign": {"de": "wissen/sternzeichen-vs-saju", "es": "es/guias/signo-zodiacal-vs-saju", "fr": "fr/guides/signe-astrologique-vs-saju", "en": "en/guides/zodiac-sign-vs-saju"}}
PREFIX = {"fr": "/fr/guides/", "en": "/en/guides/"}
TPL = {"fr": "fr/guides/nouvel-an-chinois-2027.html", "en": "en/guides/chinese-new-year-2027.html"}
HOME = {"fr": "/fr/", "en": "/en/"}
CTA = {"fr": ("Votre profil des cinq éléments, gratuit", "À partir de votre date de naissance (et de l'heure, si vous la connaissez), nous créons votre profil personnel selon le Saju coréen.", "Créer mon profil gratuit", "/fr/guides/", "Tous les guides",
              "Le Saju et l'astrologie sont des traditions d'interprétation, proposées ici pour le divertissement et l'orientation personnelle. Ce ne sont pas des prédictions certaines ni un substitut à un conseil professionnel."),
       "en": ("Your five-element profile, free", "From your birth date (and the time, if you know it) we create your personal profile based on Korean Saju.", "Create my free profile", "/en/guides/", "All guides",
              "Saju and astrology are traditional interpretive systems, offered here for entertainment and personal orientation. They are not certain predictions and no substitute for professional advice.")}

SEO = {
 "fr": dict(
  title="Seollal : le Nouvel An coréen expliqué | Palja", short="Seollal : le Nouvel An coréen expliqué", idxd="Coutumes, plats et vœux de Seollal, et pourquoi le Saju compte à partir de Ipchun.",
  desc="Seollal est le Nouvel An coréen. En 2027 il tombe le 6 février. Coutumes, plats, vœux et lien avec l'année du Saju.",
  body="""<h1>Qu'est-ce que Seollal ? Le Nouvel An coréen expliqué</h1>
  <p class="lead">Seollal (설날) est le Nouvel An coréen et, avec Chuseok, la fête familiale la plus importante du pays. En 2027, il tombe un samedi, le 6 février.</p>
  
<h2>Quand a lieu Seollal ?</h2>
<p>Seollal est le premier jour du premier mois lunaire. Comme le calendrier lunaire ne coïncide pas avec l'année solaire, la date change chaque année, en général entre fin janvier et mi-février. En 2027, c'est le <strong>6 février</strong>, et l'année de la Chèvre de Feu (丁未) commence. En Corée du Sud, c'est un jour férié sur trois jours : la veille, le jour même et le lendemain.</p>

<h2>Comment le fête-t-on ?</h2>
<p>La famille est au centre de la fête. Beaucoup de gens voyagent la veille chez leurs parents ou grands-parents, ce qui rend routes et gares très chargées autour de Seollal. Le matin, on célèbre en général un rite en mémoire des ancêtres, puis on partage un repas et on salue les aînés. Les jeux comme le yutnori et les visites aux proches sont aussi courants.</p>
<table class="t">
<tr><th>Terme</th><th>Coréen</th><th>Signification</th></tr>
<tr><td>Charye</td><td>차례</td><td>rite du matin en mémoire des ancêtres</td></tr>
<tr><td>Sebae</td><td>세배</td><td>profonde révérence devant les aînés pour le Nouvel An</td></tr>
<tr><td>Deokdam</td><td>덕담</td><td>vœux de bonheur par lesquels répondent les aînés</td></tr>
<tr><td>Sebaetdon</td><td>세뱃돈</td><td>petit cadeau d'argent, surtout pour les enfants</td></tr>
<tr><td>Tteokguk</td><td>떡국</td><td>soupe aux galettes de riz blanches en rondelles</td></tr>
<tr><td>Hanbok</td><td>한복</td><td>tenue traditionnelle de fête, aujourd'hui souvent réservée aux photos ou aux cérémonies</td></tr>
<tr><td>Yutnori</td><td>윷놀이</td><td>jeu traditionnel avec quatre bâtonnets</td></tr>
</table>

<h2>La soupe du Nouvel An et l'âge</h2>
<p>Le tteokguk est incontournable à Seollal. Les galettes de riz blanches évoquent un nouveau départ propre, et l'on dit qu'avec un bol de tteokguk on prend un an de plus. Cela vient de l'ancienne façon coréenne de compter l'âge, où tout le monde gagnait un an au Nouvel An. Depuis juin 2023, la Corée utilise officiellement l'âge international pour les lois et les démarches, mais le dicton se raconte toujours.</p>

<h2>Ce que l'on dit à Seollal</h2>
<p>Le vœu classique est <em>Saehae bok mani badeuseyo</em> (새해 복 많이 받으세요), qui signifie à peu près : « puissiez-vous recevoir beaucoup de bonheur cette année ». Il convient à la famille, aux amis et aux collègues.</p>

<h2>Seollal et Saju : deux débuts différents</h2>
<p>La fête suit le calendrier lunaire. L'année du Saju, elle, commence avec Ipchun (입춘), le début du printemps, vers le 4 février. En 2027, Ipchun tombe environ deux jours avant Seollal. Une personne née dans cet intervalle peut avoir un animal dans l'horoscope courant et un autre dans le Saju. Le calcul est expliqué dans <a href="/fr/guides/calculer-signe-chinois">Calculer son signe chinois</a>.</p>

<h2>Pour aller plus loin</h2>
<p>La comparaison avec le Nouvel An chinois se trouve dans <a href="/fr/guides/nouvel-an-chinois-2027">Nouvel An chinois 2027</a>, et le symbolisme de l'année dans <a href="/fr/guides/annee-de-la-chevre-de-feu-2027">L'année de la Chèvre de Feu 2027</a>.</p>
"""),
 "en": dict(
  title="Seollal: the Korean New Year explained | Palja", short="Seollal: the Korean New Year explained", idxd="Customs, food and greetings of Seollal, and why Saju counts from Ipchun.",
  desc="Seollal is the Korean New Year. In 2027 it falls on February 6. Customs, food, greetings and how it relates to the Saju year.",
  body="""<h1>What is Seollal? The Korean New Year explained</h1>
  <p class="lead">Seollal (설날) is the Korean New Year and, together with Chuseok, the most important family holiday in the country. In 2027 it falls on Saturday, February 6.</p>
  
<h2>When is Seollal?</h2>
<p>Seollal is the first day of the first lunar month. Because the lunar calendar does not line up with the solar year, the date moves every year, usually between late January and mid-February. In 2027 it is <strong>February 6</strong>, and the year of the Fire Sheep (丁未) begins. In South Korea it is a public holiday lasting three days: the day before, the day itself and the day after.</p>

<h2>How is it celebrated?</h2>
<p>Family is at the center. Many people travel home the day before to their parents or grandparents, which is why roads and stations are especially busy around Seollal. In the morning there is usually a rite in memory of the ancestors, followed by a shared meal and greetings to the elders. Games such as yutnori and visits to relatives are also common.</p>
<table class="t">
<tr><th>Term</th><th>Korean</th><th>Meaning</th></tr>
<tr><td>Charye</td><td>차례</td><td>morning rite in memory of the ancestors</td></tr>
<tr><td>Sebae</td><td>세배</td><td>deep bow to elders at New Year</td></tr>
<tr><td>Deokdam</td><td>덕담</td><td>good wishes with which elders reply</td></tr>
<tr><td>Sebaetdon</td><td>세뱃돈</td><td>small gift of money, mainly for children</td></tr>
<tr><td>Tteokguk</td><td>떡국</td><td>soup with sliced white rice cakes</td></tr>
<tr><td>Hanbok</td><td>한복</td><td>traditional festive dress, today often worn only for photos or ceremonies</td></tr>
<tr><td>Yutnori</td><td>윷놀이</td><td>traditional game played with four sticks</td></tr>
</table>

<h2>The New Year soup and age</h2>
<p>Tteokguk is a fixture of Seollal. The white rice cakes stand for a clean new start, and there is a saying that with a bowl of tteokguk you become a year older. It comes from the traditional Korean way of counting age, in which everyone gained a year at New Year. Since June 2023, Korea officially uses international age for laws and administration, but the saying is still told.</p>

<h2>What people say at Seollal</h2>
<p>The classic greeting is <em>Saehae bok mani badeuseyo</em> (새해 복 많이 받으세요), roughly "may you receive many blessings in the new year". It works for family, friends and colleagues.</p>

<h2>Seollal and Saju: two different starts</h2>
<p>The holiday follows the lunar calendar. The Saju year, by contrast, begins with Ipchun (입춘), the start of spring, around February 4. In 2027 Ipchun falls about two days before Seollal. Someone born in that window can have one animal in the everyday horoscope and another in Saju. The calculation is explained in <a href="/en/guides/calculate-chinese-zodiac">How to calculate your Chinese zodiac sign</a>.</p>

<h2>Keep reading</h2>
<p>The comparison with the Chinese New Year is in <a href="/en/guides/chinese-new-year-2027">Chinese New Year 2027</a>, and the symbolism of the year in <a href="/en/guides/year-of-the-fire-sheep-2027">The year of the Fire Sheep 2027</a>.</p>
""")}

SIGNS = {"fr": {"cap":"♑ Capricorne","aqu":"♒ Verseau","pis":"♓ Poissons","ari":"♈ Bélier","tau":"♉ Taureau","gem":"♊ Gémeaux","can":"♋ Cancer","leo":"♌ Lion","vir":"♍ Vierge","lib":"♎ Balance","sco":"♏ Scorpion","sag":"♐ Sagittaire"},
         "en": {"cap":"♑ Capricorn","aqu":"♒ Aquarius","pis":"♓ Pisces","ari":"♈ Aries","tau":"♉ Taurus","gem":"♊ Gemini","can":"♋ Cancer","leo":"♌ Leo","vir":"♍ Virgo","lib":"♎ Libra","sco":"♏ Scorpio","sag":"♐ Sagittarius"}}
ANIM = {"fr": ["Rat","Bœuf","Tigre","Lapin","Dragon","Serpent","Cheval","Chèvre","Singe","Coq","Chien","Cochon"],
        "en": ["Rat","Ox","Tiger","Rabbit","Dragon","Snake","Horse","Sheep","Monkey","Rooster","Dog","Pig"]}
ELEM = {"fr": ["Métal","Eau","Bois","Feu","Terre"], "en": ["Metal","Water","Wood","Fire","Earth"]}
POL = {"fr": ["Yang","Yin"], "en": ["Yang","Yin"]}
REL = {"fr": ["Le feu fait fondre le métal : dans le cycle des éléments, le feu est ici « au-dessus » du métal.",
              "L'eau éteint le feu : dans le cycle des éléments, l'eau est ici « au-dessus » du feu.",
              "Le bois nourrit le feu : dans le cycle des éléments, votre élément alimente l'année.",
              "Même élément que l'année : feu contre feu.",
              "Le feu nourrit la terre : dans le cycle des éléments, l'année alimente votre élément."],
       "en": ["Fire melts metal: in the cycle of elements, fire sits \"above\" metal here.",
              "Water puts out fire: in the cycle of elements, water sits \"above\" fire here.",
              "Wood feeds fire: in the cycle of elements, your element feeds the year.",
              "Same element as the year: fire meets fire.",
              "Fire nourishes earth: in the cycle of elements, the year feeds your element."]}
UI = {"fr": dict(fmt="{a} de {e}", west="Astrologie occidentale", saju="Saju coréen", west_l="Signe (selon la position du Soleil)", sajuyear="Année Saju",
         cusp_w="Cas limite : ce jour-là le signe change ; selon l'année et l'heure, c'est le précédent ou le suivant.",
         cusp_s="Cas limite : l'année du Saju commence avec Ipchun vers le 4 février, et l'instant exact change chaque année. Autour de ces jours, l'heure est nécessaire.",
         prev="Votre année de Saju est encore l'année précédente, car Ipchun arrive vers le 4 février.", y27="2027 est l'année 丁未, Chèvre de Feu (feu, yin).",
         relh="Votre élément dans le cycle avec le feu de 2027", relnote="Cela décrit seulement la structure du cycle des éléments, pas une prédiction.",
         more="Plus que l'année, votre profil complet montre mois, jour et heure. Gratuit et sans e-mail.", go="Voir mon profil Saju", err="Veuillez saisir une date valide.", home="/fr/", src="cta-sternzeichen-saju-tool"),
      "en": dict(fmt="{e} {a}", west="Western astrology", saju="Korean Saju", west_l="Sign (by the position of the Sun)", sajuyear="Saju year",
         cusp_w="Borderline case: the sign changes on this day; depending on the year and time, it is the previous or the next one.",
         cusp_s="Borderline case: the Saju year starts with Ipchun around February 4, and the exact moment changes every year. Around these days the birth time is needed.",
         prev="Your Saju year is still the previous year, because Ipchun comes around February 4.", y27="2027 is the year 丁未, Fire Sheep (fire, yin).",
         relh="Your element in the cycle with the fire of 2027", relnote="This only describes the structure of the cycle of elements, not a prediction.",
         more="More than the year, your full profile shows month, day and hour. Free, no email.", go="See my Saju profile", err="Please enter a valid date.", home="/en/", src="cta-sternzeichen-saju-tool")}
LAB = {"fr": ("Votre date de naissance", "Comparer"), "en": ("Your birth date", "Compare")}
SIGNPAGE = {
 "fr": dict(title="Signe astrologique ou Saju ? Votre date de naissance comparée | Palja", short="Signe astrologique vs Saju : votre date de naissance comparée", idxd="Saisissez votre date de naissance et voyez votre signe à côté de votre année dans le Saju coréen.",
  desc="Signe astrologique et Saju coréen comparés : saisissez votre date de naissance et voyez comment chaque système vous situe. Sans inscription, rien n'est enregistré.",
  body="""<h1>Signe astrologique ou Saju ? Votre date de naissance comparée</h1>
  <p class="lead">Vous connaissez sans doute votre signe. Le Saju coréen lit la même date tout autrement. Voici les deux regards côte à côte, sans jugement.</p>
  @@TOOL@@
<h2>Comment les deux systèmes lisent la même date</h2>
<table class="t">
<tr><th></th><th>Astrologie occidentale</th><th>Saju coréen</th></tr>
<tr><td>Point de départ</td><td>Où se trouve le Soleil à la naissance ? C'est de là que vient le signe.</td><td>Année, mois, jour et heure de naissance, chacun sous forme d'une paire tronc céleste et branche terrestre (les « quatre piliers »).</td></tr>
<tr><td>Éléments de base</td><td>Douze signes et, selon la méthode, planètes et maisons.</td><td>Douze animaux, cinq éléments (bois, feu, terre, métal, eau) et yin/yang dans un cycle de 60.</td></tr>
<tr><td>Début de l'année</td><td>Le zodiaque commence avec le Bélier en mars.</td><td>L'année du Saju commence avec Ipchun, vers le 4 février.</td></tr>
<tr><td>Ce qu'il faut</td><td>La date pour le signe ; l'heure et le lieu pour des éléments plus fins comme l'ascendant.</td><td>La date et, si possible, l'heure pour le pilier de l'heure.</td></tr>
</table>

<h2>Pourquoi une date peut donner deux réponses</h2>
<p>Les limites diffèrent. Un signe change vers le 20 à 23 de chaque mois, et le jour exact dépend de l'année et de l'heure. Une personne née vers le 22 décembre peut être Sagittaire ou Capricorne selon l'année. L'année du Saju, elle, change vers le 4 février. Une personne née en janvier appartient encore à l'année précédente dans le Saju, mais déjà au nouveau signe du mois.</p>

<h2>Lequel des deux a raison ?</h2>
<p>On ne peut pas trancher, car ce sont des traditions indépendantes avec leurs propres règles. Elles posent des questions différentes à la même date. La comparaison sert surtout à découvrir le second regard. Toutes deux relèvent du divertissement et de l'orientation personnelle, pas de la prédiction.</p>

<h2>Pour aller plus loin</h2>
<p>La formation de l'année du Saju est expliquée dans <a href="/fr/guides/calculer-signe-chinois">Calculer son signe chinois</a>. Les cinq éléments sont dans <a href="/fr/guides/cinq-elements-saju">Les cinq éléments du Saju</a>, et l'année 2027 dans <a href="/fr/guides/annee-de-la-chevre-de-feu-2027">L'année de la Chèvre de Feu 2027</a>.</p>
"""),
 "en": dict(title="Zodiac sign or Saju? Your birth date compared | Palja", short="Zodiac sign vs. Saju: your birth date compared", idxd="Enter your birth date and see your sign next to your year in Korean Saju.",
  desc="Zodiac sign and Korean Saju compared: enter your birth date and see how each system places you. No sign-up, nothing is stored.",
  body="""<h1>Zodiac sign or Saju? Your birth date compared</h1>
  <p class="lead">You probably know your sign. Korean Saju reads the same date in a completely different way. Here are both views side by side, without judging either.</p>
  @@TOOL@@
<h2>How the two systems read the same date</h2>
<table class="t">
<tr><th></th><th>Western astrology</th><th>Korean Saju</th></tr>
<tr><td>Starting point</td><td>Where is the Sun at birth? That gives the sign.</td><td>Year, month, day and hour of birth, each as a pair of heavenly stem and earthly branch (the "four pillars").</td></tr>
<tr><td>Building blocks</td><td>Twelve signs and, depending on the method, planets and houses.</td><td>Twelve animals, five elements (wood, fire, earth, metal, water) and yin/yang in a 60-year cycle.</td></tr>
<tr><td>Start of the year</td><td>The zodiac begins with Aries in March.</td><td>The Saju year begins with Ipchun, around February 4.</td></tr>
<tr><td>What you need</td><td>The date for the sign; time and place for finer details such as the ascendant.</td><td>The date and, if possible, the time for the hour pillar.</td></tr>
</table>

<h2>Why one date can give you two answers</h2>
<p>The boundaries differ. A sign changes around the 20th to 23rd of a month, and the exact day depends on the year and the time. Someone born around December 22 can be Sagittarius or Capricorn depending on the year. The Saju year changes around February 4. Someone born in January still belongs to the previous year in Saju, but already to the new sign of the month.</p>

<h2>Which one is right?</h2>
<p>That cannot be settled, because they are independent traditions with their own rules. They ask different questions of the same date. The comparison is mainly a way to get to know the second perspective. Both are entertainment and personal orientation, not prediction.</p>

<h2>Keep reading</h2>
<p>How the Saju year is formed is explained in <a href="/en/guides/calculate-chinese-zodiac">How to calculate your Chinese zodiac sign</a>. The five elements are in <a href="/en/guides/five-elements-saju">The five elements in Saju</a>, and the year 2027 in <a href="/en/guides/year-of-the-fire-sheep-2027">The year of the Fire Sheep 2027</a>.</p>
""")}

de_page = (ROOT / FILE["sign"]["de"]).with_suffix(".html").read_text(encoding="utf-8")
css = re.search(r'<style>\n  \.sv\{.*?</style>', de_page, re.S).group(0)
js_tpl = re.search(r'<script>\n\(function\(\)\{.*?\}\)\(\);\n</script>', de_page, re.S).group(0)
js_tpl = re.sub(r'var L=\{.*?\};\nvar \$', 'var L=@@L@@;\nvar $', js_tpl, count=1, flags=re.S)
sub = lambda pat, rep, s: re.sub(pat, lambda m: rep, s, flags=re.M)

def build(kind, lang):
    tpl = (ROOT / TPL[lang]).read_text(encoding="utf-8")
    head = tpl[:tpl.index('<div class="wrap">')]
    back = re.search(r'  <a class="back"[^\n]*\n', tpl).group(0)
    key = "seollal" if kind == "seollal" else "sign"
    tail = tpl[tpl.index("<script>\ntry { var s"):].replace("seo-neujahr-2027", "seo-seollal" if kind == "seollal" else "seo-sternzeichen-saju")
    c = SEO[lang] if kind == "seollal" else SIGNPAGE[lang]
    url = URL[key][lang]
    body = c["body"]
    if kind == "sign":
        L = {"signs": SIGNS[lang], "animals": ANIM[lang], "elem": ELEM[lang], "pol": POL[lang], "rel": REL[lang]}
        L.update(UI[lang])
        tool = (css + f'\n  <div class="sv"><label for="sv-date">{LAB[lang][0]}</label>'
                f'<input type="date" id="sv-date" min="1900-01-01" max="2100-12-31"><button id="sv-go" type="button">{LAB[lang][1]}</button>'
                f'<div id="sv-out" aria-live="polite"></div></div>\n' + js_tpl.replace("@@L@@", json.dumps(L, ensure_ascii=False)))
        body = body.replace("@@TOOL@@", tool)
    d = html.escape(c["desc"], quote=True)
    head = sub(r'^<title>.*</title>$', f'<title>{html.escape(c["title"])}</title>', head)
    head = sub(r'^<meta name="description".*$', f'<meta name="description" content="{d}">', head)
    head = sub(r'^<link rel="canonical".*$', f'<link rel="canonical" href="{url}">', head)
    head = sub(r'^<meta property="og:title".*$', f'<meta property="og:title" content="{html.escape(c["short"], quote=True)}">', head)
    head = sub(r'^<meta property="og:description".*$', f'<meta property="og:description" content="{d}">', head)
    head = sub(r'^<meta property="og:url".*$', f'<meta property="og:url" content="{url}">', head)
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": c["short"], "description": c["desc"], "inLanguage": lang,
          "mainEntityOfPage": url, "author": {"@type": "Organization", "name": "Palja"}, "publisher": {"@type": "Organization", "name": "Palja"}}
    head = sub(r'^<script type="application/ld\+json">.*</script>$', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>', head)
    ct = CTA[lang]
    srckey = "seollal" if kind == "seollal" else "sternzeichen-saju"
    cta = (f'\n  <div class="cta">\n    <h2>{ct[0]}</h2>\n    <p>{ct[1]}</p>\n    <a class="btn" href="{HOME[lang]}?src=cta-{srckey}">{ct[2]}</a>\n  </div>\n'
           f'  <nav class="more"><a href="{ct[3]}">{ct[4]}</a></nav>\n  <p class="note">{ct[5]}</p>\n</div>\n')
    out = ROOT / (FILE[key][lang] + ".html")
    out.write_text(head + '<div class="wrap">\n' + back + "  " + body + cta + tail, encoding="utf-8")
    ip = ROOT / (PREFIX[lang].strip("/") + "/index.html"); it = ip.read_text(encoding="utf-8")
    href = PREFIX[lang] + FILE[key][lang].split("/")[-1]
    if href not in it:
        it = it.replace("<ul><li>", f'<ul><li><a href="{href}">{c["short"]}</a><span class="d">{c["idxd"]}</span></li><li>', 1)
        ip.write_text(it, encoding="utf-8")
    sp = ROOT / "sitemap.xml"; st = sp.read_text(encoding="utf-8")
    if url not in st:
        st = st.replace("</urlset>", f'  <url>\n    <loc>{url}</loc>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n</urlset>')
        sp.write_text(st, encoding="utf-8")
    print("wrote", out.relative_to(ROOT))

for kind in ("seollal", "sign"):
    for lang in ("fr", "en"):
        build(kind, lang)

# 4-language hreflang on all eight pages
for key in URL:
    block = "".join(f'<link rel="alternate" hreflang="{l}" href="{URL[key][l]}">\n' for l in ("de", "en", "fr", "es"))
    for lang, rel in FILE[key].items():
        f = ROOT / (rel + ".html"); t = f.read_text(encoding="utf-8")
        t = re.sub(r'^<link rel="alternate" hreflang="[a-z]+" href="[^"]*">\n', '', t, flags=re.M)
        t = t.replace(f'<link rel="canonical" href="{URL[key][lang]}">\n', f'<link rel="canonical" href="{URL[key][lang]}">\n' + block, 1)
        f.write_text(t, encoding="utf-8")
print("hreflang done")
