#!/usr/bin/env python3
# NOTE: post-processing step. build_guides.py / build_zodiac_pages*.py regenerate pages WITHOUT this content; re-run this afterwards (idempotent).
"""Adds unique content to thin ES/FR/EN guide pages and per-animal Steckbrief to ES/FR zodiac pages.
Idempotent (marker). Run after tools/build_guides.py / build_zodiac_pages_i18n.py."""
import pathlib

ROOT = pathlib.Path("/home/claude/saju-api/static_site")
MARK = "<!--enrich-i18n-2026-12-28-->"
CTA = '<div class="cta">'

# ---------------------------------------------------------------- language config
CFG = {
    "es": dict(dir="es/guias", base="/es/guias/", ci="/es/guias/",
               pages=dict(newyear="ano-nuevo-chino-2027", sheep="ano-de-la-cabra-de-fuego-2027",
                          calc="calcular-signo-chino", ddi="zodiaco-coreano-ddi", bazi="saju-y-bazi-diferencias",
                          pillars="cuatro-pilares-saju", elements="cinco-elementos-saju",
                          gapja="ciclo-de-60-anos-gapja-hwangap", horoscope="horoscopo-chino-2027")),
    "fr": dict(dir="fr/guides", base="/fr/guides/", ci="/fr/guides/",
               pages=dict(newyear="nouvel-an-chinois-2027", sheep="annee-de-la-chevre-de-feu-2027",
                          calc="calculer-signe-chinois", ddi="zodiaque-coreen-ddi", bazi="saju-et-bazi-difference",
                          pillars="quatre-piliers-saju", elements="cinq-elements-saju",
                          gapja="cycle-de-60-ans-gapja-hwangap", horoscope="horoscope-chinois-2027")),
    "en": dict(dir="en/guides", base="/en/guides/", ci="/en/guides/",
               pages=dict(newyear="chinese-new-year-2027", sheep="year-of-the-fire-sheep-2027",
                          calc="calculate-chinese-zodiac", ddi="korean-zodiac-ddi", bazi="saju-vs-bazi",
                          pillars="four-pillars-saju", elements="five-elements-saju",
                          gapja="sixty-year-cycle-gapja-hwangap", horoscope="chinese-zodiac-2027")),
}


def L(lang, key):
    return CFG[lang]["base"] + CFG[lang]["pages"][key]


def put(path, html):
    t = path.read_text(encoding="utf-8")
    if MARK in t:
        print("skip", path.name)
        return
    assert t.count(CTA) == 1, path
    t = t.replace(CTA, MARK + "\n" + html + "\n" + CTA)
    path.write_text(t, encoding="utf-8")
    print("ok", path.relative_to(ROOT))


