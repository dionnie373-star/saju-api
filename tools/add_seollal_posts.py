#!/usr/bin/env python3
"""Creates the two Seollal articles (DE, ES) from the new-year page templates. Idempotent (overwrites).
Run before add_top_cta.py. Registers entries in index pages and sitemap if missing."""
import pathlib, re, json, html
ROOT = pathlib.Path(__file__).resolve().parent.parent / "static_site"
P = {
 "de": dict(tpl="wissen/chinesisches-neujahr-2027.html", out="wissen/seollal-koreanisches-neujahr.html",
   url="https://palja.de/wissen/seollal-koreanisches-neujahr", home="/", idx="wissen/index.html",
   title="Seollal: das koreanische Neujahr einfach erklärt | Palja",
   h1="Was ist Seollal? Das koreanische Neujahr einfach erklärt",
   desc="Seollal ist das koreanische Neujahrsfest. 2027 fällt es auf den 6. Februar. Bräuche, Essen, Begrüßung und wie das Fest zum Saju-Jahr passt.",
   short="Seollal: das koreanische Neujahr einfach erklärt", idxd="Bräuche, Essen und Begrüßung zum Seollal und warum im Saju trotzdem Lichun zählt.",
   alt="https://palja.es/guias/seollal-ano-nuevo-coreano",
   body="""<h1>Was ist Seollal? Das koreanische Neujahr einfach erklärt</h1>
  <p class="lead">Seollal (설날) ist das koreanische Neujahrsfest und gemeinsam mit Chuseok der wichtigste Familienfeiertag des Landes. 2027 fällt es auf Samstag, den 6. Februar.</p>
  
<h2>Wann ist Seollal?</h2>
<p>Seollal ist der erste Tag des ersten Mondmonats. Weil der Mondkalender nicht genau zum Sonnenjahr passt, wandert das Datum jedes Jahr, meist zwischen Ende Januar und Mitte Februar. 2027 ist es der <strong>6. Februar</strong>, und es beginnt das Jahr des Feuer-Schafs (丁未). In Südkorea ist Seollal ein gesetzlicher Feiertag über drei Tage: der Tag davor, der Neujahrstag und der Tag danach.</p>

<h2>Wie wird Seollal gefeiert?</h2>
<p>Im Mittelpunkt steht die Familie. Viele reisen am Vortag zu den Eltern oder Großeltern, deshalb sind Straßen und Bahnhöfe um Seollal besonders voll. Am Morgen gibt es meist ein Gedenkritual für die Vorfahren, danach gemeinsames Essen und der Neujahrsgruß an die Älteren. Üblich sind außerdem Brettspiele wie Yutnori und der Besuch bei Verwandten.</p>
<table class="t">
<tr><th>Begriff</th><th>Koreanisch</th><th>Bedeutung</th></tr>
<tr><td>Charye</td><td>차례</td><td>Gedenkritual für die Vorfahren am Morgen</td></tr>
<tr><td>Sebae</td><td>세배</td><td>tiefe Verbeugung vor den Älteren zum neuen Jahr</td></tr>
<tr><td>Deokdam</td><td>덕담</td><td>gute Wünsche, mit denen die Älteren antworten</td></tr>
<tr><td>Sebaetdon</td><td>세뱃돈</td><td>kleines Geldgeschenk, vor allem für Kinder</td></tr>
<tr><td>Tteokguk</td><td>떡국</td><td>Suppe mit weißen, geschnittenen Reiskuchen</td></tr>
<tr><td>Hanbok</td><td>한복</td><td>traditionelle Festkleidung, heute oft nur noch für Fotos oder Feiern</td></tr>
<tr><td>Yutnori</td><td>윷놀이</td><td>traditionelles Würfelspiel mit vier Stäbchen</td></tr>
</table>

<h2>Die Neujahrssuppe und das Alter</h2>
<p>Zu Seollal gehört Tteokguk. Die weißen Reiskuchen stehen für einen sauberen Neubeginn, und es gibt die Redensart, dass man mit einer Schale Tteokguk ein Jahr älter wird. Das hängt mit der alten koreanischen Altersrechnung zusammen, bei der alle zum Neujahr ein Jahr dazubekamen. Seit Juni 2023 gilt in Korea für Gesetze und Ämter offiziell das international übliche Alter, im Alltag wird die Redensart aber weiter erzählt.</p>

<h2>Was man zu Seollal sagt</h2>
<p>Der klassische Gruß lautet <em>Saehae bok mani badeuseyo</em> (새해 복 많이 받으세요). Sinngemäß heißt das: „Mögest du im neuen Jahr viel Glück empfangen.“ Er passt für Familie, Freunde und Kollegen.</p>

<h2>Seollal und Saju: zwei verschiedene Anfänge</h2>
<p>Das Fest folgt dem Mondkalender. Das Saju-Jahr beginnt dagegen mit Ipchun (입춘, bei uns oft Lichun genannt), dem Beginn des Frühlings um den 4. Februar. 2027 liegt Ipchun also etwa zwei Tage vor Seollal. Wer in diesem Fenster geboren wurde, kann im Alltagshoroskop und im Saju zwei verschiedene Tiere haben. Wie die Rechnung geht, steht in <a href="/wissen/chinesisches-tierkreiszeichen-berechnen">Chinesisches Tierkreiszeichen berechnen</a>.</p>

<h2>Weiterlesen</h2>
<p>Den Vergleich mit dem chinesischen Neujahr findest du unter <a href="/wissen/chinesisches-neujahr-2027">Chinesisches Neujahr 2027</a>, die Symbolik des Jahres unter <a href="/wissen/jahr-des-feuer-schafs-2027">Jahr des Feuer-Schafs 2027</a>.</p>
""",
   cta=("Dein Fünf-Elemente-Profil, kostenlos", "Aus deinem Geburtsdatum (und, wenn du sie kennst, der Uhrzeit) erstellen wir dein persönliches Profil nach der koreanischen Saju-Lehre.", "Kostenloses Profil erstellen"),
   nav=("/wissen/", "Alle Ratgeber"),
   note="Saju ist eine traditionelle Deutungslehre und dient hier der Unterhaltung und als persönliche Orientierung. Es sind keine sicheren Vorhersagen und kein Ersatz für professionelle Beratung."),
 "es": dict(tpl="es/guias/ano-nuevo-chino-2027.html", out="es/guias/seollal-ano-nuevo-coreano.html",
   url="https://palja.es/guias/seollal-ano-nuevo-coreano", home="/es/", idx="es/guias/index.html",
   title="Seollal: cómo se celebra el Año Nuevo coreano | Palja",
   h1="Seollal: cómo se celebra el Año Nuevo coreano",
   desc="Seollal es el Año Nuevo coreano. En 2027 cae el 6 de febrero. Costumbres, comida, saludos y cómo encaja con el año del Saju.",
   short="Seollal: cómo se celebra el Año Nuevo coreano", idxd="Costumbres, comida y saludos de Seollal, y por qué en el Saju cuenta Ipchun.",
   alt="https://palja.de/wissen/seollal-koreanisches-neujahr",
   body="""<h1>Seollal: cómo se celebra el Año Nuevo coreano</h1>
  <p class="lead">Seollal (설날) es el Año Nuevo coreano y, junto con Chuseok, la fiesta familiar más importante del país. En 2027 cae en sábado, el 6 de febrero.</p>
  
<h2>¿Cuándo es Seollal?</h2>
<p>Seollal es el primer día del primer mes lunar. Como el calendario lunar no encaja con el año solar, la fecha cambia cada año, normalmente entre finales de enero y mediados de febrero. En 2027 es el <strong>6 de febrero</strong> y empieza el año de la Cabra de Fuego (丁未). En Corea del Sur es festivo durante tres días: la víspera, el propio día y el día siguiente.</p>

<h2>Cómo se celebra</h2>
<p>El centro de la fiesta es la familia. Mucha gente viaja la víspera a casa de sus padres o abuelos, por eso carreteras y estaciones se llenan por Seollal. Por la mañana suele haber un rito en recuerdo de los antepasados, después se come en familia y se saluda a los mayores. También son habituales los juegos de mesa como el yutnori y las visitas a los familiares.</p>
<table class="t">
<tr><th>Término</th><th>Coreano</th><th>Significado</th></tr>
<tr><td>Charye</td><td>차례</td><td>rito matinal en recuerdo de los antepasados</td></tr>
<tr><td>Sebae</td><td>세배</td><td>reverencia profunda ante los mayores en Año Nuevo</td></tr>
<tr><td>Deokdam</td><td>덕담</td><td>buenos deseos con los que responden los mayores</td></tr>
<tr><td>Sebaetdon</td><td>세뱃돈</td><td>pequeño regalo en dinero, sobre todo para los niños</td></tr>
<tr><td>Tteokguk</td><td>떡국</td><td>sopa con tortas de arroz blancas en rodajas</td></tr>
<tr><td>Hanbok</td><td>한복</td><td>traje tradicional de fiesta, hoy a menudo solo para fotos o celebraciones</td></tr>
<tr><td>Yutnori</td><td>윷놀이</td><td>juego tradicional con cuatro palitos</td></tr>
</table>

<h2>La sopa de Año Nuevo y la edad</h2>
<p>En Seollal no falta el tteokguk. Las tortas de arroz blancas representan un comienzo limpio, y existe el dicho de que con un plato de tteokguk uno cumple un año más. Viene del sistema tradicional coreano de contar la edad, en el que todos sumaban un año en Año Nuevo. Desde junio de 2023, para las leyes y los trámites oficiales se usa en Corea la edad internacional, aunque el dicho se sigue contando.</p>

<h2>Qué se dice en Seollal</h2>
<p>El saludo clásico es <em>Saehae bok mani badeuseyo</em> (새해 복 많이 받으세요), que viene a significar: «que recibas mucha suerte en el nuevo año». Sirve para familia, amigos y compañeros.</p>

<h2>Seollal y Saju: dos comienzos distintos</h2>
<p>La fiesta sigue el calendario lunar. El año del Saju, en cambio, empieza con Ipchun (입춘), el inicio de la primavera, hacia el 4 de febrero. En 2027 Ipchun cae unos dos días antes de Seollal. Quien nació en ese margen puede tener un animal en el horóscopo cotidiano y otro en el Saju. El cálculo está en <a href="/es/guias/calcular-signo-chino">Cómo calcular tu signo chino</a>.</p>

<h2>Sigue leyendo</h2>
<p>La comparación con el Año Nuevo chino está en <a href="/es/guias/ano-nuevo-chino-2027">Año Nuevo chino 2027</a> y el simbolismo del año en <a href="/es/guias/ano-de-la-cabra-de-fuego-2027">El año de la Cabra de Fuego 2027</a>.</p>
""",
   cta=("Tu perfil de los cinco elementos, gratis", "A partir de tu fecha de nacimiento (y, si la conoces, la hora) creamos tu perfil personal según el Saju coreano.", "Crear mi perfil gratis"),
   nav=("/es/guias/", "Todas las guías"),
   note="El Saju es una tradición interpretativa y aquí se ofrece como entretenimiento y orientación personal. No son predicciones seguras ni sustituyen el asesoramiento profesional."),
}
for lang, c in P.items():
    tpl = (ROOT / c["tpl"]).read_text(encoding="utf-8")
    head = tpl[:tpl.index('<div class="wrap">')]
    back = re.search(r'  <a class="back"[^\n]*\n', tpl).group(0)
    tail = tpl[tpl.index("<script>\ntry { var s"):].replace("seo-neujahr-2027", "seo-seollal")
    d, a = html.escape(c["desc"], quote=True), c["alt"]
    def sub(pat, rep, s):
        return re.sub(pat, lambda m: rep, s, flags=re.M)
    head = sub(r'^<title>.*</title>$', f'<title>{html.escape(c["title"])}</title>', head)
    head = sub(r'^<meta name="description".*$', f'<meta name="description" content="{d}">', head)
    head = sub(r'^<link rel="canonical".*$', f'<link rel="canonical" href="{c["url"]}">', head)
    head = re.sub(r'^<link rel="alternate" hreflang="(en|fr)".*\n', '', head, flags=re.M)
    de_u, es_u = (c["url"], a) if lang == "de" else (a, c["url"])
    head = sub(r'^<link rel="alternate" hreflang="de".*$', f'<link rel="alternate" hreflang="de" href="{de_u}">', head)
    head = sub(r'^<link rel="alternate" hreflang="es".*$', f'<link rel="alternate" hreflang="es" href="{es_u}">', head)
    head = sub(r'^<meta property="og:title".*$', f'<meta property="og:title" content="{html.escape(c["short"], quote=True)}">', head)
    head = sub(r'^<meta property="og:description".*$', f'<meta property="og:description" content="{d}">', head)
    head = sub(r'^<meta property="og:url".*$', f'<meta property="og:url" content="{c["url"]}">', head)
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": c["short"], "description": c["desc"], "inLanguage": lang,
          "mainEntityOfPage": c["url"], "author": {"@type": "Organization", "name": "Palja"}, "publisher": {"@type": "Organization", "name": "Palja"}}
    head = sub(r'^<script type="application/ld\+json">.*</script>$', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>', head)
    slug = pathlib.Path(c["out"]).stem
    cta = (f'\n  <div class="cta">\n    <h2>{c["cta"][0]}</h2>\n    <p>{c["cta"][1]}</p>\n'
           f'    <a class="btn" href="{c["home"]}?src=cta-seollal">{c["cta"][2]}</a>\n  </div>\n'
           f'  <nav class="more"><a href="{c["nav"][0]}">{c["nav"][1]}</a></nav>\n  <p class="note">{c["note"]}</p>\n</div>\n')
    (ROOT / c["out"]).write_text(head + '<div class="wrap">\n' + back + "  " + c["body"] + cta + tail, encoding="utf-8")
    # index entry
    ip = ROOT / c["idx"]; it = ip.read_text(encoding="utf-8")
    href = ("/wissen/" if lang == "de" else "/es/guias/") + slug
    if href not in it:
        entry = f'<li><a href="{href}">{c["short"]}</a><span class="d">{c["idxd"]}</span></li>'
        it = it.replace("<ul><li>", "<ul>" + entry + "<li>", 1)
        ip.write_text(it, encoding="utf-8")
    # sitemap
    sp = ROOT / "sitemap.xml"; st = sp.read_text(encoding="utf-8")
    if c["url"] not in st:
        st = st.replace("</urlset>", f'  <url>\n    <loc>{c["url"]}</loc>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n</urlset>')
        sp.write_text(st, encoding="utf-8")
    print("wrote", c["out"])
