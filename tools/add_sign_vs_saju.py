#!/usr/bin/env python3
"""Creates the 'Western sign vs Saju' comparison page with a small client-side tool (DE, ES).
No server calls, no storage: everything is computed in the browser. Run before add_top_cta.py."""
import pathlib, re, json, html
ROOT = pathlib.Path(__file__).resolve().parent.parent / "static_site"

SIGNS = {
 "de": {"cap":"♑ Steinbock","aqu":"♒ Wassermann","pis":"♓ Fische","ari":"♈ Widder","tau":"♉ Stier","gem":"♊ Zwillinge","can":"♋ Krebs","leo":"♌ Löwe","vir":"♍ Jungfrau","lib":"♎ Waage","sco":"♏ Skorpion","sag":"♐ Schütze"},
 "es": {"cap":"♑ Capricornio","aqu":"♒ Acuario","pis":"♓ Piscis","ari":"♈ Aries","tau":"♉ Tauro","gem":"♊ Géminis","can":"♋ Cáncer","leo":"♌ Leo","vir":"♍ Virgo","lib":"♎ Libra","sco":"♏ Escorpio","sag":"♐ Sagitario"}}
ANIMALS = {
 "de": ["Ratte","Ochse","Tiger","Hase","Drache","Schlange","Pferd","Schaf","Affe","Hahn","Hund","Schwein"],
 "es": ["Rata","Buey","Tigre","Conejo","Dragón","Serpiente","Caballo","Cabra","Mono","Gallo","Perro","Cerdo"]}
ELEM = {"de": ["Metall","Wasser","Holz","Feuer","Erde"], "es": ["Metal","Agua","Madera","Fuego","Tierra"]}  # order: Metal, Water, Wood, Fire, Earth
POL = {"de": ["Yang","Yin"], "es": ["yang","yin"]}
# relation of own element to Fire (2027), index in ELEM order
REL = {
 "de": ["Feuer schmilzt Metall: im Kreislauf der Elemente steht das Feuer hier „über“ dem Metall.",
        "Wasser löscht Feuer: im Kreislauf der Elemente steht das Wasser hier „über“ dem Feuer.",
        "Holz nährt das Feuer: im Kreislauf der Elemente speist dein Element das Jahr.",
        "Gleiches Element wie das Jahr: Feuer trifft auf Feuer.",
        "Feuer nährt die Erde: im Kreislauf der Elemente wird dein Element vom Jahr gespeist."],
 "es": ["El fuego funde el metal: en el ciclo de los elementos el fuego queda «por encima» del metal.",
        "El agua apaga el fuego: en el ciclo de los elementos el agua queda «por encima» del fuego.",
        "La madera alimenta el fuego: en el ciclo de los elementos tu elemento alimenta al año.",
        "Mismo elemento que el año: fuego con fuego.",
        "El fuego alimenta la tierra: en el ciclo de los elementos el año alimenta a tu elemento."]}
UI = {
 "de": dict(fmt="{e}-{a}", label="Dein Geburtsdatum", btn="Vergleichen", west="Westliche Astrologie", saju="Koreanisches Saju", west_l="Sternzeichen (nach dem Sonnenstand)", saju_l="Jahr im Saju", sajuyear="Saju-Jahr",
   cusp_w="Grenzfall: An diesem Tag wechselt das Sternzeichen, je nach Jahr und Uhrzeit gilt das vorherige oder das nächste.", cusp_s="Grenzfall: Das Saju-Jahr beginnt mit Lichun um den 4. Februar, der genaue Zeitpunkt ändert sich jährlich. Rund um diese Tage braucht es die Uhrzeit.",
   prev="Dein Saju-Jahr ist noch das Vorjahr, weil Lichun erst um den 4. Februar kommt.", y27="2027 ist das Jahr 丁未, Feuer-Schaf (Feuer, Yin).", relh="Dein Element im Kreislauf mit dem Feuer von 2027", relnote="Das beschreibt nur die Struktur des Elemente-Kreislaufs, keine Vorhersage.",
   more="Mehr als das Jahr zeigt dein ganzes Profil: Monat, Tag und Uhrzeit. Kostenlos und ohne E-Mail.", go="Mein Saju-Profil ansehen", err="Bitte ein gültiges Datum eingeben.", home="/", src="cta-sternzeichen-saju-tool"),
 "es": dict(fmt="{a} de {e}", label="Tu fecha de nacimiento", btn="Comparar", west="Astrología occidental", saju="Saju coreano", west_l="Signo (según la posición del Sol)", saju_l="Año en el Saju", sajuyear="Año Saju",
   cusp_w="Caso límite: ese día cambia el signo; según el año y la hora vale el anterior o el siguiente.", cusp_s="Caso límite: el año del Saju empieza con Ipchun hacia el 4 de febrero y el momento exacto cambia cada año. Alrededor de esos días hace falta la hora.",
   prev="Tu año de Saju sigue siendo el anterior, porque Ipchun llega hacia el 4 de febrero.", y27="2027 es el año 丁未, Cabra de Fuego (fuego, yin).", relh="Tu elemento en el ciclo con el fuego de 2027", relnote="Esto solo describe la estructura del ciclo de elementos, no es una predicción.",
   more="Más que el año, tu perfil completo muestra mes, día y hora. Gratis y sin correo.", go="Ver mi perfil Saju", err="Introduce una fecha válida.", home="/es/", src="cta-sternzeichen-saju-tool")}

