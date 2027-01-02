#!/usr/bin/env python3
"""Creates the 'couple compatibility in Saju' guide (DE, ES, FR, EN): animal harmonies, six pairs, tension pairs.
Static text only, no tool/JS. Adds the page to the guide index and sitemap. Run before add_top_cta.py. Idempotent."""
import pathlib, re, json, html
ROOT = pathlib.Path(__file__).resolve().parent.parent / "static_site"

# index: 0 rat 1 ox 2 tiger 3 rabbit 4 dragon 5 snake 6 horse 7 sheep 8 monkey 9 rooster 10 dog 11 pig
TRIOS = [(0, 4, 8), (1, 5, 9), (2, 6, 10), (3, 7, 11)]      # water, metal, fire, wood
SIXES = [(0, 1), (2, 11), (3, 10), (4, 9), (5, 8), (6, 7)]
CLASH = [(0, 6), (1, 7), (2, 8), (3, 9), (4, 10), (5, 11)]

ANIMALS = {
 "de": ["Ratte", "Ochse", "Tiger", "Hase", "Drache", "Schlange", "Pferd", "Schaf", "Affe", "Hahn", "Hund", "Schwein"],
 "es": ["Rata", "Buey", "Tigre", "Conejo", "Dragón", "Serpiente", "Caballo", "Cabra", "Mono", "Gallo", "Perro", "Cerdo"],
 "fr": ["Rat", "Bœuf", "Tigre", "Lapin", "Dragon", "Serpent", "Cheval", "Chèvre", "Singe", "Coq", "Chien", "Cochon"],
 "en": ["Rat", "Ox", "Tiger", "Rabbit", "Dragon", "Snake", "Horse", "Sheep", "Monkey", "Rooster", "Dog", "Pig"]}
TRIO_EL = {"de": ["Wasser", "Metall", "Feuer", "Holz"], "es": ["Agua", "Metal", "Fuego", "Madera"],
           "fr": ["Eau", "Métal", "Feu", "Bois"], "en": ["Water", "Metal", "Fire", "Wood"]}
JOIN = {"de": " – ", "es": " – ", "fr": " – ", "en": " – "}