# ================================================================ ES
def es():
    c = CFG["es"]
    d = ROOT / c["dir"]
    p = c["pages"]
    put(d / (p["newyear"] + ".html"), f"""
<h2>Fechas del Año Nuevo lunar, de 2025 a 2028</h2>
<p>El Año Nuevo lunar se desplaza porque el calendario lunar no coincide exactamente con el año solar. Puede caer entre el 21 de enero y el 20 de febrero. Resumen de los próximos años:</p>
<table class="t">
<tr><th>Año</th><th>Año Nuevo lunar</th><th>Animal y elemento</th></tr>
<tr><td>2025</td><td>29 de enero</td><td>Serpiente (Madera)</td></tr>
<tr><td>2026</td><td>17 de febrero</td><td>Caballo (Fuego)</td></tr>
<tr><td>2027</td><td><strong>6 de febrero</strong></td><td><strong>Cabra (Fuego)</strong></td></tr>
<tr><td>2028</td><td>26 de enero</td><td>Mono (Tierra)</td></tr>
</table>
<p>En 2026 el año empieza relativamente tarde y en 2027 algo más de diez días antes. Si quedas con alguien para las fiestas, no des por hecho la fecha del año anterior.</p>

<h2>Cómo transcurren las fiestas</h2>
<p>Tradicionalmente la celebración dura 15 días y termina con la Fiesta de los Faroles, el decimoquinto día del primer mes lunar. En 2027 es el <strong>20 de febrero</strong>. Estas son las estaciones típicas:</p>
<ul>
<li><strong>Víspera:</strong> cena en familia, a menudo con platos que simbolizan suerte, como pescado o dumplings. Tanto en China como en Corea es el día del regreso a casa.</li>
<li><strong>Día de Año Nuevo:</strong> visitas a los familiares mayores, felicitaciones y pequeños regalos en sobres rojos.</li>
<li><strong>Días siguientes:</strong> visitas a amigos y conocidos, templos y fiestas callejeras.</li>
<li><strong>Fiesta de los Faroles:</strong> faroles, bolas de arroz glutinoso (<em>tangyuan</em>) y cierre de las fiestas.</li>
</ul>
<p>La limpieza a fondo de la casa se hace tradicionalmente <em>antes</em> de la fiesta. Después, dice la costumbre, conviene no barrer demasiado para no «sacar la suerte» de casa. Son costumbres, no reglas.</p>

<h2>Seollal en Corea: misma fecha, costumbres propias</h2>
<p>El Seollal coreano también cae en 2027 el 6 de febrero. Suele celebrarse durante tres días alrededor del Año Nuevo. En lugar de sobres rojos, los niños reciben el <em>Sebaetdon</em> (세뱃돈) después de hacer la reverencia <em>Sebae</em>. Muchas familias visten el <em>hanbok</em> tradicional y juegan al <em>Yut</em> (윷놀이).</p>
<p>Antes uno cumplía un año más en el Seollal, porque en Corea todos «sumaban» edad el mismo día. Desde junio de 2023 rige oficialmente la edad internacional, aunque en la vida diaria todavía se oye el sistema antiguo.</p>

<h2>Preguntas frecuentes</h2>
<h3>¿Qué animal es 2027?</h3>
<p>La Cabra, concretamente la Cabra de Fuego (丁未). En español también se lee Oveja o Carnero; el signo (羊) es el mismo.</p>
<h3>¿Cuándo termina el año del Caballo?</h3>
<p>El año del Caballo 2026 termina con el Año Nuevo lunar, el 6 de febrero de 2027. En el Saju termina con Lichun, unos dos días antes.</p>
<h3>¿Cuenta para mi signo el Año Nuevo lunar o Lichun?</h3>
<p>En los horóscopos cotidianos suele contar el Año Nuevo lunar; en el Saju, Lichun. Solo quien nació entre ambas fechas tiene dos respuestas. El cálculo está en <a href="{L('es','calc')}">Cómo calcular tu signo del zodiaco chino</a>.</p>
""")

    put(d / (p["sheep"] + ".html"), f"""
<h2>Los signos 丁 y 未 por separado</h2>
<table class="t">
<tr><th></th><th>丁 (Ding), tronco celeste</th><th>未 (Wei), rama terrestre</th></tr>
<tr><td>Papel</td><td>Signo superior: la «fuerza» del año</td><td>Signo inferior: el animal y la estación</td></tr>
<tr><td>Elemento</td><td>Fuego</td><td>Tierra</td></tr>
<tr><td>Polaridad</td><td>Yin</td><td>Yin</td></tr>
<tr><td>Imagen</td><td>Vela, brasa, lámpara</td><td>Tierra seca de finales del verano</td></tr>
<tr><td>En coreano</td><td>Jeong (정)</td><td>Mi (미), juntos <em>Jeongmi-nyeon</em> (정미년)</td></tr>
</table>
<p>Ambos signos son Yin, por eso en el lenguaje simbólico el año se describe como más bien tranquilo y orientado hacia dentro. En el Saju la Madera alimenta al Fuego y el Fuego alimenta a la Tierra: Fuego y Tierra están en una relación de «generación», una de las combinaciones más amables.</p>

<h2>La Cabra en el ciclo de 60 años</h2>
<p>Doce animales y diez troncos celestes forman un ciclo de 60 años, el ciclo Gapja. Una Cabra de Fuego solo se repite cada 60 años: la última fue en 1967 y la próxima será en 2087. Los otros años de Cabra de esta serie son Cabra de Madera (2015), de Agua (2003), de Metal (1991) y de Tierra (1979). Quien nació en 1967 cumple en 2027 sus 60 años bajo el mismo signo; en Corea es el <em>Hwangap</em> (환갑), una celebración especial. Más información en <a href="{L('es','gapja')}">Gapja y Hwangap</a>.</p>

<h2>La Cabra a lo largo del año</h2>
<p>El signo 未 corresponde al sexto mes lunar, en pleno verano, y marca en la doctrina el paso hacia el otoño. Su hora doble va de las 13 a las 15 h. Estas asociaciones (estación, hora del día, dirección sur-suroeste) sirven en el Saju como apoyo de memoria para la imagen del signo: calor en su punto máximo, justo antes de que empiece a ceder.</p>

<h2>¿Cómo se lee un año animal en el Saju?</h2>
<p>Un año nunca lleva un animal «solo». Lo decisivo es siempre cómo se relaciona el signo del año con los signos de tu fecha de nacimiento. Dos personas con el mismo animal pueden leer un año muy distinto si sus elementos son diferentes. La imagen del año es solo el marco; la parte personal sale de tu propio perfil, que puedes calcular gratis.</p>
""")

    put(d / (p["calc"] + ".html"), f"""
<h2>El cálculo paso a paso</h2>
<ol>
<li>Comprueba si naciste <em>antes</em> de la fecha de Año Nuevo de tu año de nacimiento. Si es así, usa el año anterior.</li>
<li>Resta <strong>4</strong> al año.</li>
<li>Divide el resultado entre 12. El <strong>resto</strong> indica el animal.</li>
</ol>
<table class="t">
<tr><th>Resto</th><th>0</th><th>1</th><th>2</th><th>3</th><th>4</th><th>5</th></tr>
<tr><td>Animal</td><td>Rata</td><td>Buey</td><td>Tigre</td><td>Conejo</td><td>Dragón</td><td>Serpiente</td></tr>
<tr><th>Resto</th><th>6</th><th>7</th><th>8</th><th>9</th><th>10</th><th>11</th></tr>
<tr><td>Animal</td><td>Caballo</td><td>Cabra</td><td>Mono</td><td>Gallo</td><td>Perro</td><td>Cerdo</td></tr>
</table>

<h2>Tres ejemplos</h2>
<h3>Nacido el 15 de marzo de 1990</h3>
<p>1990 − 4 = 1986. 1986 entre 12 da 165 y resto 6. El resto 6 es el <strong>Caballo</strong>. El 15 de marzo es posterior al Año Nuevo de 1990 (27 de enero), así que vale 1990.</p>
<h3>Nacido el 20 de enero de 1990</h3>
<p>El 20 de enero es <em>anterior</em> al 27 de enero de 1990, por lo que cuenta 1989: 1989 − 4 = 1985; 1985 entre 12 da 165 y resto 5. El resto 5 es la <strong>Serpiente</strong>.</p>
<h3>Nacido el 5 de febrero de 2027</h3>
<p>El Año Nuevo lunar de 2027 es el 6 de febrero y Lichun el 4 de febrero. En el horóscopo cotidiano el 5 de febrero aún pertenece al año anterior, el Caballo (2026 − 4 = 2022, resto 6). En el Saju el año nuevo empieza ya con Lichun, así que cuenta la Cabra (2027 − 4 = 2023, resto 7). Es el caso típico de zona gris entre ambos sistemas.</p>

<h2>El elemento del año: la última cifra</h2>
<p>El elemento de un año se determina por la última cifra del año (según el Saju). Las cifras pares son Yang y las impares, Yin.</p>
<table class="t">
<tr><th>Última cifra</th><th>Elemento</th><th>Ejemplos</th></tr>
<tr><td>0 o 1</td><td>Metal</td><td>1990 (Yang), 1991 (Yin)</td></tr>
<tr><td>2 o 3</td><td>Agua</td><td>2002, 2003</td></tr>
<tr><td>4 o 5</td><td>Madera</td><td>1994, 1995</td></tr>
<tr><td>6 o 7</td><td>Fuego</td><td>2026, 2027</td></tr>
<tr><td>8 o 9</td><td>Tierra</td><td>1988, 1989</td></tr>
</table>
<p>Del animal y el elemento sale el año de nacimiento, por ejemplo 1990 Caballo de Metal o 2027 Cabra de Fuego. Tras 60 años la combinación se repite, como se explica en <a href="{L('es','gapja')}">Gapja y Hwangap</a>.</p>

<h2>¿Por qué no usar simplemente el año?</h2>
<p>Porque el inicio del año no es el mismo en todos los sistemas. El calendario gregoriano empieza el 1 de enero, el lunar con el Año Nuevo y el Saju con Lichun. Quien nació entre principios de enero y mediados de febrero debería mirarlo dos veces. Quien nació en verano u otoño tiene el mismo animal en los tres sistemas.</p>
""")

    put(d / (p["ddi"] + ".html"), f"""
<h2>Los doce animales en coreano</h2>
<table class="t">
<tr><th>Animal</th><th>Coreano</th><th>Pronunciación</th><th>Signo</th></tr>
<tr><td>Rata</td><td>쥐</td><td>jwi</td><td>子</td></tr>
<tr><td>Buey</td><td>소</td><td>so</td><td>丑</td></tr>
<tr><td>Tigre</td><td>호랑이</td><td>horangi</td><td>寅</td></tr>
<tr><td>Conejo</td><td>토끼</td><td>tokki</td><td>卯</td></tr>
<tr><td>Dragón</td><td>용</td><td>yong</td><td>辰</td></tr>
<tr><td>Serpiente</td><td>뱀</td><td>baem</td><td>巳</td></tr>
<tr><td>Caballo</td><td>말</td><td>mal</td><td>午</td></tr>
<tr><td>Cabra</td><td>양</td><td>yang</td><td>未</td></tr>
<tr><td>Mono</td><td>원숭이</td><td>wonsungi</td><td>申</td></tr>
<tr><td>Gallo</td><td>닭</td><td>dak</td><td>酉</td></tr>
<tr><td>Perro</td><td>개</td><td>gae</td><td>戌</td></tr>
<tr><td>Cerdo</td><td>돼지</td><td>dwaeji</td><td>亥</td></tr>
</table>

<h2>«Museun ddi-yeyo?» El ddi en la vida diaria</h2>
<p>La pregunta <em>무슨 띠예요?</em> («¿Qué animal eres?») se oye en Corea a menudo ya al conocerse. Como dos personas con el mismo animal se llevan doce años (o un múltiplo), también es una forma discreta de preguntar por la edad sin hacerlo directamente. Quien tiene el mismo animal tiene la misma edad (<em>donggap</em>, 동갑) o una diferencia de varios ciclos de doce años.</p>

<h2>Colores en lugar de elementos</h2>
<p>Los nombres coreanos de los años usan a menudo colores para los elementos: azul o verde para la Madera, rojo para el Fuego, amarillo para la Tierra, blanco para el Metal y negro para el Agua. Por eso 2027 se llama popularmente «el año de la oveja roja» (붉은 양의 해) y oficialmente <em>Jeongmi-nyeon</em> (정미년). El año anterior, 2026, fue el del «caballo rojo».</p>

<h2>Ddi y Saju: dónde está la diferencia</h2>
<p>El <em>ddi</em> es solo el animal del año de nacimiento, es decir, uno de los ocho signos del Saju. El análisis completo consta de cuatro pilares con un tronco y una rama cada uno. El animal del año está en el pilar del año; a él se suman los animales del mes, del día y de la hora. Más información en <a href="{L('es','pillars')}">Los cuatro pilares del Saju</a>.</p>
""")

    put(d / (p["bazi"] + ".html"), f"""
<h2>Raíz común, otra pronunciación</h2>
<p>Saju (사주, «cuatro pilares») y Bazi (八字, «ocho signos») describen el mismo sistema básico: con el año, mes, día y hora de nacimiento se forman cuatro pilares de dos caracteres cada uno, ocho en total. Ambas tradiciones proceden de la escuela china Ziping. Corea adoptó el sistema durante siglos y lo continuó con su pronunciación, su vocabulario técnico y su cultura cotidiana propios.</p>

<h2>Términos comparados</h2>
<table class="t">
<tr><th>Término</th><th>Coreano (Saju)</th><th>Chino (Bazi)</th></tr>
<tr><td>Cuatro pilares</td><td>Sa-ju (사주)</td><td>Si Zhu (四柱) / Ba Zi (八字)</td></tr>
<tr><td>Maestro del día</td><td>Ilgan (일간)</td><td>Rizhu (日主) / Day Master</td></tr>
<tr><td>Ciclo de diez años</td><td>Daeun (대운)</td><td>Dayun (大運)</td></tr>
<tr><td>Diez dioses (relaciones)</td><td>Sipseong (십성)</td><td>Shishen (十神)</td></tr>
<tr><td>Comienzo de la primavera</td><td>Ipchun (입춘)</td><td>Lichun (立春)</td></tr>
<tr><td>Ciclo de 60</td><td>Gapja (갑자)</td><td>Jiazi (甲子)</td></tr>
</table>
<p>Los caracteres son idénticos en los dos casos; solo cambian la pronunciación y la transcripción. Quien lee una fuente de Bazi encuentra los mismos signos que en una fuente de Saju.</p>

<h2>Dónde hay diferencias en la práctica</h2>
<ul>
<li><strong>Cultura:</strong> en Corea el Saju forma parte de la vida diaria: se pregunta por el animal, antes de una boda se consulta la compatibilidad de la pareja («Gunghap») o se busca una lectura al empezar el año.</li>
<li><strong>Términos:</strong> en el ámbito hispanohablante se ve con más frecuencia la palabra «Bazi», a menudo con terminología inglesa. Las fuentes de Saju usan los nombres coreanos.</li>
<li><strong>Método:</strong> según la escuela y el maestro cambian algunas reglas de detalle, por ejemplo el peso que se da a ciertas combinaciones. El cálculo básico es el mismo.</li>
</ul>

<h2>¿Qué significa esto para ti?</h2>
<p>Si lees libros de Bazi, puedes aprovechar lo que sabes para el Saju y al revés. En los límites de tiempo (Lichun, límites mensuales) ambos sistemas siguen el calendario solar, no el Año Nuevo lunar. Cuál prefieras es cuestión de gusto; lo importante es aplicar siempre la misma regla de cálculo a tu fecha de nacimiento.</p>
""")

    put(d / (p["pillars"] + ".html"), f"""
<h2>Estructura de los pilares de un vistazo</h2>
<table class="t">
<tr><th>Pilar</th><th>Se calcula con</th><th>Palabra clave tradicional</th></tr>
<tr><td>Pilar del año</td><td>El año; cambia con Lichun</td><td>Origen, entorno social, primeros años</td></tr>
<tr><td>Pilar del mes</td><td>Mes solar, definido por los doce puntos del año (Jeolgi)</td><td>Familia, mediana edad, profesión</td></tr>
<tr><td>Pilar del día</td><td>El día, contado en el ciclo de 60</td><td>El yo y la relación más cercana</td></tr>
<tr><td>Pilar de la hora</td><td>La hora doble de nacimiento</td><td>Años posteriores, expresión, hijos</td></tr>
</table>
<p>Las palabras clave son tradición. Sirven de orientación al leer y no son una afirmación firme sobre una vida.</p>

<h2>Las horas dobles del pilar de la hora</h2>
<p>La hora de nacimiento se divide en doce horas dobles, cada una con un animal. La Rata va de las 23 h a la 1 h, después el Buey (de 1 a 3 h) y así sucesivamente hasta el Cerdo, que cierra el día de 21 a 23 h. Quien no conoce la hora exacta puede calcular igualmente tres pilares; solo falta el de la hora.</p>

<h2>Por qué el mes no es el mes del calendario</h2>
<p>Los límites mensuales siguen la posición del sol, no la fecha del calendario. Un «mes Saju» empieza con uno de los doce puntos del año, por ejemplo con Lichun (hacia el 4 de febrero), el inicio de la primavera. Quien nace cerca del cambio de mes puede tener un pilar del mes distinto del que esperaría por el mes del calendario. Por eso un cálculo exacto necesita la fecha de nacimiento y no solo el nombre del mes.</p>

<h2>Ocho signos, cinco elementos</h2>
<p>Cada pilar consta de un tronco celeste (elemento y Yin o Yang) y una rama terrestre (animal y elemento). Si se cuentan los ocho signos, resulta una mezcla personal de Madera, Fuego, Tierra, Metal y Agua. Algunos elementos aparecen varias veces y otros no aparecen. Esa proporción es lo que se interpreta en el Saju. Una introducción está en <a href="{L('es','elements')}">Los cinco elementos del Saju</a>.</p>
""")


