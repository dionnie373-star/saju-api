"""ES/FR 띠별 2027 SEO 페이지 12개씩 생성 (독일어 build_zodiac_pages.py 의 번역판).

static_site/es/guias/<animal>-2027-horoscopo-coreano.html
static_site/fr/guides/<animal>-2027-horoscope-coreen.html
각 언어의 '불의 양' 가이드 페이지를 머리말/꼬리 템플릿으로 재사용한다(noindex 파일럿 메타 포함).
"""
import html
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "static_site")

STEM_IDX = {0: 4, 1: 4, 2: 0, 3: 0, 4: 2, 5: 2, 6: 3, 7: 3, 8: 1, 9: 1}  # -> element key index below
EL_KEYS = ["water", "earth", "wood", "fire", "metal"]
# (slug-key, 지지 인덱스, 한자, 원소키, 음양(yang=True))
ANIMALS = [
    ("rat", "子", "water", True), ("ox", "丑", "earth", False), ("tiger", "寅", "wood", True),
    ("rabbit", "卯", "wood", False), ("dragon", "辰", "earth", True), ("snake", "巳", "fire", False),
    ("horse", "午", "fire", True), ("goat", "未", "earth", False), ("monkey", "申", "metal", True),
    ("rooster", "酉", "metal", False), ("dog", "戌", "earth", True), ("pig", "亥", "water", False),
]
# 관계 종류 (idx -> kind)
KIND = {0: "hai", 1: "chong", 2: "none_a", 3: "sanhe", 4: "none_b", 5: "fangge", 6: "liuhe",
        7: "self", 8: "none_c", 9: "none_c", 10: "xing", 11: "sanhe"}