P = {
 "de": dict(tpl="wissen/chinesisches-neujahr-2027.html", dir="wissen", slug="partner-kompatibilitaet-saju",
  domain="https://palja.de/wissen/", home="/", idxpre="/wissen/", beacon="seo-paar", anchor="kompatibilitaet",
  title="Partner-Kompatibilität im Saju: welche Tierzeichen harmonieren | Palja",
  short="Partner-Kompatibilität im Saju: welche Tierzeichen harmonieren",
  desc="Welche koreanischen Tierzeichen passen laut Saju-Tradition zusammen? Dreiergruppen, Sechser-Paare und Spannungspaare im Überblick, dazu ein kostenloser Paar-Check.",
  idxd="Dreiergruppen, Sechser-Paare und Spannungspaare der zwölf Tierzeichen, verständlich erklärt.",
  h1="Partner-Kompatibilität im Saju: welche Tierzeichen harmonieren",
  lead="Im koreanischen Saju wird die Beziehung zweier Menschen unter anderem über ihre Tierzeichen gelesen. Hier siehst du, welche Tierzeichen laut Tradition zusammengehören, welche sich ergänzen und wo es eher Spannung gibt – als Einstieg und ohne Wertung.",
  s1="Was „Kompatibilität“ im Saju bedeutet",
  p1="Das Tierzeichen ist nur eine Ebene. Ein vollständiger Vergleich schaut zusätzlich auf die fünf Elemente, auf Yin und Yang und auf die Tagessäule. Der Tierzeichen-Vergleich ist deshalb ein grober Einstieg: Er zeigt Tendenzen in der Überlieferung, keine festen Urteile über eine Beziehung.",
  s2="Die vier Dreiergruppen", p2="Laut Tradition bilden je drei Tierzeichen eine Gruppe, die sich nahesteht und einem gemeinsamen Element zugeordnet ist.",
  th2=("Gruppe", "Tierzeichen", "Element"),
  s3="Die sechs Paare", p3="Außerdem gelten sechs Paare als besonders verbunden. Sie ergänzen sich, ohne derselben Dreiergruppe anzugehören.",
  th3=("Paar",),
  s4="Spannungspaare", p4="Sechs Tierzeichen stehen einander im Kreis der zwölf gegenüber. In der Überlieferung gilt das als Spannung: Unterschiede treten deutlicher hervor. Das bedeutet nicht, dass eine Beziehung nicht gelingen kann. Es beschreibt, wo Aufmerksamkeit füreinander hilft.",
  th4=("Paar",),
  s5="Und 2027?", p5="2027 ist ein Schaf-Jahr (Feuer-Schaf). Laut Tradition gehören Hase und Schwein zur selben Dreiergruppe wie das Schaf, das Pferd ist sein Sechser-Partner, und der Ochse steht ihm gegenüber. Das sagt nur etwas über die Ebene der Tierzeichen, nicht über dich oder deine Beziehung.",
  s6="Was ein Tierzeichen-Vergleich nicht kann", p6="Er berücksichtigt weder Geburtsmonat und -tag noch die Elemente. Zwei Menschen mit „passenden“ Tierzeichen können sehr verschieden sein, zwei mit Spannungspaar sehr vertraut. Saju ist eine Deutungslehre zur Orientierung, keine Vorhersage.",
  s7="Das Geburtsdatum der anderen Person fehlt?", p7="Im Palja-Paar-Check kannst du einen Einladungslink erstellen und teilen. Die andere Person gibt ihr Datum selbst ein. Geteilt werden nur Tierzeichen und Element, nie das Geburtsdatum.",
  more="Weiterlesen", morep='Wie dein Tierzeichen bestimmt wird, steht unter <a href="/wissen/koreanisches-tierkreiszeichen-ddi">Koreanisches Tierkreiszeichen (Ddi)</a>. Die fünf Elemente erklärt <a href="/wissen/fuenf-elemente-saju">Die fünf Elemente im Saju</a>, das Jahr 2027 <a href="/wissen/jahr-des-feuer-schafs-2027">Jahr des Feuer-Schafs 2027</a>.',
  cta=("Euer Paar-Check, kostenlos", "Gib zwei Geburtsdaten ein und sieh eine Vorschau eurer Kombination nach der koreanischen Saju-Lehre. Ohne E-Mail.", "Paar-Check starten"),
  nav=("/wissen/", "Alle Ratgeber"),
  note="Saju und Astrologie sind traditionelle Deutungslehren und dienen hier der Unterhaltung und als persönliche Orientierung. Es sind keine sicheren Vorhersagen und kein Ersatz für professionelle Beratung.",
  back="← Zu Palja", ogimg="og-image.jpg"),
 "es": dict(tpl="es/guias/ano-nuevo-chino-2027.html", dir="es/guias", slug="compatibilidad-de-pareja-saju",
  domain="https://palja.es/guias/", home="/es/", idxpre="/es/guias/", beacon="seo-es-paar", anchor="compatibilidad",
  title="Compatibilidad de pareja en el Saju: animales que armonizan | Palja",
  short="Compatibilidad de pareja en el Saju: qué animales armonizan",
  desc="¿Qué animales coreanos encajan según la tradición del Saju? Tríos, parejas de seis y pares de tensión de un vistazo, con una comprobación de pareja gratuita.",
  idxd="Tríos, parejas de seis y pares de tensión de los doce animales, explicados con claridad.",
  h1="Compatibilidad de pareja en el Saju: qué animales armonizan",
  lead="En el Saju coreano, la relación entre dos personas se lee, entre otras cosas, a través de sus animales. Aquí ves qué animales van juntos según la tradición, cuáles se complementan y dónde hay más tensión, como introducción y sin juicios.",
  s1="Qué significa «compatibilidad» en el Saju",
  p1="El animal es solo una capa. Una comparación completa mira además los cinco elementos, el yin y el yang y el pilar del día. Por eso comparar animales es una primera aproximación: muestra tendencias de la tradición, no veredictos sobre una relación.",
  s2="Los cuatro tríos", p2="Según la tradición, tres animales forman un grupo cercano, asociado a un elemento común.",
  th2=("Grupo", "Animales", "Elemento"),
  s3="Las seis parejas", p3="Además, seis parejas se consideran especialmente unidas. Se complementan sin pertenecer al mismo trío.",
  th3=("Pareja",),
  s4="Pares de tensión", p4="Seis animales se encuentran frente a frente en el círculo de los doce. La tradición lo describe como tensión: las diferencias se notan más. No significa que una relación no pueda funcionar; indica dónde ayuda prestarse atención mutua.",
  th4=("Pareja",),
  s5="¿Y 2027?", p5="2027 es un año de la Cabra (Cabra de Fuego). Según la tradición, el Conejo y el Cerdo pertenecen al mismo trío que la Cabra, el Caballo es su pareja de seis y el Buey está frente a ella. Esto solo habla del plano de los animales, no de ti ni de tu relación.",
  s6="Lo que una comparación de animales no puede hacer", p6="No tiene en cuenta el mes ni el día de nacimiento, ni los elementos. Dos personas con animales «compatibles» pueden ser muy distintas, y dos con un par de tensión, muy cercanas. El Saju es una tradición interpretativa de orientación, no una predicción.",
  s7="¿No tienes la fecha de la otra persona?", p7="En la comprobación de pareja de Palja puedes crear un enlace de invitación y compartirlo. La otra persona escribe su fecha ella misma. Solo se comparte el animal y el elemento, nunca la fecha de nacimiento.",
  more="Sigue leyendo", morep='Cómo se determina tu animal, en <a href="/es/guias/zodiaco-coreano-ddi">Zodiaco coreano (Ddi)</a>. Los cinco elementos, en <a href="/es/guias/cinco-elementos-saju">Los cinco elementos del Saju</a>, y el año 2027 en <a href="/es/guias/ano-de-la-cabra-de-fuego-2027">Año de la Cabra de Fuego 2027</a>.',
  cta=("Vuestra comprobación de pareja, gratis", "Escribe dos fechas de nacimiento y mira un adelanto de vuestra combinación según el Saju coreano. Sin correo.", "Empezar la comprobación"),
  nav=("/es/guias/", "Todas las guías"),
  note="El Saju y la astrología son tradiciones interpretativas y aquí sirven de entretenimiento y orientación personal. No son predicciones seguras ni sustituyen el asesoramiento profesional.",
  back="← Volver a Palja", ogimg="og-image-es.jpg"),
 "fr": dict(tpl="fr/guides/nouvel-an-chinois-2027.html", dir="fr/guides", slug="compatibilite-de-couple-saju",
  domain="https://palja.fr/guides/", home="/fr/", idxpre="/fr/guides/", beacon="seo-fr-paar", anchor="compatibilite",
  title="Compatibilité de couple en Saju : les animaux qui s'accordent | Palja",
  short="Compatibilité de couple en Saju : quels animaux s'accordent",
  desc="Quels animaux coréens vont ensemble selon la tradition du Saju ? Trios, paires de six et paires de tension en un coup d'œil, avec un test de couple gratuit.",
  idxd="Trios, paires de six et paires de tension des douze animaux, expliqués simplement.",
  h1="Compatibilité de couple en Saju : quels animaux s'accordent",
  lead="Dans le Saju coréen, la relation entre deux personnes se lit notamment à travers leurs animaux. Vous voyez ici quels animaux vont ensemble selon la tradition, lesquels se complètent et où il y a plutôt de la tension, en guise d'introduction et sans jugement.",
  s1="Ce que signifie « compatibilité » en Saju",
  p1="L'animal n'est qu'un niveau. Une comparaison complète regarde aussi les cinq éléments, le yin et le yang et le pilier du jour. Comparer les animaux est donc une première approche : elle montre des tendances de la tradition, pas des verdicts sur une relation.",
  s2="Les quatre trios", p2="Selon la tradition, trois animaux forment un groupe proche, associé à un élément commun.",
  th2=("Groupe", "Animaux", "Élément"),
  s3="Les six paires", p3="Six paires sont en outre considérées comme particulièrement liées. Elles se complètent sans appartenir au même trio.",
  th3=("Paire",),
  s4="Paires de tension", p4="Six animaux se font face dans le cercle des douze. La tradition parle de tension : les différences ressortent davantage. Cela ne veut pas dire qu'une relation ne peut pas réussir ; cela indique où l'attention portée à l'autre aide.",
  th4=("Paire",),
  s5="Et 2027 ?", p5="2027 est une année de la Chèvre (Chèvre de feu). Selon la tradition, le Lapin et le Cochon font partie du même trio que la Chèvre, le Cheval est sa paire de six et le Bœuf lui fait face. Cela ne concerne que le niveau des animaux, ni vous ni votre relation.",
  s6="Ce qu'une comparaison d'animaux ne peut pas faire", p6="Elle ne tient compte ni du mois et du jour de naissance, ni des éléments. Deux personnes aux animaux « compatibles » peuvent être très différentes, et deux personnes en paire de tension très proches. Le Saju est une tradition d'interprétation pour s'orienter, pas une prédiction.",
  s7="Vous n'avez pas la date de l'autre personne ?", p7="Dans le test de couple de Palja, vous pouvez créer un lien d'invitation et le partager. L'autre personne saisit elle-même sa date. Seuls l'animal et l'élément sont partagés, jamais la date de naissance.",
  more="À lire aussi", morep='Comment votre animal est déterminé : <a href="/fr/guides/zodiaque-coreen-ddi">Zodiaque coréen (Ddi)</a>. Les cinq éléments : <a href="/fr/guides/cinq-elements-saju">Les cinq éléments du Saju</a>, et l\'année 2027 : <a href="/fr/guides/annee-de-la-chevre-de-feu-2027">Année de la Chèvre de feu 2027</a>.',
  cta=("Votre test de couple, gratuit", "Saisissez deux dates de naissance et voyez un aperçu de votre combinaison selon le Saju coréen. Sans e-mail.", "Lancer le test de couple"),
  nav=("/fr/guides/", "Tous les guides"),
  note="Le Saju et l'astrologie sont des traditions d'interprétation et servent ici de divertissement et d'orientation personnelle. Ce ne sont pas des prédictions sûres et elles ne remplacent pas un conseil professionnel.",
  back="← Retour à Palja", ogimg="og-image-fr.jpg"),
 "en": dict(tpl="en/guides/chinese-new-year-2027.html", dir="en/guides", slug="couple-compatibility-saju",
  domain="https://palja.one/en/guides/", home="/en/", idxpre="/en/guides/", beacon="seo-en-paar", anchor="compatibility",
  title="Couple compatibility in Saju: which Korean animals match | Palja",
  short="Couple compatibility in Saju: which animals match",
  desc="Which Korean animals go together in the Saju tradition? Trios, six-pairs and tension pairs at a glance, plus a free couple check.",
  idxd="Trios, six-pairs and tension pairs of the twelve animals, explained plainly.",
  h1="Couple compatibility in Saju: which animals match",
  lead="In Korean Saju, the relationship between two people is read partly through their animals. Here you can see which animals belong together in the tradition, which complement each other and where there is more tension, as an introduction and without judgment.",
  s1="What \u201ccompatibility\u201d means in Saju",
  p1="The animal is only one layer. A full comparison also looks at the five elements, yin and yang and the day pillar. Comparing animals is therefore a rough first step: it shows tendencies in the tradition, not verdicts on a relationship.",
  s2="The four trios", p2="In the tradition, three animals form a close group linked to a shared element.",
  th2=("Group", "Animals", "Element"),
  s3="The six pairs", p3="Six pairs are also seen as especially close. They complement each other without belonging to the same trio.",
  th3=("Pair",),
  s4="Tension pairs", p4="Six animals face each other in the circle of twelve. The tradition calls this tension: differences stand out more. It does not mean a relationship cannot work; it points to where paying attention to each other helps.",
  th4=("Pair",),
  s5="And 2027?", p5="2027 is a Sheep year (Fire Sheep). In the tradition, the Rabbit and the Pig belong to the same trio as the Sheep, the Horse is its six-pair partner and the Ox faces it. This only concerns the animal level, not you or your relationship.",
  s6="What an animal comparison cannot do", p6="It takes neither birth month and day nor the elements into account. Two people with \u201cmatching\u201d animals can be very different, and two with a tension pair very close. Saju is an interpretive tradition for orientation, not a prediction.",
  s7="Don't have the other person's birth date?", p7="In Palja's couple check you can create an invite link and share it. The other person enters their own date. Only animal and element are shared, never the birth date.",
  more="Keep reading", morep='How your animal is determined: <a href="/en/guides/korean-zodiac-ddi">Korean zodiac (Ddi)</a>. The five elements: <a href="/en/guides/five-elements-saju">The five elements in Saju</a>, and the year 2027: <a href="/en/guides/year-of-the-fire-sheep-2027">Year of the Fire Sheep 2027</a>.',
  cta=("Your couple check, free", "Enter two birth dates and see a preview of your combination by Korean Saju. No email.", "Start the couple check"),
  nav=("/en/guides/", "All guides"),
  note="Saju and astrology are interpretive traditions and serve here as entertainment and personal orientation. They are not reliable predictions and no substitute for professional advice.",
  back="← Back to Palja", ogimg="og-image-en.jpg"),
}