P = {
 "de": dict(tpl="wissen/chinesisches-neujahr-2027.html", out="wissen/sternzeichen-vs-saju.html",
   url="https://palja.de/wissen/sternzeichen-vs-saju", idx="wissen/index.html", home="/",
   title="Sternzeichen oder Saju? Dein Geburtsdatum im Vergleich | Palja",
   short="Sternzeichen vs. Saju: dein Geburtsdatum im Vergleich", idxd="Gib dein Geburtsdatum ein und sieh dein Sternzeichen neben deinem koreanischen Saju-Jahr.",
   desc="Westliches Sternzeichen und koreanisches Saju im Vergleich: Gib dein Geburtsdatum ein und sieh, wie beide Systeme dich einordnen. Ohne Anmeldung, nichts wird gespeichert.",
   alt="https://palja.es/guias/signo-zodiacal-vs-saju",
   body="""<h1>Sternzeichen oder Saju? Dein Geburtsdatum im Vergleich</h1>
  <p class="lead">Dein Sternzeichen kennst du wahrscheinlich. Das koreanische Saju liest dasselbe Geburtsdatum ganz anders. Hier siehst du beide Sichtweisen nebeneinander, ohne Wertung.</p>
  @@TOOL@@
<h2>Wie die beiden Systeme dasselbe Datum lesen</h2>
<table class="t">
<tr><th></th><th>Westliche Astrologie</th><th>Koreanisches Saju</th></tr>
<tr><td>Ausgangspunkt</td><td>Wo steht die Sonne bei der Geburt? Daraus ergibt sich das Sternzeichen.</td><td>Jahr, Monat, Tag und Stunde der Geburt, jeweils als Paar aus Himmelsstamm und Erdzweig (die „vier Säulen“).</td></tr>
<tr><td>Grundbausteine</td><td>Zwölf Sternzeichen, dazu je nach Methode Planeten und Häuser.</td><td>Zwölf Tierzeichen, fünf Elemente (Holz, Feuer, Erde, Metall, Wasser) und Yin/Yang in einem 60er-Zyklus.</td></tr>
<tr><td>Jahresbeginn</td><td>Der Tierkreis beginnt mit dem Widder im März.</td><td>Das Saju-Jahr beginnt mit Lichun um den 4. Februar.</td></tr>
<tr><td>Was man braucht</td><td>Das Datum für das Sternzeichen; Uhrzeit und Ort für feinere Angaben wie den Aszendenten.</td><td>Das Datum, möglichst auch die Uhrzeit für die Stundensäule.</td></tr>
</table>

<h2>Warum ein Datum dir zwei Antworten geben kann</h2>
<p>Die Grenzen sind verschieden. Ein Sternzeichen wechselt um den 20. bis 23. eines Monats, und der genaue Tag hängt vom Jahr und von der Uhrzeit ab. Wer zum Beispiel um den 22. Dezember geboren ist, kann je nach Jahr Schütze oder Steinbock sein. Das Saju-Jahr wechselt dagegen erst um den 4. Februar. Wer im Januar geboren ist, gehört im Saju noch zum Vorjahr, im Sternzeichen aber schon zum neuen Zeichen des Monats.</p>

<h2>Welches System stimmt?</h2>
<p>Die Frage ist nicht entscheidbar, denn beide sind eigenständige Traditionen mit eigenen Regeln. Sie stellen verschiedene Fragen an dasselbe Datum. Der Vergleich ist deshalb vor allem ein Weg, die zweite Perspektive kennenzulernen. Beide dienen der Unterhaltung und der persönlichen Orientierung, nicht der Vorhersage.</p>

<h2>Weiterlesen</h2>
<p>Wie das Saju-Jahr entsteht, steht unter <a href="/wissen/chinesisches-tierkreiszeichen-berechnen">Chinesisches Tierkreiszeichen berechnen</a>. Die fünf Elemente erklärt <a href="/wissen/fuenf-elemente-saju">Die fünf Elemente im Saju</a>, das Jahr 2027 <a href="/wissen/jahr-des-feuer-schafs-2027">Jahr des Feuer-Schafs 2027</a>.</p>
""",
   cta=("Dein Fünf-Elemente-Profil, kostenlos", "Aus deinem Geburtsdatum (und, wenn du sie kennst, der Uhrzeit) erstellen wir dein persönliches Profil nach der koreanischen Saju-Lehre.", "Kostenloses Profil erstellen"),
   nav=("/wissen/", "Alle Ratgeber"),
   note="Saju und Astrologie sind traditionelle Deutungslehren und dienen hier der Unterhaltung und als persönliche Orientierung. Es sind keine sicheren Vorhersagen und kein Ersatz für professionelle Beratung."),
 "es": dict(tpl="es/guias/ano-nuevo-chino-2027.html", out="es/guias/signo-zodiacal-vs-saju.html",
   url="https://palja.es/guias/signo-zodiacal-vs-saju", idx="es/guias/index.html", home="/es/",
   title="¿Signo zodiacal o Saju? Tu fecha de nacimiento comparada | Palja",
   short="Signo zodiacal vs. Saju: tu fecha de nacimiento comparada", idxd="Escribe tu fecha de nacimiento y mira tu signo junto a tu año en el Saju coreano.",
   desc="Signo zodiacal y Saju coreano comparados: escribe tu fecha de nacimiento y mira cómo te sitúa cada sistema. Sin registro y sin guardar nada.",
   alt="https://palja.de/wissen/sternzeichen-vs-saju",
   body="""<h1>¿Signo zodiacal o Saju? Tu fecha de nacimiento comparada</h1>
  <p class="lead">Tu signo seguramente lo conoces. El Saju coreano lee la misma fecha de otra manera. Aquí ves las dos miradas una al lado de la otra, sin juzgar.</p>
  @@TOOL@@
<h2>Cómo leen la misma fecha los dos sistemas</h2>
<table class="t">
<tr><th></th><th>Astrología occidental</th><th>Saju coreano</th></tr>
<tr><td>Punto de partida</td><td>Dónde está el Sol al nacer. De ahí sale el signo.</td><td>Año, mes, día y hora de nacimiento, cada uno como pareja de tronco celeste y rama terrestre (los «cuatro pilares»).</td></tr>
<tr><td>Piezas básicas</td><td>Doce signos y, según el método, planetas y casas.</td><td>Doce animales, cinco elementos (madera, fuego, tierra, metal, agua) y yin/yang en un ciclo de 60.</td></tr>
<tr><td>Inicio del año</td><td>El zodiaco empieza con Aries en marzo.</td><td>El año del Saju empieza con Ipchun, hacia el 4 de febrero.</td></tr>
<tr><td>Qué hace falta</td><td>La fecha para el signo; hora y lugar para datos más finos como el ascendente.</td><td>La fecha y, si es posible, la hora para el pilar de la hora.</td></tr>
</table>

<h2>Por qué una fecha puede darte dos respuestas</h2>
<p>Los límites son distintos. Un signo cambia hacia el día 20 a 23 de cada mes, y el día exacto depende del año y de la hora. Quien nació hacia el 22 de diciembre puede ser Sagitario o Capricornio según el año. El año del Saju, en cambio, cambia hacia el 4 de febrero. Quien nació en enero pertenece todavía al año anterior en el Saju, pero ya al signo nuevo del mes.</p>

<h2>¿Cuál de los dos acierta?</h2>
<p>No se puede decidir, porque son tradiciones independientes con sus propias reglas. Hacen preguntas distintas a la misma fecha. La comparación sirve sobre todo para conocer la segunda mirada. Ambas son entretenimiento y orientación personal, no predicción.</p>

<h2>Sigue leyendo</h2>
<p>Cómo se forma el año del Saju está en <a href="/es/guias/calcular-signo-chino">Cómo calcular tu signo chino</a>. Los cinco elementos, en <a href="/es/guias/cinco-elementos-saju">Los cinco elementos del Saju</a>, y el año 2027 en <a href="/es/guias/ano-de-la-cabra-de-fuego-2027">El año de la Cabra de Fuego 2027</a>.</p>
""",
   cta=("Tu perfil de los cinco elementos, gratis", "A partir de tu fecha de nacimiento (y, si la conoces, la hora) creamos tu perfil personal según el Saju coreano.", "Crear mi perfil gratis"),
   nav=("/es/guias/", "Todas las guías"),
   note="El Saju y la astrología son tradiciones interpretativas y aquí se ofrecen como entretenimiento y orientación personal. No son predicciones seguras ni sustituyen el asesoramiento profesional."),
}