L = {
 "es": {
  "lang": "es", "dir": "es/guias", "suffix": "2027-horoscopo-coreano", "home": "/es/", "idx": "/es/guias/",
  "sheep_slug": "ano-de-la-cabra-de-fuego-2027", "tmpl": "ano-de-la-cabra-de-fuego-2027.html",
  "host": "https://palja.es/guias/", "back": "← Todas las guías", "all": "Todas las guías", "others": "Otros signos",
  "names": ["Rata", "Buey", "Tigre", "Conejo", "Dragón", "Serpiente", "Caballo", "Cabra", "Mono", "Gallo", "Perro", "Cerdo"],
  "art": ["La", "El", "El", "El", "El", "La", "El", "La", "El", "El", "El", "El"],
  "el": {"water": "Agua", "earth": "Tierra", "wood": "Madera", "fire": "Fuego", "metal": "Metal"},
  "pol": {True: "Yang", False: "Yin"},
  "kw": ["inteligencia, adaptabilidad y espíritu de inicio", "constancia, fiabilidad y paciencia", "valentía, iniciativa e independencia",
         "sensibilidad, armonía y diplomacia", "carisma, voluntad creadora y amplitud", "profundidad, observación y concentración",
         "movimiento, deseo de libertad y entusiasmo", "dulzura, creatividad y compasión", "ingenio, agilidad y humor",
         "precisión, presencia y sentido del orden", "lealtad, sentido de la justicia y protección", "generosidad, capacidad de disfrutar y apertura"],
  "title": "{n} 2027: horóscopo coreano en el año de la Cabra de Fuego",
  "desc": "¿Qué significa el año de la Cabra de Fuego 2027 (丁未) para el signo {n}? Simbología del Saju, relación con la Cabra, años de nacimiento y elementos, como interpretación tradicional sin garantías.",
  "h1": "{n} en el año de la Cabra de Fuego 2027",
  "lead": "El año 2027 es en el Saju coreano el año 丁未, la Cabra de Fuego. Cómo encaja tu signo, {n} ({h}), depende de su elemento, de su relación con la Cabra y de tu perfil personal. Esta guía explica la simbología sin hacer predicciones.",
  "h_sign": "El signo {n} en el Saju",
  "p_sign": "{A} {n} (<strong>{h}</strong>) pertenece en el Saju al elemento <strong>{e}</strong> y es <strong>{p}</strong>. Tradicionalmente se asocian a él palabras clave como {kw}. Son símbolos, no rasgos fijos: cómo se muestran en ti depende de todo tu perfil y de tu vida.",
  "h_rel": "{A} {n} y la Cabra: {t}",
  "h_flow": "Flujo de elementos en 2027",
  "p_year": "2027 se compone de <strong>Fuego Yin (丁)</strong> y la <strong>Cabra (未, Tierra)</strong>. Más información: <a href=\"/es/guias/{sheep}\">El año de la Cabra de Fuego 2027 en el Saju</a>.",
  "h_births": "Años de nacimiento del signo {n}",
  "p_births": "El año del Saju empieza hacia el 4 de febrero (Ipchun). Quien nació en enero o a principios de febrero suele pertenecer aún al signo del año anterior. El elemento del año (tronco celeste) se deduce de la última cifra.",
  "th": "<th>Año de nacimiento</th><th>Elemento y signo</th>",
  "fmt": "{n} de {e}", "elem_first": True,
  "p_after": "El elemento de tu año de nacimiento es solo uno de los cuatro pilares. El elemento del día suele ser más revelador en el Saju y no se puede deducir del año.",
  "h_you": "¿Qué significa esto para ti?",
  "p_you": "La simbología invita a hacerte preguntas, por ejemplo: ¿dónde puedo bajar el ritmo en 2027 y dónde puedo ponerme en marcha? Cómo se encuentran los elementos de todo tu perfil con la Cabra de Fuego lo muestra tu perspectiva personal.",
  "cta_h": "Tu perspectiva gratuita para 2027",
  "cta_p": "A partir de tu fecha de nacimiento (y, si la conoces, la hora) calculamos tus elementos y mostramos cómo se encuentran con el año de la Cabra de Fuego, sin correo.",
  "cta_b": "Ver mi perspectiva",
  "note": "El Saju es un arte de interpretación tradicional y se ofrece aquí para el entretenimiento y la orientación personal, sin garantías. No contiene predicciones seguras ni sustituye el asesoramiento profesional.",
  "rel": {
   "hai": ("Fricción (子未, Hai)", "{n} y Cabra forman el «par de daño» (<em>Hai</em>): no una gran oposición, sino una fricción suave, un malentendido aquí, un ritmo distinto allá. La tradición lo lee como una invitación a aclarar los acuerdos en 2027."),
   "chong": ("Oposición (丑未, Chong) y fricción (丑戌未)", "Buey y Cabra se sitúan justo enfrente en el zodiaco (<em>Chong</em>) y con el Perro forman además una constelación de «castigo» (<em>Xing</em>). Tradicionalmente se lee en ello movimiento, cambio y a veces tensión. No es una constelación «mala», sino una en movimiento."),
   "none_a": ("Sin relación clásica especial", "Tigre y Cabra no están en ninguna de las cuatro relaciones clásicas (armonía, oposición, trío, fricción). La tradición mira entonces menos el signo y más tu elemento personal y tus demás pilares. Por eso merece la pena ver tu propio perfil."),
   "none_b": ("Sin relación clásica especial", "Dragón y Cabra no están en ninguna de las cuatro relaciones clásicas. Ambos pertenecen a la Tierra, lo que la tradición describe como «sintonía de fondo»: mucho en común y poca tensión por contraste. Cómo se muestra en ti depende de tu perfil."),
   "none_c": ("Sin relación clásica especial", "{n} y Cabra no están en ninguna de las cuatro relaciones clásicas. En el ciclo de los elementos la Tierra (Cabra) nutre al Metal ({n}): una imagen de apoyo que la tradición entiende solo como idea para reflexionar."),
   "sanhe": ("Trío de Madera (亥卯未)", "Conejo, Cerdo y Cabra forman el «trío» (<em>Sanhe</em>), vinculado en el Saju al elemento Madera: crecimiento y comienzo. Se considera una constelación que une y sostiene."),
   "fangge": ("Grupo del Sur, Fuego (巳午未)", "Serpiente, Caballo y Cabra forman el «grupo del Sur» (<em>Fangge</em>), asociado al Fuego y al verano. En 2027 tu signo está así en grupo con la Cabra del año, lo que la tradición lee como refuerzo del tema del Fuego."),
   "liuhe": ("Armonía (午未, Liuhe)", "Caballo y Cabra forman una de las «Seis Armonías». En la tradición se considera una unión amable y de apoyo. Además ambos pertenecen al grupo del Sur (巳午未), asociado al Fuego."),
   "self": ("Tu propio año del signo", "2027 es el año de tu propio signo. La tradición no ve en ello un año «malo», sino un año en el que el propio signo queda especialmente en primer plano: una invitación a detenerse, hacer balance y decidir con conciencia."),
   "xing": ("Fricción (丑戌未)", "Perro, Buey y Cabra forman juntos una constelación de «castigo» (<em>Xing</em>). Más que castigo se entiende como fricción: algo que no encaja de inmediato y pide aclaración. La tradición lo ve como invitación a ordenar las cosas con más conciencia."),
  },
  "flow": {
   "water": "El Agua se encuentra en 2027 con Fuego y Tierra. En el ciclo de los elementos la Tierra «controla» el Agua y el Agua «apaga» el Fuego: una imagen de fuerzas opuestas que tradicionalmente invita a dosificar con conciencia el ritmo y la fuerza.",
   "earth": "La Tierra se encuentra en 2027 con Fuego y Tierra. En el ciclo de los elementos el Fuego «nutre» la Tierra: una imagen de viento a favor por calidez y sintonía, que la tradición entiende como estímulo para cuidar las estructuras existentes.",
   "wood": "La Madera se encuentra en 2027 con Fuego y Tierra. La Madera «nutre» el Fuego, pero también puede «echar raíces» en la Tierra: una imagen de mucho impulso que conviene dirigir con conciencia.",
   "fire": "El Fuego se encuentra en 2027 con Fuego y Tierra. El Fuego «nutre» la Tierra: una imagen de mucha energía que encuentra apoyo. La tradición recuerda planificar también fases de descanso.",
   "metal": "El Metal se encuentra en 2027 con Fuego y Tierra. El Fuego «funde» el Metal y la Tierra lo «nutre»: una imagen de moldeado y apoyo a la vez, que invita a pensar en claridad y suavidad.",
  },
  "index_h": "Los doce signos en 2027",
  "index_d": "{n} ({h}) en el año de la Cabra de Fuego: simbología, relación con la Cabra y años de nacimiento.",
  "index_t": "{n} 2027: horóscopo coreano",
 },
 "fr": {
  "lang": "fr", "dir": "fr/guides", "suffix": "2027-horoscope-coreen", "home": "/fr/", "idx": "/fr/guides/",
  "sheep_slug": "annee-de-la-chevre-de-feu-2027", "tmpl": "annee-de-la-chevre-de-feu-2027.html",
  "host": "https://palja.fr/guides/", "back": "← Tous les guides", "all": "Tous les guides", "others": "Autres signes",
  "names": ["Rat", "Bœuf", "Tigre", "Lapin", "Dragon", "Serpent", "Cheval", "Chèvre", "Singe", "Coq", "Chien", "Cochon"],
  "art": ["Le", "Le", "Le", "Le", "Le", "Le", "Le", "La", "Le", "Le", "Le", "Le"],
  "el": {"water": "Eau", "earth": "Terre", "wood": "Bois", "fire": "Feu", "metal": "Métal"},
  "pol": {True: "Yang", False: "Yin"},
  "kw": ["intelligence, adaptabilité et esprit d'initiative", "constance, fiabilité et patience", "courage, initiative et indépendance",
         "sensibilité, harmonie et diplomatie", "rayonnement, volonté créatrice et ampleur", "profondeur, sens de l'observation et concentration",
         "mouvement, désir de liberté et enthousiasme", "douceur, créativité et compassion", "ingéniosité, agilité et humour",
         "précision, présence et sens de l'ordre", "loyauté, sens de la justice et protection", "générosité, sens du plaisir et ouverture"],
  "title": "{n} 2027 : horoscope coréen en l'année de la Chèvre de feu",
  "desc": "Que signifie l'année de la Chèvre de feu 2027 (丁未) pour le signe {n} ? Symbolique du Saju, relation avec la Chèvre, années de naissance et éléments, comme lecture traditionnelle sans garantie.",
  "h1": "{art} {n} dans l'année de la Chèvre de feu 2027",
  "lead": "L'année 2027 est, dans le Saju coréen, l'année 丁未, la Chèvre de feu. La place de votre signe, {art_l} {n} ({h}), dépend de son élément, de sa relation avec la Chèvre et de votre profil personnel. Ce guide explique la symbolique sans faire de prédictions.",
  "h_sign": "Le signe {n} dans le Saju",
  "p_sign": "{A} {n} (<strong>{h}</strong>) appartient dans le Saju à l'élément <strong>{e}</strong> et est <strong>{p}</strong>. Traditionnellement, on lui associe des mots-clés comme {kw}. Ce sont des symboles, pas des traits figés : la façon dont ils se manifestent chez vous dépend de tout votre profil et de votre vie.",
  "h_rel": "{A} {n} et la Chèvre : {t}",
  "h_flow": "Flux des éléments en 2027",
  "p_year": "2027 se compose de <strong>Feu Yin (丁)</strong> et de la <strong>Chèvre (未, Terre)</strong>. Pour aller plus loin : <a href=\"/fr/guides/{sheep}\">L'année de la Chèvre de feu 2027 dans le Saju</a>.",
  "h_births": "Années de naissance du signe {n}",
  "p_births": "L'année du Saju commence vers le 4 février (Ipchun). Une personne née en janvier ou début février appartient en général encore au signe de l'année précédente. L'élément de l'année (tronc céleste) se déduit du dernier chiffre.",
  "th": "<th>Année de naissance</th><th>Élément et signe</th>",
  "fmt": "{n} de {e}", "elem_first": False,
  "p_after": "L'élément de votre année de naissance n'est que l'un des quatre piliers. L'élément du jour est souvent plus parlant dans le Saju et ne se déduit pas de l'année.",
  "h_you": "Qu'est-ce que cela signifie pour vous ?",
  "p_you": "La symbolique invite à se poser des questions, par exemple : où puis-je ralentir en 2027, et où puis-je me lancer ? La façon dont les éléments de tout votre profil rencontrent la Chèvre de feu, votre aperçu personnel la montre.",
  "cta_h": "Votre aperçu gratuit de 2027",
  "cta_p": "À partir de votre date de naissance (et, si vous la connaissez, de l'heure), nous calculons vos éléments et montrons comment ils rencontrent l'année de la Chèvre de feu, sans e-mail.",
  "cta_b": "Voir mon aperçu",
  "note": "Le Saju est un art d'interprétation traditionnel, proposé ici pour le divertissement et l'orientation personnelle, sans garantie. Il ne s'agit pas de prédictions certaines ni d'un substitut à un conseil professionnel.",
  "rel": {
   "hai": ("Friction (子未, Hai)", "Le Rat et la Chèvre forment la « paire de tort » (<em>Hai</em>) : pas une grande opposition, plutôt une friction légère, un malentendu ici, un rythme différent là. La tradition y lit une invitation à clarifier les accords en 2027."),
   "chong": ("Opposition (丑未, Chong) et friction (丑戌未)", "Le Bœuf et la Chèvre se font face dans le zodiaque (<em>Chong</em>) et forment en plus, avec le Chien, une constellation de « punition » (<em>Xing</em>). Traditionnellement, on y lit du mouvement, du changement, parfois de la tension. Ce n'est pas une constellation « mauvaise », mais une constellation en mouvement."),
   "none_a": ("Pas de relation classique particulière", "Le Tigre et la Chèvre ne figurent dans aucune des quatre relations classiques (harmonie, opposition, trio, friction). La tradition regarde alors moins le signe que votre élément personnel et vos autres piliers. C'est pourquoi votre propre profil vaut le coup d'œil."),
   "none_b": ("Pas de relation classique particulière", "Le Dragon et la Chèvre ne figurent dans aucune des quatre relations classiques. Tous deux relèvent de la Terre, ce que la tradition décrit comme une « communauté de fond » : beaucoup en commun, peu de tension par contraste. Ce que cela donne chez vous dépend de votre profil."),
   "none_c": ("Pas de relation classique particulière", "Le {n} et la Chèvre ne figurent dans aucune des quatre relations classiques. Dans le cycle des éléments, la Terre (Chèvre) nourrit le Métal ({n}) : une image de soutien que la tradition ne comprend que comme piste de réflexion."),
   "sanhe": ("Trio de Bois (亥卯未)", "Le Lapin, le Cochon et la Chèvre forment le « trio » (<em>Sanhe</em>), associé dans le Saju à l'élément Bois : croissance et commencement. Il est considéré comme une constellation qui relie et soutient."),
   "fangge": ("Groupe du Sud, Feu (巳午未)", "Le Serpent, le Cheval et la Chèvre forment le « groupe du Sud » (<em>Fangge</em>), associé au Feu et à l'été. En 2027, votre signe se trouve ainsi dans le même groupe que la Chèvre de l'année, ce que la tradition lit comme un renforcement du thème du Feu."),
   "liuhe": ("Harmonie (午未, Liuhe)", "Le Cheval et la Chèvre forment l'une des « Six Harmonies ». La tradition la décrit comme une union amicale et soutenante. De plus, tous deux appartiennent au groupe du Sud (巳午未), associé au Feu."),
   "self": ("Votre propre année de signe", "2027 est l'année de votre propre signe. La tradition n'y voit pas une « mauvaise » année, mais une année où le signe est particulièrement au premier plan : une invitation à s'arrêter, à faire le point et à décider en conscience."),
   "xing": ("Friction (丑戌未)", "Le Chien, le Bœuf et la Chèvre forment ensemble une constellation de « punition » (<em>Xing</em>). Il s'agit moins d'une punition que d'une friction : quelque chose qui ne s'emboîte pas tout de suite et demande à être clarifié. La tradition y voit une invitation à ordonner les choses plus consciemment."),
  },
  "flow": {
   "water": "L'Eau rencontre en 2027 le Feu et la Terre. Dans le cycle des éléments, la Terre « contrôle » l'Eau et l'Eau « éteint » le Feu : une image de forces contraires qui invite traditionnellement à doser consciemment le rythme et la force.",
   "earth": "La Terre rencontre en 2027 le Feu et la Terre. Dans le cycle des éléments, le Feu « nourrit » la Terre : une image de vent favorable par la chaleur et l'harmonie, que la tradition comprend comme un encouragement à entretenir les structures existantes.",
   "wood": "Le Bois rencontre en 2027 le Feu et la Terre. Le Bois « nourrit » le Feu, mais peut aussi « s'enraciner » dans la Terre : une image de beaucoup d'élan qu'on peut canaliser consciemment.",
   "fire": "Le Feu rencontre en 2027 le Feu et la Terre. Le Feu « nourrit » la Terre : une image de beaucoup d'énergie qui trouve un appui. La tradition rappelle de prévoir aussi des temps de repos.",
   "metal": "Le Métal rencontre en 2027 le Feu et la Terre. Le Feu « fait fondre » le Métal et la Terre le « nourrit » : une image de façonnage et de soutien à la fois, qui invite à réfléchir à la clarté et à la douceur.",
  },
  "index_h": "Les douze signes en 2027",
  "index_d": "{n} ({h}) dans l'année de la Chèvre de feu : symbolique, relation avec la Chèvre et années de naissance.",
  "index_t": "{n} 2027 : horoscope coréen",
 },
}