# ================================================================ FR
def fr():
    c = CFG["fr"]
    d = ROOT / c["dir"]
    p = c["pages"]
    put(d / (p["newyear"] + ".html"), f"""
<h2>Dates du Nouvel An lunaire, de 2025 à 2028</h2>
<p>Le Nouvel An lunaire se déplace parce que le calendrier lunaire ne coïncide pas exactement avec l'année solaire. Il peut tomber entre le 21 janvier et le 20 février. Les prochaines années en un coup d'œil :</p>
<table class="t">
<tr><th>Année</th><th>Nouvel An lunaire</th><th>Animal et élément</th></tr>
<tr><td>2025</td><td>29 janvier</td><td>Serpent (Bois)</td></tr>
<tr><td>2026</td><td>17 février</td><td>Cheval (Feu)</td></tr>
<tr><td>2027</td><td><strong>6 février</strong></td><td><strong>Chèvre (Feu)</strong></td></tr>
<tr><td>2028</td><td>26 janvier</td><td>Singe (Terre)</td></tr>
</table>
<p>En 2026, l'année commence relativement tard ; en 2027, un peu plus de dix jours plus tôt. Pour organiser vos fêtes, ne partez donc pas de la date de l'année précédente.</p>

<h2>Le déroulement des festivités</h2>
<p>Traditionnellement, la fête dure 15 jours et se termine avec la fête des Lanternes, le quinzième jour du premier mois lunaire. En 2027, elle tombe le <strong>20 février</strong>. Les grandes étapes :</p>
<ul>
<li><strong>La veille :</strong> repas de famille, souvent avec des plats porte-bonheur comme le poisson ou les raviolis. En Chine comme en Corée, c'est le jour du retour à la maison.</li>
<li><strong>Le jour du Nouvel An :</strong> visites aux aînés de la famille, vœux et petits cadeaux dans des enveloppes rouges.</li>
<li><strong>Les jours suivants :</strong> visites aux amis et aux proches, temples et fêtes de rue.</li>
<li><strong>La fête des Lanternes :</strong> lanternes, boulettes de riz gluant (<em>tangyuan</em>) et clôture des festivités.</li>
</ul>
<p>Le grand ménage se fait traditionnellement <em>avant</em> la fête. Ensuite, dit la coutume, il vaut mieux ne pas trop balayer pour ne pas « chasser la chance » de la maison. Ce sont des coutumes, pas des règles.</p>

<h2>Le Seollal en Corée : même date, coutumes propres</h2>
<p>Le Seollal coréen tombe lui aussi le 6 février 2027. On le fête en général pendant trois jours autour du Nouvel An. À la place des enveloppes rouges, les enfants reçoivent le <em>Sebaetdon</em> (세뱃돈) après avoir fait la révérence <em>Sebae</em>. Beaucoup de familles portent le <em>hanbok</em> traditionnel et jouent au <em>Yut</em> (윷놀이).</p>
<p>Autrefois, on prenait un an de plus au Seollal, car tout le monde vieillissait le même jour. Depuis juin 2023, l'âge international est officiel, même si l'ancien système s'entend encore au quotidien.</p>

<h2>Questions fréquentes</h2>
<h3>Quel animal pour 2027 ?</h3>
<p>La Chèvre, plus précisément la Chèvre de Feu (丁未). On lit aussi Mouton ou Bélier ; le signe (羊) est le même.</p>
<h3>Quand se termine l'année du Cheval ?</h3>
<p>L'année du Cheval 2026 se termine avec le Nouvel An lunaire, le 6 février 2027. Dans le Saju, elle se termine avec Lichun, environ deux jours plus tôt.</p>
<h3>Pour mon signe, c'est le Nouvel An lunaire ou Lichun qui compte ?</h3>
<p>Dans les horoscopes courants, en général le Nouvel An lunaire ; dans le Saju, Lichun. Seules les personnes nées entre ces deux dates ont deux réponses. Le calcul est expliqué dans <a href="{L('fr','calc')}">Calculer son signe du zodiaque chinois</a>.</p>
""")

    put(d / (p["sheep"] + ".html"), f"""
<h2>Les signes 丁 et 未 en détail</h2>
<table class="t">
<tr><th></th><th>丁 (Ding), tronc céleste</th><th>未 (Wei), branche terrestre</th></tr>
<tr><td>Rôle</td><td>Signe du haut : la « force » de l'année</td><td>Signe du bas : l'animal et la saison</td></tr>
<tr><td>Élément</td><td>Feu</td><td>Terre</td></tr>
<tr><td>Polarité</td><td>Yin</td><td>Yin</td></tr>
<tr><td>Image</td><td>Bougie, braise, lampe</td><td>Terre sèche de la fin de l'été</td></tr>
<tr><td>En coréen</td><td>Jeong (정)</td><td>Mi (미), ensemble <em>Jeongmi-nyeon</em> (정미년)</td></tr>
</table>
<p>Les deux signes sont Yin ; dans le langage symbolique, l'année est donc décrite comme plutôt calme et tournée vers l'intérieur. Dans le Saju, le Bois nourrit le Feu et le Feu nourrit la Terre : Feu et Terre sont dans une relation de « génération », l'une des combinaisons les plus douces.</p>

<h2>La Chèvre dans le cycle de 60 ans</h2>
<p>Douze animaux et dix troncs célestes forment un cycle de 60 ans, le cycle Gapja. Une Chèvre de Feu ne revient donc que tous les 60 ans : la dernière date de 1967, la prochaine viendra en 2087. Les autres années de Chèvre de cette série sont la Chèvre de Bois (2015), d'Eau (2003), de Métal (1991) et de Terre (1979). Les personnes nées en 1967 fêtent en 2027 leurs 60 ans sous le même signe ; en Corée, c'est le <em>Hwangap</em> (환갑), un anniversaire particulier. Plus de détails dans <a href="{L('fr','gapja')}">Gapja et Hwangap</a>.</p>

<h2>La Chèvre au fil de l'année</h2>
<p>Le signe 未 correspond au sixième mois lunaire, en plein été, et marque dans la doctrine le passage vers l'automne. Son double-heure va de 13 h à 15 h. Ces associations (saison, moment de la journée, direction sud-sud-ouest) servent dans le Saju d'aide-mémoire pour l'image du signe : la chaleur à son sommet, juste avant qu'elle ne décline.</p>

<h2>Comment lit-on une année animale dans le Saju ?</h2>
<p>Une année ne porte jamais un animal « seul ». Ce qui compte toujours, c'est la façon dont le signe de l'année se rapporte aux signes de votre date de naissance. Deux personnes du même animal peuvent lire une année très différemment si leurs éléments diffèrent. L'image de l'année n'est que le cadre ; la partie personnelle vient de votre propre profil, que vous pouvez calculer gratuitement.</p>
""")

    put(d / (p["calc"] + ".html"), f"""
<h2>Le calcul pas à pas</h2>
<ol>
<li>Vérifiez si vous êtes né(e) <em>avant</em> la date du Nouvel An de votre année de naissance. Si oui, prenez l'année précédente.</li>
<li>Retirez <strong>4</strong> à l'année.</li>
<li>Divisez le résultat par 12. Le <strong>reste</strong> indique l'animal.</li>
</ol>
<table class="t">
<tr><th>Reste</th><th>0</th><th>1</th><th>2</th><th>3</th><th>4</th><th>5</th></tr>
<tr><td>Animal</td><td>Rat</td><td>Bœuf</td><td>Tigre</td><td>Lapin</td><td>Dragon</td><td>Serpent</td></tr>
<tr><th>Reste</th><th>6</th><th>7</th><th>8</th><th>9</th><th>10</th><th>11</th></tr>
<tr><td>Animal</td><td>Cheval</td><td>Chèvre</td><td>Singe</td><td>Coq</td><td>Chien</td><td>Cochon</td></tr>
</table>

<h2>Trois exemples</h2>
<h3>Né le 15 mars 1990</h3>
<p>1990 − 4 = 1986. 1986 divisé par 12 donne 165, reste 6. Le reste 6 est le <strong>Cheval</strong>. Le 15 mars est postérieur au Nouvel An 1990 (27 janvier), c'est donc bien l'année 1990 qui compte.</p>
<h3>Né le 20 janvier 1990</h3>
<p>Le 20 janvier est <em>antérieur</em> au 27 janvier 1990 ; c'est donc 1989 qui compte : 1989 − 4 = 1985 ; 1985 divisé par 12 donne 165, reste 5. Le reste 5 est le <strong>Serpent</strong>.</p>
<h3>Né le 5 février 2027</h3>
<p>Le Nouvel An lunaire 2027 est le 6 février, Lichun le 4 février. Dans l'horoscope courant, le 5 février appartient encore à l'année précédente, celle du Cheval (2026 − 4 = 2022, reste 6). Dans le Saju, la nouvelle année commence déjà à Lichun : c'est donc la Chèvre qui compte (2027 − 4 = 2023, reste 7). C'est le cas typique de zone grise entre les deux systèmes.</p>

<h2>L'élément de l'année : le dernier chiffre</h2>
<p>L'élément d'une année se détermine par le dernier chiffre de l'année (selon le Saju). Les chiffres pairs sont Yang, les impairs Yin.</p>
<table class="t">
<tr><th>Dernier chiffre</th><th>Élément</th><th>Exemples</th></tr>
<tr><td>0 ou 1</td><td>Métal</td><td>1990 (Yang), 1991 (Yin)</td></tr>
<tr><td>2 ou 3</td><td>Eau</td><td>2002, 2003</td></tr>
<tr><td>4 ou 5</td><td>Bois</td><td>1994, 1995</td></tr>
<tr><td>6 ou 7</td><td>Feu</td><td>2026, 2027</td></tr>
<tr><td>8 ou 9</td><td>Terre</td><td>1988, 1989</td></tr>
</table>
<p>De l'animal et de l'élément naît l'année de naissance, par exemple 1990 Cheval de Métal ou 2027 Chèvre de Feu. Après 60 ans, la combinaison se répète, comme expliqué dans <a href="{L('fr','gapja')}">Gapja et Hwangap</a>.</p>

<h2>Pourquoi ne pas simplement prendre l'année ?</h2>
<p>Parce que le début de l'année n'est pas le même partout. Le calendrier grégorien commence le 1er janvier, le calendrier lunaire au Nouvel An et le Saju à Lichun. Si vous êtes né(e) entre début janvier et mi-février, regardez donc à deux fois. Si vous êtes né(e) en été ou en automne, vous avez le même animal dans les trois systèmes.</p>
""")

    put(d / (p["ddi"] + ".html"), f"""
<h2>Les douze animaux en coréen</h2>
<table class="t">
<tr><th>Animal</th><th>Coréen</th><th>Prononciation</th><th>Signe</th></tr>
<tr><td>Rat</td><td>쥐</td><td>jwi</td><td>子</td></tr>
<tr><td>Bœuf</td><td>소</td><td>so</td><td>丑</td></tr>
<tr><td>Tigre</td><td>호랑이</td><td>horangi</td><td>寅</td></tr>
<tr><td>Lapin</td><td>토끼</td><td>tokki</td><td>卯</td></tr>
<tr><td>Dragon</td><td>용</td><td>yong</td><td>辰</td></tr>
<tr><td>Serpent</td><td>뱀</td><td>baem</td><td>巳</td></tr>
<tr><td>Cheval</td><td>말</td><td>mal</td><td>午</td></tr>
<tr><td>Chèvre</td><td>양</td><td>yang</td><td>未</td></tr>
<tr><td>Singe</td><td>원숭이</td><td>wonsungi</td><td>申</td></tr>
<tr><td>Coq</td><td>닭</td><td>dak</td><td>酉</td></tr>
<tr><td>Chien</td><td>개</td><td>gae</td><td>戌</td></tr>
<tr><td>Cochon</td><td>돼지</td><td>dwaeji</td><td>亥</td></tr>
</table>

<h2>« Museun ddi-yeyo ? » Le ddi au quotidien</h2>
<p>La question <em>무슨 띠예요?</em> (« Quel est ton animal ? ») s'entend souvent en Corée dès la première rencontre. Comme deux personnes du même animal ont douze ans d'écart (ou un multiple), c'est aussi une façon discrète de demander l'âge sans le faire directement. Qui a le même animal a soit le même âge (<em>donggap</em>, 동갑), soit plusieurs cycles de douze ans d'écart.</p>

<h2>Des couleurs à la place des éléments</h2>
<p>Les noms coréens des années utilisent souvent des couleurs pour les éléments : bleu ou vert pour le Bois, rouge pour le Feu, jaune pour la Terre, blanc pour le Métal et noir pour l'Eau. C'est pourquoi 2027 est appelée familièrement « l'année du mouton rouge » (붉은 양의 해), officiellement <em>Jeongmi-nyeon</em> (정미년). L'année précédente, 2026, était celle du « cheval rouge ».</p>

<h2>Ddi et Saju : où est la différence ?</h2>
<p>Le <em>ddi</em> n'est que l'animal de l'année de naissance, c'est-à-dire l'un des huit signes du Saju. L'analyse complète comprend quatre piliers de deux signes chacun. L'animal de l'année se trouve dans le pilier de l'année ; s'y ajoutent les animaux du mois, du jour et de l'heure. Plus de détails dans <a href="{L('fr','pillars')}">Les quatre piliers du Saju</a>.</p>
""")

    put(d / (p["bazi"] + ".html"), f"""
<h2>Une racine commune, une autre prononciation</h2>
<p>Saju (사주, « quatre piliers ») et Bazi (八字, « huit caractères ») décrivent le même système de base : à partir de l'année, du mois, du jour et de l'heure de naissance, on forme quatre piliers de deux caractères, soit huit au total. Les deux traditions remontent à l'école chinoise Ziping. La Corée a repris ce système pendant des siècles et l'a poursuivi avec sa propre prononciation, son vocabulaire technique et sa culture quotidienne.</p>

<h2>Les termes comparés</h2>
<table class="t">
<tr><th>Terme</th><th>Coréen (Saju)</th><th>Chinois (Bazi)</th></tr>
<tr><td>Quatre piliers</td><td>Sa-ju (사주)</td><td>Si Zhu (四柱) / Ba Zi (八字)</td></tr>
<tr><td>Maître du jour</td><td>Ilgan (일간)</td><td>Rizhu (日主) / Day Master</td></tr>
<tr><td>Cycle de dix ans</td><td>Daeun (대운)</td><td>Dayun (大運)</td></tr>
<tr><td>Dix dieux (relations)</td><td>Sipseong (십성)</td><td>Shishen (十神)</td></tr>
<tr><td>Début du printemps</td><td>Ipchun (입춘)</td><td>Lichun (立春)</td></tr>
<tr><td>Cycle de 60</td><td>Gapja (갑자)</td><td>Jiazi (甲子)</td></tr>
</table>
<p>Les caractères sont identiques dans les deux cas ; seules la prononciation et la transcription changent. Quand on lit une source de Bazi, on retrouve donc les mêmes signes que dans une source de Saju.</p>

<h2>Où se trouvent les différences au quotidien</h2>
<ul>
<li><strong>Culture :</strong> en Corée, le Saju fait partie du quotidien : on demande l'animal, on fait lire la compatibilité du couple (« Gunghap ») avant un mariage ou on cherche une lecture en début d'année.</li>
<li><strong>Termes :</strong> en français, on rencontre plus souvent le mot « Bazi », souvent avec une terminologie anglaise. Les sources de Saju utilisent les noms coréens.</li>
<li><strong>Méthode :</strong> selon l'école et le maître, certaines règles de détail diffèrent, par exemple le poids donné à certaines combinaisons. Le calcul de base est le même.</li>
</ul>

<h2>Qu'est-ce que cela change pour vous ?</h2>
<p>Si vous lisez des livres sur le Bazi, vous pouvez réutiliser vos connaissances pour le Saju, et inversement. Pour les limites de temps (Lichun, limites mensuelles), les deux systèmes suivent le calendrier solaire, pas le Nouvel An lunaire. Celui que vous préférez est une affaire de goût ; l'essentiel est d'appliquer toujours la même règle de calcul à votre date de naissance.</p>
""")

    put(d / (p["pillars"] + ".html"), f"""
<h2>La structure des piliers en un coup d'œil</h2>
<table class="t">
<tr><th>Pilier</th><th>Calculé avec</th><th>Mot-clé traditionnel</th></tr>
<tr><td>Pilier de l'année</td><td>L'année ; change à Lichun</td><td>Origines, entourage social, premières années</td></tr>
<tr><td>Pilier du mois</td><td>Mois solaire, défini par les douze points de l'année (Jeolgi)</td><td>Famille, milieu de vie, profession</td></tr>
<tr><td>Pilier du jour</td><td>Le jour, compté dans le cycle de 60</td><td>Le moi et la relation la plus proche</td></tr>
<tr><td>Pilier de l'heure</td><td>Le double-heure de naissance</td><td>Années suivantes, expression, enfants</td></tr>
</table>
<p>Les mots-clés relèvent de la tradition. Ils servent de repère à la lecture et ne sont pas une affirmation ferme sur une vie.</p>

<h2>Les doubles-heures du pilier de l'heure</h2>
<p>L'heure de naissance se divise en douze doubles-heures, chacune avec un animal. Le Rat va de 23 h à 1 h, puis vient le Bœuf (1 h à 3 h) et ainsi de suite jusqu'au Cochon, qui clôt la journée de 21 h à 23 h. Si l'on ne connaît pas l'heure exacte, on peut tout de même calculer trois piliers ; il manque seulement celui de l'heure.</p>

<h2>Pourquoi le mois n'est pas le mois du calendrier</h2>
<p>Les limites mensuelles suivent la position du soleil, pas la date du calendrier. Un « mois Saju » commence avec l'un des douze points de l'année, par exemple Lichun (vers le 4 février), le début du printemps. Une personne née près du changement de mois peut donc avoir un pilier du mois différent de celui qu'on attendrait d'après le mois du calendrier. C'est pourquoi un calcul exact exige la date de naissance et pas seulement le nom du mois.</p>

<h2>Huit signes, cinq éléments</h2>
<p>Chaque pilier se compose d'un tronc céleste (élément et Yin ou Yang) et d'une branche terrestre (animal et élément). Si l'on compte les huit signes, on obtient un mélange personnel de Bois, Feu, Terre, Métal et Eau. Certains éléments reviennent plusieurs fois, d'autres pas du tout. C'est précisément ce rapport que le Saju interprète. Une introduction se trouve dans <a href="{L('fr','elements')}">Les cinq éléments du Saju</a>.</p>
""")