TOOL_CSS = """<style>
  .sv{margin:22px 0;padding:18px;background:#F3EEE4;border:1px solid #E4DCCF;border-radius:12px}
  .sv label{display:block;font-size:14px;color:#6B625A;margin-bottom:6px}
  .sv input[type=date]{font:inherit;padding:9px 10px;border:1px solid #cfc5b6;border-radius:8px;background:#fff;color:#211D1A}
  .sv button{font:inherit;margin-left:8px;padding:10px 18px;background:#C1442E;color:#fff;border:0;border-radius:8px;font-weight:600;cursor:pointer}
  .sv .grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:16px}
  @media(max-width:560px){.sv .grid{grid-template-columns:1fr}}
  .sv .card{background:#fff;border:1px solid #E4DCCF;border-radius:10px;padding:12px 14px}
  .sv .card small{display:block;color:#8A8074;font-size:12px;text-transform:uppercase;letter-spacing:.04em}
  .sv .card b{display:block;font-size:20px;margin:2px 0 4px;font-family:'Fraunces',serif}
  .sv .card span{font-size:14px;color:#4a423b}
  .sv .msg{font-size:14px;margin-top:12px;color:#4a423b}
  .sv .err{color:#9C3624}
</style>"""

JS = r"""<script>
(function(){
var L=@@L@@;
var $=function(i){return document.getElementById(i)};
var starts=[[1,20,'aqu'],[2,19,'pis'],[3,21,'ari'],[4,20,'tau'],[5,21,'gem'],[6,21,'can'],[7,23,'leo'],[8,23,'vir'],[9,23,'lib'],[10,23,'sco'],[11,22,'sag'],[12,22,'cap']];
function sign(m,d){var s='cap';for(var i=0;i<starts.length;i++){var a=starts[i];if(m>a[0]||(m==a[0]&&d>=a[1]))s=a[2];}return s;}
function cusp(m,d){for(var i=0;i<starts.length;i++){var a=starts[i];if(m==a[0]&&(d==a[1]||d==a[1]-1))return true;}return false;}
var EL_BY_DIGIT=[0,0,1,1,2,2,3,3,4,4];
function esc(t){var e=document.createElement('div');e.textContent=t;return e.innerHTML;}
function run(){
 var v=$('sv-date').value,out=$('sv-out');
 var m=/^(\d{4})-(\d{2})-(\d{2})$/.exec(v);
 if(!m){out.innerHTML='<p class="msg err">'+L.err+'</p>';return;}
 var y=+m[1],mo=+m[2],d=+m[3];
 var dt=new Date(Date.UTC(y,mo-1,d));
 if(y<1900||y>2100||dt.getUTCMonth()!=mo-1||dt.getUTCDate()!=d){out.innerHTML='<p class="msg err">'+L.err+'</p>';return;}
 var sy=y,early=false;
 if(mo<2||(mo==2&&d<4)){sy=y-1;early=true;}
 var animal=L.animals[((sy-4)%12+12)%12];
 var ei=EL_BY_DIGIT[sy%10];
 var pol=L.pol[sy%2==0?0:1];
 var h='<div class="grid">'
  +'<div class="card"><small>'+L.west+'</small><b>'+esc(L.signs[sign(mo,d)])+'</b><span>'+L.west_l+'</span></div>'
  +'<div class="card"><small>'+L.saju+'</small><b>'+esc(L.fmt.replace('{e}',L.elem[ei]).replace('{a}',animal))+'</b><span>'+L.sajuyear+' '+sy+' · '+esc(L.elem[ei])+', '+esc(pol)+'</span></div></div>';
 if(cusp(mo,d))h+='<p class="msg">'+L.cusp_w+'</p>';
 if(mo==2&&d>=3&&d<=5)h+='<p class="msg">'+L.cusp_s+'</p>';
 else if(early)h+='<p class="msg">'+L.prev+'</p>';
 h+='<p class="msg"><b>'+L.relh+'</b><br>'+L.y27+' '+esc(L.rel[ei])+' <i>'+L.relnote+'</i></p>';
 h+='<p class="msg">'+L.more+' <a class="btn" style="padding:9px 16px;margin-top:6px" href="'+L.home+'?src='+L.src+'">'+L.go+'</a></p>';
 out.innerHTML=h;
}
$('sv-go').addEventListener('click',run);
$('sv-date').addEventListener('keydown',function(e){if(e.key==='Enter')run();});
})();
</script>"""