ART_L = {  # "le Rat" / "la Chèvre" (FR lead)
    "fr": ["le", "le", "le", "le", "le", "le", "le", "la", "le", "le", "le", "le"],
}


def slug_of(lang, i):
    base = ["rata", "buey", "tigre", "conejo", "dragon", "serpiente", "caballo", "cabra", "mono", "gallo", "perro", "cerdo"] if lang == "es" \
        else ["rat", "boeuf", "tigre", "lapin", "dragon", "serpent", "cheval", "chevre", "singe", "coq", "chien", "cochon"]
    return f"{base[i]}-{L[lang]['suffix']}"


def births(i):
    return [y for y in range(1948, 2021) if (y - 4) % 12 == i]


def stem_el(y):
    return EL_KEYS[STEM_IDX[y % 10]]


def build_page(lang, head, tail, i):
    c = L[lang]
    n = c["names"][i]
    key, h, el, yang = ANIMALS[i]
    A = c["art"][i]
    kind = KIND[i]
    rt, rp = c["rel"][kind]
    rp = rp.replace("{n}", n)
    slug = slug_of(lang, i)
    title = c["title"].format(n=n)
    desc = c["desc"].format(n=n)
    rows = ""
    for y in births(i):
        e = c["el"][stem_el(y)]
        label = c["fmt"].format(n=n, e=e) if lang == "es" else f"{n} de {e}" if e[0] not in "AEIOUÉ" else f"{n} d'{e}"
        rows += f"<tr><td>{y}</td><td>{label}</td></tr>"
    others = " · ".join(
        f'<a href="{c["idx"]}{slug_of(lang, j)}">{c["names"][j]}</a>' for j in range(12) if j != i)
    art_l = ART_L.get("fr", [""] * 12)[i] if lang == "fr" else ""
    h1 = c["h1"].format(n=n, art=A, art_l=art_l)
    if lang == "fr":
        h1 = f"{A} {n} dans l'année de la Chèvre de feu 2027"
    body = f"""<div class="wrap">
  <a class="back" href="{c['idx']}">{c['back']}</a>
  <h1>{h1}</h1>
  <p class="lead">{c['lead'].format(n=n, h=h, art_l=art_l)}</p>

<h2>{c['h_sign'].format(n=n)}</h2>
<p>{c['p_sign'].format(A=A, n=n, h=h, e=c['el'][el], p=c['pol'][yang], kw=c['kw'][i])}</p>

<h2>{(c['h_rel'].format(A=A, n=n, t=rt) if kind != 'self' else (A + ' ' + n + (' en 2027 : ' if lang == 'fr' else ' en 2027: ') + rt))}</h2>
<p>{rp}</p>

<h2>{c['h_flow']}</h2>
<p>{c['flow'][el]}</p>
<p>{c['p_year'].format(sheep=c['sheep_slug'])}</p>

<h2>{c['h_births'].format(n=n)}</h2>
<p>{c['p_births']}</p>
<table class="t"><tr>{c['th']}</tr>{rows}</table>
<p>{c['p_after']}</p>

<h2>{c['h_you']}</h2>
<p>{c['p_you']}</p>

  <div class="cta">
    <h2>{c['cta_h']}</h2>
    <p>{c['cta_p']}</p>
    <a class="btn" href="{c['home']}?src=cta-{key}-2027-{lang}">{c['cta_b']}</a>
  </div>
  <nav class="more"><strong>{c['others']} :</strong> {others}<br><a href="{c['idx']}">{c['all']}</a></nav>
  <p class="note">{c['note']}</p>
</div>
"""
    t = html.escape(title, quote=True)
    d = html.escape(desc, quote=True)
    hd = head
    hd = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)} | Palja</title>", hd, flags=re.S)
    hd = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{d}">', hd)
    hd = re.sub(r'<link rel="alternate" hreflang="[a-z]+" href="[^"]*">\n', "", hd)
    hd = hd.replace(c["host"] + c["sheep_slug"], c["host"] + slug)
    hd = re.sub(r'<meta property="og:title" content=".*?">', f'<meta property="og:title" content="{t}">', hd)
    hd = re.sub(r'<meta property="og:description" content=".*?">', f'<meta property="og:description" content="{d}">', hd)
    hd = re.sub(r'"headline": ".*?", "description": ".*?",', lambda m: f'"headline": "{title}", "description": "{desc}",', hd)
    tl = re.sub(r'var s = "seo-[a-z-]+";', f'var s = "seo-{lang}-{key}-2027";', tail)
    return hd + body + tl