# ================================================================ EN
def en():
    c = CFG["en"]
    d = ROOT / c["dir"]
    p = c["pages"]
    put(d / (p["newyear"] + ".html"), f"""
<h2>Lunar New Year dates, 2025 to 2028</h2>
<p>The Lunar New Year moves because the lunar calendar does not line up exactly with the solar year. It can fall anywhere between January 21 and February 20. The next few years at a glance:</p>
<table class="t">
<tr><th>Year</th><th>Lunar New Year</th><th>Animal and element</th></tr>
<tr><td>2025</td><td>January 29</td><td>Snake (Wood)</td></tr>
<tr><td>2026</td><td>February 17</td><td>Horse (Fire)</td></tr>
<tr><td>2027</td><td><strong>February 6</strong></td><td><strong>Sheep (Fire)</strong></td></tr>
<tr><td>2028</td><td>January 26</td><td>Monkey (Earth)</td></tr>
</table>
<p>In 2026 the year starts relatively late; in 2027 it starts a little over ten days earlier. If you are planning around the holidays, do not assume last year's date.</p>

<h2>How the festival unfolds</h2>
<p>Traditionally the celebration lasts 15 days and ends with the Lantern Festival on the fifteenth day of the first lunar month. In 2027 that is <strong>February 20</strong>. The typical stages:</p>
<ul>
<li><strong>New Year's Eve:</strong> a family dinner, often with dishes that stand for good fortune, such as fish or dumplings. In both China and Korea it is the day people travel home.</li>
<li><strong>New Year's Day:</strong> visits to older relatives, greetings and small gifts in red envelopes.</li>
<li><strong>The following days:</strong> visits to friends and acquaintances, temple visits and street festivals.</li>
<li><strong>Lantern Festival:</strong> lanterns, glutinous rice balls (<em>tangyuan</em>) and the close of the festive season.</li>
</ul>
<p>The big house clean traditionally happens <em>before</em> the festival. Afterwards, the custom goes, you should not sweep too much so that you do not sweep the luck out. These are customs, not rules.</p>

<h2>Seollal in Korea: same date, its own customs</h2>
<p>Korean Seollal also falls on February 6 in 2027. It is usually celebrated over three days around New Year's Day. Instead of red envelopes, children receive <em>sebaetdon</em> (세뱃돈) after performing the <em>sebae</em> bow. Many families wear the traditional <em>hanbok</em> and play board games such as <em>yut</em> (윷놀이).</p>
<p>People used to turn a year older at Seollal, because everyone in Korea added a year on the same day. Since June 2023 international age has been the official standard, although the old system is still heard in daily life.</p>

<h2>Frequently asked questions</h2>
<h3>Which animal is 2027?</h3>
<p>The Sheep, more precisely the Fire Sheep (丁未). You will also see Goat or Ram; it is the same sign (羊).</p>
<h3>When does the year of the Horse end?</h3>
<p>The 2026 Horse year ends with the Lunar New Year on February 6, 2027. In Saju it ends with Lichun, about two days earlier.</p>
<h3>For my own sign, does the Lunar New Year or Lichun count?</h3>
<p>In everyday horoscopes it is usually the Lunar New Year; in Saju it is Lichun. Only people born between the two dates get two different answers. The calculation is in <a href="{L('en','calc')}">How to calculate your Chinese zodiac sign</a>.</p>
""")

    put(d / (p["sheep"] + ".html"), f"""
<h2>The characters 丁 and 未 on their own</h2>
<table class="t">
<tr><th></th><th>丁 (Ding), heavenly stem</th><th>未 (Wei), earthly branch</th></tr>
<tr><td>Role</td><td>Upper character: the "force" of the year</td><td>Lower character: the animal and the season</td></tr>
<tr><td>Element</td><td>Fire</td><td>Earth</td></tr>
<tr><td>Polarity</td><td>Yin</td><td>Yin</td></tr>
<tr><td>Image</td><td>Candle, ember, lamp</td><td>Dry earth at the end of summer</td></tr>
<tr><td>In Korean</td><td>Jeong (정)</td><td>Mi (미), together <em>Jeongmi-nyeon</em> (정미년)</td></tr>
</table>
<p>Both characters are Yin, so in symbolic language the year is described as rather quiet and inward. In Saju, Wood feeds Fire and Fire feeds Earth: Fire and Earth stand in a "generating" relationship, one of the gentler combinations.</p>

<h2>The Sheep in the 60-year cycle</h2>
<p>Twelve animals and ten heavenly stems make a 60-year cycle, the Gapja cycle. A Fire Sheep therefore returns only every 60 years: the last one was 1967 and the next will be 2087. The other Sheep years in this series are the Wood Sheep (2015), Water Sheep (2003), Metal Sheep (1991) and Earth Sheep (1979). People born in 1967 turn 60 in 2027 under the same sign; in Korea this is <em>Hwangap</em> (환갑), a special birthday. More in <a href="{L('en','gapja')}">Gapja and Hwangap</a>.</p>

<h2>The Sheep through the year</h2>
<p>The character 未 belongs to the sixth lunar month, in the height of summer, and in the tradition it marks the passage toward autumn. Its double-hour runs from 1 pm to 3 pm. These associations (season, time of day, south-southwest direction) serve in Saju as a memory aid for the image of the sign: warmth at its peak, just before it begins to ease.</p>

<h2>How do you read an animal year in Saju at all?</h2>
<p>A year never carries an animal on its own. What always matters is how the year's sign relates to the signs in your own birth date. Two people with the same animal can read a year very differently if their elements differ. The picture of the year above is only the frame; the personal part comes from your own profile, which you can calculate for free.</p>
""")

    put(d / (p["calc"] + ".html"), f"""
<h2>The calculation step by step</h2>
<ol>
<li>Check whether you were born <em>before</em> the New Year date in your birth year. If so, use the previous year.</li>
<li>Subtract <strong>4</strong> from the year.</li>
<li>Divide the result by 12. The <strong>remainder</strong> tells you the animal.</li>
</ol>
<table class="t">
<tr><th>Remainder</th><th>0</th><th>1</th><th>2</th><th>3</th><th>4</th><th>5</th></tr>
<tr><td>Animal</td><td>Rat</td><td>Ox</td><td>Tiger</td><td>Rabbit</td><td>Dragon</td><td>Snake</td></tr>
<tr><th>Remainder</th><th>6</th><th>7</th><th>8</th><th>9</th><th>10</th><th>11</th></tr>
<tr><td>Animal</td><td>Horse</td><td>Sheep</td><td>Monkey</td><td>Rooster</td><td>Dog</td><td>Pig</td></tr>
</table>

<h2>Three worked examples</h2>
<h3>Born March 15, 1990</h3>
<p>1990 − 4 = 1986. 1986 divided by 12 is 165 remainder 6. Remainder 6 is the <strong>Horse</strong>. March 15 is after the 1990 New Year (January 27), so 1990 applies.</p>
<h3>Born January 20, 1990</h3>
<p>January 20 is <em>before</em> January 27, 1990, so 1989 counts: 1989 − 4 = 1985; 1985 divided by 12 is 165 remainder 5. Remainder 5 is the <strong>Snake</strong>.</p>
<h3>Born February 5, 2027</h3>
<p>The 2027 Lunar New Year is February 6 and Lichun is February 4. In an everyday horoscope February 5 still belongs to the previous year, the Horse (2026 − 4 = 2022, remainder 6). In Saju the new year already begins at Lichun, so the Sheep counts (2027 − 4 = 2023, remainder 7). This is the classic gray area between the two systems.</p>

<h2>The element of the year: the last digit</h2>
<p>The element of a year comes from its last digit (by the Saju year). Even digits are Yang and odd digits are Yin.</p>
<table class="t">
<tr><th>Last digit</th><th>Element</th><th>Examples</th></tr>
<tr><td>0 or 1</td><td>Metal</td><td>1990 (Yang), 1991 (Yin)</td></tr>
<tr><td>2 or 3</td><td>Water</td><td>2002, 2003</td></tr>
<tr><td>4 or 5</td><td>Wood</td><td>1994, 1995</td></tr>
<tr><td>6 or 7</td><td>Fire</td><td>2026, 2027</td></tr>
<tr><td>8 or 9</td><td>Earth</td><td>1988, 1989</td></tr>
</table>
<p>Animal and element together give the birth year, for example 1990 Metal Horse or 2027 Fire Sheep. After 60 years the combination repeats, as explained in <a href="{L('en','gapja')}">Gapja and Hwangap</a>.</p>

<h2>Why not just use the calendar year?</h2>
<p>Because the start of the year is not the same everywhere. The Gregorian calendar begins on January 1, the lunar calendar at the Lunar New Year and Saju at Lichun. If you were born between early January and mid-February, take a second look. If you were born in summer or autumn, you have the same animal in all three systems.</p>
""")

    put(d / (p["ddi"] + ".html"), f"""
<h2>The twelve animals in Korean</h2>
<table class="t">
<tr><th>Animal</th><th>Korean</th><th>Pronunciation</th><th>Character</th></tr>
<tr><td>Rat</td><td>쥐</td><td>jwi</td><td>子</td></tr>
<tr><td>Ox</td><td>소</td><td>so</td><td>丑</td></tr>
<tr><td>Tiger</td><td>호랑이</td><td>horangi</td><td>寅</td></tr>
<tr><td>Rabbit</td><td>토끼</td><td>tokki</td><td>卯</td></tr>
<tr><td>Dragon</td><td>용</td><td>yong</td><td>辰</td></tr>
<tr><td>Snake</td><td>뱀</td><td>baem</td><td>巳</td></tr>
<tr><td>Horse</td><td>말</td><td>mal</td><td>午</td></tr>
<tr><td>Sheep</td><td>양</td><td>yang</td><td>未</td></tr>
<tr><td>Monkey</td><td>원숭이</td><td>wonsungi</td><td>申</td></tr>
<tr><td>Rooster</td><td>닭</td><td>dak</td><td>酉</td></tr>
<tr><td>Dog</td><td>개</td><td>gae</td><td>戌</td></tr>
<tr><td>Pig</td><td>돼지</td><td>dwaeji</td><td>亥</td></tr>
</table>

<h2>"Museun ddi-yeyo?" Ddi in everyday life</h2>
<p>The question <em>무슨 띠예요?</em> ("What is your animal?") is often heard in Korea soon after people meet. Since two people with the same animal are twelve years apart (or a multiple of twelve), it is also a tactful way of asking about age without asking directly. Someone with the same animal is either the same age (<em>donggap</em>, 동갑) or several twelve-year cycles apart.</p>

<h2>Colors instead of elements</h2>
<p>Korean year names often use colors for the elements: blue or green for Wood, red for Fire, yellow for Earth, white for Metal and black for Water. That is why 2027 is popularly called the "year of the red sheep" (붉은 양의 해) and officially <em>Jeongmi-nyeon</em> (정미년). The year before, 2026, was the "red horse".</p>

<h2>Ddi and Saju: where the difference lies</h2>
<p>The <em>ddi</em> is only the animal of the birth year, one of the eight characters in Saju. The full reading consists of four pillars with two characters each. The animal of the year sits in the year pillar; the animals of the month, day and hour come on top of it. More in <a href="{L('en','pillars')}">The four pillars of Saju</a>.</p>
""")

    put(d / (p["bazi"] + ".html"), f"""
<h2>A shared root, a different pronunciation</h2>
<p>Saju (사주, "four pillars") and Bazi (八字, "eight characters") describe the same basic system: from the year, month, day and hour of birth you form four pillars of two characters each, eight in total. Both traditions go back to the Chinese Ziping school. Korea took the system over across the centuries and carried it on with its own pronunciation, its own technical vocabulary and its own everyday culture.</p>

<h2>Terms compared</h2>
<table class="t">
<tr><th>Term</th><th>Korean (Saju)</th><th>Chinese (Bazi)</th></tr>
<tr><td>Four pillars</td><td>Sa-ju (사주)</td><td>Si Zhu (四柱) / Ba Zi (八字)</td></tr>
<tr><td>Day master</td><td>Ilgan (일간)</td><td>Rizhu (日主) / Day Master</td></tr>
<tr><td>Ten-year cycle</td><td>Daeun (대운)</td><td>Dayun (大運)</td></tr>
<tr><td>Ten gods (relationships)</td><td>Sipseong (십성)</td><td>Shishen (十神)</td></tr>
<tr><td>Start of spring</td><td>Ipchun (입춘)</td><td>Lichun (立春)</td></tr>
<tr><td>60-year cycle</td><td>Gapja (갑자)</td><td>Jiazi (甲子)</td></tr>
</table>
<p>The characters are identical in both cases; only the pronunciation and the romanization differ. If you read a Bazi source, you find the same characters as in a Saju source.</p>

<h2>Where there are differences in practice</h2>
<ul>
<li><strong>Culture:</strong> in Korea Saju is part of everyday life: people ask about the animal, have the couple's compatibility ("gunghap") read before a wedding or look for a reading at the start of the year.</li>
<li><strong>Terms:</strong> in English-language material the word "Bazi" is more common, often with English terminology. Saju sources use the Korean names.</li>
<li><strong>Method:</strong> depending on school and teacher, some detail rules differ, for example the weight given to certain combinations. The basic calculation is the same.</li>
</ul>

<h2>What does that mean for you?</h2>
<p>If you read Bazi books, you can reuse what you know for Saju and the other way around. For the time boundaries (Lichun, monthly boundaries) both systems follow the solar calendar, not the Lunar New Year. Which one you prefer is a matter of taste; what matters is that you apply the same calculation rule to your birth date every time.</p>
""")

    put(d / (p["pillars"] + ".html"), f"""
<h2>The structure of the pillars at a glance</h2>
<table class="t">
<tr><th>Pillar</th><th>Calculated from</th><th>Traditional keyword</th></tr>
<tr><td>Year pillar</td><td>The year; changes at Lichun</td><td>Origin, social surroundings, early years</td></tr>
<tr><td>Month pillar</td><td>Solar month, set by the twelve points of the year (Jeolgi)</td><td>Family, midlife, career</td></tr>
<tr><td>Day pillar</td><td>The day, counted in the 60-cycle</td><td>The self and the closest relationship</td></tr>
<tr><td>Hour pillar</td><td>The double-hour of birth</td><td>Later years, expression, children</td></tr>
</table>
<p>The keywords are tradition. They serve as orientation when reading and are not a firm statement about a life.</p>

<h2>The double-hours of the hour pillar</h2>
<p>The hour of birth is divided into twelve double-hours, each with an animal. The Rat runs from 11 pm to 1 am, followed by the Ox (1 to 3 am) and so on until the Pig closes the day from 9 to 11 pm. If you do not know the exact birth time you can still calculate three pillars; only the hour pillar is missing.</p>

<h2>Why the month is not the calendar month</h2>
<p>The monthly boundaries follow the position of the sun, not the date on the calendar. A "Saju month" begins with one of twelve points in the year, for example Lichun (around February 4), the start of spring. Someone born near a month change can therefore have a different month pillar than the calendar month would suggest. That is why an exact calculation needs the birth date, not just the name of the month.</p>

<h2>Eight characters, five elements</h2>
<p>Each pillar consists of a heavenly stem (element and Yin or Yang) and an earthly branch (animal and element). If you count all eight characters, you get a personal mix of Wood, Fire, Earth, Metal and Water. Some elements appear several times and others not at all. That balance is exactly what Saju interprets. An introduction is in <a href="{L('en','elements')}">The five elements of Saju</a>.</p>
""")