for lang, c in P.items():
    u = UI[lang]
    L = {"signs": SIGNS[lang], "animals": ANIMALS[lang], "elem": ELEM[lang], "pol": POL[lang], "rel": REL[lang]}
    L.update({k: v for k, v in u.items() if k not in ("label", "btn")})
    tool = (TOOL_CSS + f'\n  <div class="sv"><label for="sv-date">{u["label"]}</label>'
            f'<input type="date" id="sv-date" min="1900-01-01" max="2100-12-31"><button id="sv-go" type="button">{u["btn"]}</button>'
            f'<div id="sv-out" aria-live="polite"></div></div>\n' + JS.replace("@@L@@", json.dumps(L, ensure_ascii=False)))
    body = c["body"].replace("@@TOOL@@", tool)
    tpl = (ROOT / c["tpl"]).read_text(encoding="utf-8")
    head = tpl[:tpl.index('<div class="wrap">')]
    back = re.search(r'  <a class="back"[^\n]*\n', tpl).group(0)
    tail = tpl[tpl.index("<script>\ntry { var s"):].replace("seo-neujahr-2027", "seo-sternzeichen-saju")
    d, a = html.escape(c["desc"], quote=True), c["alt"]
    sub = lambda pat, rep, s: re.sub(pat, lambda m: rep, s, flags=re.M)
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
           f'    <a class="btn" href="{c["home"]}?src=cta-sternzeichen-saju">{c["cta"][2]}</a>\n  </div>\n'
           f'  <nav class="more"><a href="{c["nav"][0]}">{c["nav"][1]}</a></nav>\n  <p class="note">{c["note"]}</p>\n</div>\n')
    (ROOT / c["out"]).write_text(head + '<div class="wrap">\n' + back + "  " + body + cta + tail, encoding="utf-8")
    ip = ROOT / c["idx"]; it = ip.read_text(encoding="utf-8")
    href = ("/wissen/" if lang == "de" else "/es/guias/") + slug
    if href not in it:
        it = it.replace("<ul><li>", f'<ul><li><a href="{href}">{c["short"]}</a><span class="d">{c["idxd"]}</span></li><li>', 1)
        ip.write_text(it, encoding="utf-8")
    sp = ROOT / "sitemap.xml"; st = sp.read_text(encoding="utf-8")
    if c["url"] not in st:
        st = st.replace("</urlset>", f'  <url>\n    <loc>{c["url"]}</loc>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n</urlset>')
        sp.write_text(st, encoding="utf-8")
    print("wrote", c["out"])