SLUG = {
 "de": [a + "-2027-koreanisches-horoskop" for a in ["ratte", "ochse", "tiger", "hase", "drache", "schlange", "pferd", "schaf", "affe", "hahn", "hund", "schwein"]],
 "es": [a + "-2027-horoscopo-coreano" for a in ["rata", "buey", "tigre", "conejo", "dragon", "serpiente", "caballo", "cabra", "mono", "gallo", "perro", "cerdo"]],
 "fr": [a + "-2027-horoscope-coreen" for a in ["rat", "boeuf", "tigre", "lapin", "dragon", "serpent", "cheval", "chevre", "singe", "coq", "chien", "cochon"]],
 "en": [None] * 12}
ALL = {
 "de": ("Alle zwölf Tierzeichen im Überblick", "Zu jedem Tierzeichen: die beiden Partner der Dreiergruppe, der Sechser-Partner und das Spannungspaar. Ein Klick führt zur Seite des Tierzeichens.", ("Tierzeichen", "Dreiergruppe", "Sechser-Partner", "Spannung")),
 "es": ("Los doce animales de un vistazo", "Para cada animal: los dos compañeros del trío, la pareja de seis y el par de tensión. Un clic lleva a la página del animal.", ("Animal", "Trío", "Pareja de seis", "Tensión")),
 "fr": ("Les douze animaux en un coup d'œil", "Pour chaque animal : les deux partenaires du trio, la paire de six et la paire de tension. Un clic mène à la page de l'animal.", ("Animal", "Trio", "Paire de six", "Tension")),
 "en": ("All twelve animals at a glance", "For each animal: the two trio partners, the six-pair partner and the tension pair.", ("Animal", "Trio", "Six-pair partner", "Tension"))}