es(); fr(); en()

# ================================================================ Zodiac Steckbrief ES/FR
ORDER_ES = ["rata", "buey", "tigre", "conejo", "dragon", "serpiente", "caballo", "cabra", "mono", "gallo", "perro", "cerdo"]
ORDER_FR = ["rat", "boeuf", "tigre", "lapin", "dragon", "serpent", "cheval", "chevre", "singe", "coq", "chien", "cochon"]
NAME_ES = ["Rata", "Buey", "Tigre", "Conejo", "Dragón", "Serpiente", "Caballo", "Cabra", "Mono", "Gallo", "Perro", "Cerdo"]
NAME_FR = ["Rat", "Bœuf", "Tigre", "Lapin", "Dragon", "Serpent", "Cheval", "Chèvre", "Singe", "Coq", "Chien", "Cochon"]
HANJA = "子丑寅卯辰巳午未申酉戌亥"
KOR = ["쥐 (jwi)", "소 (so)", "호랑이 (horangi)", "토끼 (tokki)", "용 (yong)", "뱀 (baem)", "말 (mal)", "양 (yang)",
       "원숭이 (wonsungi)", "닭 (dak)", "개 (gae)", "돼지 (dwaeji)"]
YY = ["Yang", "Yin", "Yang", "Yin", "Yang", "Yin", "Yang", "Yin", "Yang", "Yin", "Yang", "Yin"]
ELEM_IDX = [4, 2, 0, 0, 2, 1, 1, 2, 3, 3, 2, 4]  # water, wood...: map below
# idx: 0 wood,1 fire,2 earth,3 metal,4 water
ELEM_ES = ["Madera", "Fuego", "Tierra", "Metal", "Agua"]
ELEM_FR = ["Bois", "Feu", "Terre", "Métal", "Eau"]
HOURS_ES = ["23 a 1 h", "1 a 3 h", "3 a 5 h", "5 a 7 h", "7 a 9 h", "9 a 11 h", "11 a 13 h", "13 a 15 h", "15 a 17 h", "17 a 19 h", "19 a 21 h", "21 a 23 h"]
HOURS_FR = ["23 h à 1 h", "1 h à 3 h", "3 h à 5 h", "5 h à 7 h", "7 h à 9 h", "9 h à 11 h", "11 h à 13 h", "13 h à 15 h", "15 h à 17 h", "17 h à 19 h", "19 h à 21 h", "21 h à 23 h"]
SEASON_ES = ["pleno invierno", "final del invierno", "comienzo de la primavera", "pleno de la primavera", "final de la primavera",
             "comienzo del verano", "pleno verano", "final del verano", "comienzo del otoño", "pleno otoño", "final del otoño", "comienzo del invierno"]