def main():
    for lang in ("es", "fr"):
        c = L[lang]
        d = os.path.join(SITE, *c["dir"].split("/"))
        src = open(os.path.join(d, c["tmpl"]), encoding="utf-8").read()
        k = src.index('<div class="wrap">')
        head = src[:k]
        j = src.index("</div>\n<script>")
        tail = src[j + len("</div>\n"):]
        for i in range(12):
            with open(os.path.join(d, slug_of(lang, i) + ".html"), "w", encoding="utf-8") as f:
                f.write(build_page(lang, head, tail, i))
        idxp = os.path.join(d, "index.html")
        h = open(idxp, encoding="utf-8").read()
        if "zodiac2027" not in h:
            items = "".join(
                f'<li><a href="{c["idx"]}{slug_of(lang, i)}">{c["index_t"].format(n=c["names"][i])}</a>'
                f'<span class="d">{c["index_d"].format(n=c["names"][i], h=ANIMALS[i][1])}</span></li>'
                for i in range(12))
            block = f'<h2 id="zodiac2027">{c["index_h"]}</h2><ul>{items}</ul>\n'
            h = h.replace("</div><script", block + "</div><script", 1)
            open(idxp, "w", encoding="utf-8").write(h)
    print("ok")


if __name__ == "__main__":
    main()