def animal_table(lang):
    A = ANIMALS[lang]
    rows = []
    for i in range(12):
        trio = next(t for t in TRIOS if i in t)
        tp = [A[j] for j in trio if j != i]
        six = next(p for p in SIXES if i in p); sx = A[six[0] if six[1] == i else six[1]]
        cl = next(p for p in CLASH if i in p); cx = A[cl[0] if cl[1] == i else cl[1]]
        name = A[i]
        if SLUG[lang][i]:
            name = f'<a href="{P[lang]["idxpre"]}{SLUG[lang][i]}">{name}</a>'
        rows.append((name, JOIN[lang].join(tp), sx, cx))
    return table(ALL[lang][2], rows)

URL = {l: c["domain"] + c["slug"] for l, c in P.items()}

def table(head, rows):
    h = "".join(f"<th>{x}</th>" for x in head)
    r = "".join("<tr>" + "".join(f"<td>{x}</td>" for x in row) + "</tr>\n" for row in rows)
    return f'<table class="t">\n<tr>{h}</tr>\n{r}</table>'

for lang, c in P.items():
    A = ANIMALS[lang]
    pair = lambda p: JOIN[lang].join(A[i] for i in p)
    t_trio = table(c["th2"], [(str(i + 1), pair(t), TRIO_EL[lang][i]) for i, t in enumerate(TRIOS)])
    t_six = table(c["th3"], [(pair(p),) for p in SIXES])
    t_clash = table(c["th4"], [(pair(p),) for p in CLASH])
    body = (f'<h1>{c["h1"]}</h1>\n  <p class="lead">{c["lead"]}</p>\n'
            f'<h2>{c["s1"]}</h2>\n<p>{c["p1"]}</p>\n'
            f'<h2>{c["s2"]}</h2>\n<p>{c["p2"]}</p>\n{t_trio}\n'
            f'<h2>{c["s3"]}</h2>\n<p>{c["p3"]}</p>\n{t_six}\n'
            f'<h2>{c["s4"]}</h2>\n<p>{c["p4"]}</p>\n{t_clash}\n'
            f'<h2>{ALL[lang][0]}</h2>\n<p>{ALL[lang][1]}</p>\n{animal_table(lang)}\n'
            f'<h2>{c["s5"]}</h2>\n<p>{c["p5"]}</p>\n'
            f'<h2>{c["s6"]}</h2>\n<p>{c["p6"]}</p>\n'
            f'<h2>{c["s7"]}</h2>\n<p>{c["p7"]}</p>\n'
            f'<h2>{c["more"]}</h2>\n<p>{c["morep"]}</p>\n')
    tpl = (ROOT / c["tpl"]).read_text(encoding="utf-8")
    head = tpl[:tpl.index('<div class="wrap">')]
    back = f'  <a class="back" href="{c["home"]}">{c["back"]}</a>\n'
    tail = tpl[tpl.index("<script>\ntry { var s"):]
    tail = re.sub(r'var s = "seo-[^"]*"', f'var s = "{c["beacon"]}"', tail)
    d = html.escape(c["desc"], quote=True)
    sub = lambda pat, rep, s: re.sub(pat, lambda m: rep, s, flags=re.M)
    head = sub(r'^<title>.*</title>$', f'<title>{html.escape(c["title"], quote=False)}</title>', head)
    head = sub(r'^<meta name="description".*$', f'<meta name="description" content="{d}">', head)
    head = sub(r'^<link rel="canonical".*$', f'<link rel="canonical" href="{URL[lang]}">', head)
    for l2 in ("de", "en", "fr", "es"):
        head = sub(rf'^<link rel="alternate" hreflang="{l2}".*$', f'<link rel="alternate" hreflang="{l2}" href="{URL[l2]}">', head)
    head = sub(r'^<meta property="og:title".*$', f'<meta property="og:title" content="{html.escape(c["short"], quote=True)}">', head)
    head = sub(r'^<meta property="og:description".*$', f'<meta property="og:description" content="{d}">', head)
    head = sub(r'^<meta property="og:url".*$', f'<meta property="og:url" content="{URL[lang]}">', head)
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": c["short"], "description": c["desc"], "inLanguage": lang,
          "mainEntityOfPage": URL[lang], "author": {"@type": "Organization", "name": "Palja"}, "publisher": {"@type": "Organization", "name": "Palja"}}
    head = sub(r'^<script type="application/ld\+json">.*</script>$', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>', head)
    cta = (f'\n  <div class="cta">\n    <h2>{c["cta"][0]}</h2>\n    <p>{c["cta"][1]}</p>\n'
           f'    <a class="btn" href="{c["home"]}?src=cta-paar#{c["anchor"]}">{c["cta"][2]}</a>\n  </div>\n'
           f'  <nav class="more"><a href="{c["nav"][0]}">{c["nav"][1]}</a></nav>\n  <p class="note">{c["note"]}</p>\n</div>\n')
    out = ROOT / c["dir"] / (c["slug"] + ".html")
    out.write_text(head + '<div class="wrap">\n' + back + "  " + body + cta + tail, encoding="utf-8")
    ip = ROOT / c["dir"] / "index.html"; it = ip.read_text(encoding="utf-8")
    href = c["idxpre"] + c["slug"]
    if href not in it:
        assert "<ul><li>" in it, ip
        it = it.replace("<ul><li>", f'<ul><li><a href="{href}">{c["short"]}</a><span class="d">{c["idxd"]}</span></li><li>', 1)
        ip.write_text(it, encoding="utf-8")
    for f in sorted((ROOT / c["dir"]).glob("*.html")):
        if f.name in ("index.html", out.name):
            continue
        t = f.read_text(encoding="utf-8")
        if href in t or '<nav class="more">' not in t:
            continue
        t2 = re.sub(r'(<nav class="more">.*?)(</nav>)', lambda m: m.group(1) + f'<br><a href="{href}">{c["short"]}</a>' + m.group(2), t, count=1, flags=re.S)
        if t2 != t:
            f.write_text(t2, encoding="utf-8")
    sp = ROOT / "sitemap.xml"; st = sp.read_text(encoding="utf-8")
    if lang == "de" and URL[lang] not in st:   # ES/FR/EN serve their own sitemaps; no cross-domain URLs here
        st = st.replace("</urlset>", f'  <url>\n    <loc>{URL[lang]}</loc>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n</urlset>')
        sp.write_text(st, encoding="utf-8")
    print("wrote", out.relative_to(ROOT))