SEASON_FR = ["plein hiver", "fin de l'hiver", "début du printemps", "plein printemps", "fin du printemps", "début de l'été",
             "plein été", "fin de l'été", "début de l'automne", "plein automne", "fin de l'automne", "début de l'hiver"]
BLURB_ES = [
    "La Rata está en la simbología al comienzo del ciclo. Su hora doble es la medianoche, cuando un día termina y empieza el siguiente. Por eso se la asocia con comienzo, reserva y atención.",
    "El Buey pertenece a la noche profunda y al final del invierno. La tradición lo asocia con paciencia, constancia y con seguir trabajando con calma cuando todavía no se ve nada.",
    "Con el Tigre empieza la primavera en el Saju y con ella el curso del año. Lichun, el comienzo del año, cae en el mes del Tigre. Por eso representa el arranque y la valentía de dar el primer paso.",
    "El Conejo pertenece al amanecer y a una Madera tierna y fresca. Tradicionalmente se subrayan la sensibilidad, la prudencia y el olfato para los ambientes.",
    "El Dragón lleva una Tierra que todavía conserva la humedad de la primavera. Está en un paso hacia el verano y en el lenguaje simbólico es el signo de la transformación.",
    "La Serpiente es Fuego Yin: concentrado, silencioso, dirigido hacia dentro. Se la asocia con observación, profundidad y con repartir conscientemente las fuerzas.",
    "El Caballo representa el mediodía y el sol más alto. En el lenguaje simbólico se habla de movimiento, entusiasmo y apertura, porque aquí el Fuego es más fuerte.",
    "La Cabra es el signo del año 2027. Representa una Tierra cálida y seca a finales del verano: cuidado, pertenencia y una inclinación por los gestos más tranquilos.",
    "El Mono pertenece al comienzo del otoño y es Metal Yang. La doctrina lo asocia con agilidad, ingenio y el deseo de resolver las cosas de forma práctica.",
    "El Gallo es Metal Yin, fino y pulido. Al atardecer se asocian el orden, la claridad y la precisión, y por eso se le atribuyen esas palabras clave.",
    "El Perro lleva la Tierra seca del otoño tardío. En el lenguaje simbólico predominan la lealtad, la vigilancia y la fiabilidad.",
    "El Cerdo cierra el círculo de los doce animales y representa la tarde en que uno se serena. Se le asocia con disfrute, generosidad y recogimiento.",
]
BLURB_FR = [
    "Le Rat se tient, dans la symbolique, au début du cycle. Son double-heure est minuit, quand un jour finit et que le suivant commence. On l'associe donc au commencement, à la réserve et à l'attention.",
    "Le Bœuf appartient à la nuit profonde et à la fin de l'hiver. La tradition l'associe à la patience, à la constance et au travail tranquille quand rien ne se voit encore.",
    "Avec le Tigre commence le printemps dans le Saju, et avec lui le cours de l'année. Lichun, le début de l'année, tombe dans le mois du Tigre. Il représente donc l'élan et le courage du premier pas.",
    "Le Lapin appartient à l'aube et à un Bois tendre et frais. La tradition souligne la sensibilité, la prudence et le flair pour les ambiances.",
    "Le Dragon porte une Terre qui garde encore l'humidité du printemps. Il se tient à un passage vers l'été et, dans le langage symbolique, il est le signe de la transformation.",
    "Le Serpent est un Feu Yin : concentré, silencieux, tourné vers l'intérieur. On l'associe à l'observation, à la profondeur et à une répartition consciente des forces.",
    "Le Cheval représente midi et le soleil le plus haut. Dans le langage symbolique, on parle de mouvement, d'enthousiasme et d'ouverture, car le Feu est ici le plus fort.",
    "La Chèvre est le signe de l'année 2027. Elle représente une Terre chaude et sèche à la fin de l'été : attention aux autres, appartenance et goût pour les gestes plus calmes.",
    "Le Singe appartient au début de l'automne et est un Métal Yang. La doctrine l'associe à l'agilité, à l'ingéniosité et au désir de résoudre les choses de façon pratique.",
    "Le Coq est un Métal Yin, fin et poli. Au soir sont associés l'ordre, la clarté et la précision ; on lui attribue donc ces mots-clés.",
    "Le Chien porte la Terre sèche de la fin de l'automne. Dans le langage symbolique dominent la loyauté, la vigilance et la fiabilité.",
    "Le Cochon ferme le cercle des douze animaux et représente le soir où l'on se calme. On l'associe au plaisir, à la générosité et au recueillement.",
]
# element idx per animal in order: Rata water, Buey earth, Tigre wood, Conejo wood, Dragon earth, Serpiente fire, Caballo fire,
# Cabra earth, Mono metal, Gallo metal, Perro earth, Cerdo water
EL = [4, 2, 0, 0, 2, 1, 1, 2, 3, 3, 2, 4]
SIX = {0: 1, 1: 0, 2: 11, 11: 2, 3: 10, 10: 3, 4: 9, 9: 4, 5: 8, 8: 5, 6: 7, 7: 6}
CHONG = {i: (i + 6) % 12 for i in range(12)}
HAI = {0: 7, 7: 0, 1: 6, 6: 1, 2: 5, 5: 2, 3: 4, 4: 3, 8: 11, 11: 8, 9: 10, 10: 9}
TRI = [(0, 4, 8, 4), (1, 5, 9, 3), (2, 6, 10, 1), (3, 7, 11, 0)]  # last = element idx (water, metal, fire, wood)


def tri_of(i):
    for g in TRI:
        if i in g[:3]:
            return g


def zodiac(lang):
    if lang == "es":
        folder, order, names, suffix = "es/guias", ORDER_ES, NAME_ES, "-2027-horoscopo-coreano"
        base = "/es/guias/"
        elem, hours, season, blurb = ELEM_ES, HOURS_ES, SEASON_ES, BLURB_ES
        # table labels
        T = dict(h2="Ficha: {n} ({h}) en el Saju", c1="Rasgo", kor="Nombre coreano", el="Elemento y polaridad", se="Estación",
                 hr="Hora doble", tri="Triple armonía (Samhap)", six="Seis armonías (Yukhap)", ch="Opuesto (Chung)",
                 hai="Pareja de daño (Hai)", elw="elemento", close=" También esto es lenguaje simbólico: describe una imagen del signo, no una cualidad de una persona concreta.",
                 h2b="Signos relacionados en 2027", pa="Pareja de armonía", tr="Triple armonía", op="Opuesto", ye="El animal del año",
                 ye_t="Cabra de Fuego 2027", ye_h=f"{base}ano-de-la-cabra-de-fuego-2027", ov="resumen en el ", ov_t="horóscopo chino 2027",
                 ov_h=f"{base}horoscopo-chino-2027", and_="y",
                 calc="Cómo determinar tu propio animal con exactitud, también si naciste en enero o febrero, se explica en", calc_t="Cómo calcular tu signo del zodiaco chino",
                 calc_h=f"{base}calcular-signo-chino", sep=", ", of="de", col=":")
    else:
        folder, order, names, suffix = "fr/guides", ORDER_FR, NAME_FR, "-2027-horoscope-coreen"
        base = "/fr/guides/"
        elem, hours, season, blurb = ELEM_FR, HOURS_FR, SEASON_FR, BLURB_FR
        T = dict(h2="Fiche : {n} ({h}) dans le Saju", c1="Caractéristique", kor="Nom coréen", el="Élément et polarité", se="Saison",
                 hr="Double-heure", tri="Triple harmonie (Samhap)", six="Six harmonies (Yukhap)", ch="Opposé (Chung)",
                 hai="Paire de nuisance (Hai)", elw="élément", close=" Cela aussi relève du langage symbolique : il décrit une image du signe, non une qualité d'une personne précise.",
                 h2b="Signes apparentés en 2027", pa="Partenaire d'harmonie", tr="Triple harmonie", op="Opposé", ye="L'animal de l'année",
                 ye_t="Chèvre de Feu 2027", ye_h=f"{base}annee-de-la-chevre-de-feu-2027", ov="aperçu dans l'", ov_t="horoscope chinois 2027",
                 ov_h=f"{base}horoscope-chinois-2027", and_="et",
                 calc="Pour déterminer précisément votre propre animal, y compris si vous êtes né(e) en janvier ou en février, voir", calc_t="Calculer son signe du zodiaque chinois",
                 calc_h=f"{base}calculer-signe-chinois", sep=", ", of="de", col="&nbsp;:")
    for i, key in enumerate(order):
        path = ROOT / folder / f"{key}{suffix}.html"
        t = path.read_text(encoding="utf-8")
        if MARK in t:
            print("skip", path.name)
            continue
        assert t.count(CTA) == 1, path
        g = tri_of(i)
        others = [x for x in g[:3] if x != i]

        def lk(j):
            return f'<a href="{base}{order[j]}{suffix}">{names[j]} 2027</a>'
        html = f"""{MARK}
<h2>{T['h2'].format(n=names[i], h=HANJA[i])}</h2>
<table class="t">
<tr><th>{T['c1']}</th><th>{names[i]}</th></tr>
<tr><td>{T['kor']}</td><td>{KOR[i]}</td></tr>
<tr><td>{T['el']}</td><td>{elem[EL[i]]}, {YY[i]}</td></tr>
<tr><td>{T['se']}</td><td>{season[i][0].upper() + season[i][1:]}</td></tr>
<tr><td>{T['hr']}</td><td>{hours[i]}</td></tr>
<tr><td>{T['tri']}</td><td>{names[g[0]]}{T['sep']}{names[g[1]]}{T['sep']}{names[g[2]]} ({T['elw']} {elem[g[3]]})</td></tr>
<tr><td>{T['six']}</td><td>{names[SIX[i]]}</td></tr>
<tr><td>{T['ch']}</td><td>{names[CHONG[i]]}</td></tr>
<tr><td>{T['hai']}</td><td>{names[HAI[i]]}</td></tr>
</table>
<p>{blurb[i]}{T['close']}</p>

<h2>{T['h2b']}</h2>
<ul>
<li><strong>{T['pa']}{T['col']}</strong> {lk(SIX[i])}</li>
<li><strong>{T['tr']}{T['col']}</strong> {lk(others[0])} {T['and_']} {lk(others[1])}</li>
<li><strong>{T['op']}{T['col']}</strong> {lk(CHONG[i])}</li>
<li><strong>{T['ye']}{T['col']}</strong> <a href="{T['ye_h']}">{T['ye_t']}</a>, {T['ov']}<a href="{T['ov_h']}">{T['ov_t']}</a></li>
</ul>
<p>{T['calc']} <a href="{T['calc_h']}">{T['calc_t']}</a>.</p>
"""
        t = t.replace(CTA, html + "\n" + CTA)
        path.write_text(t, encoding="utf-8")
        print("ok", path.relative_to(ROOT))


zodiac("es")
zodiac("fr")
