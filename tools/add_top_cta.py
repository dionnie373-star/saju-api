#!/usr/bin/env python3
"""Adds a compact, topic-matched CTA right after the lead paragraph of every guide page.
Post-processing step like enrich_*.py: re-run after build_guides.py / build_zodiac_pages*.py.
Idempotent: an existing top box is replaced (so the wording can be updated). Link src stays ctatop-<slug-src>."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent / "static_site"
MARK = "<!--top-cta-->"
DIRS = {"de": ("wissen", "/"), "es": ("es/guias", "/es/"), "fr": ("fr/guides", "/fr/"), "en": ("en/guides", "/en/")}
BTN = {"de": "Mein Profil ansehen", "es": "Ver mi perfil", "fr": "Voir mon profil", "en": "See my profile"}
SUF = {"de": "Geburtsdatum genügt, kostenlos und ohne E-Mail.",
       "es": "Basta tu fecha de nacimiento, gratis y sin correo.",
       "fr": "Votre date de naissance suffit, gratuit et sans e-mail.",
       "en": "Your birth date is enough, free and no email needed."}
# group -> language -> question (the suffix is appended)
Q = {
 "date": {  # new year / fire sheep: boundary of the saju year
  "de": "Geburtstag im Januar oder Anfang Februar? Dann kann dein Saju-Jahr vom Kalenderjahr abweichen.",
  "es": "¿Cumples años en enero o a principios de febrero? Tu año de Saju puede ser distinto al año del calendario.",
  "fr": "Anniversaire en janvier ou début février ? Votre année de Saju peut différer de l'année civile.",
  "en": "Born in January or early February? Your Saju year can differ from the calendar year."},
 "horoskop": {
  "de": "Welches Element steht neben deinem Tierzeichen in deinem Saju?",
  "es": "¿Qué elemento acompaña a tu animal en tu perfil Saju?",
  "fr": "Quel élément accompagne votre animal dans votre profil Saju ?",
  "en": "Which element sits next to your animal in your Saju profile?"},
 "animal": {
  "de": "Dein Tierzeichen ist nur ein Teil deines Saju-Profils.",
  "es": "Tu animal es solo una parte de tu perfil Saju.",
  "fr": "Votre animal n'est qu'une partie de votre profil Saju.",
  "en": "Your animal is only one part of your Saju profile."},
 "zodiac": {  # tierzeichen, ddi
  "de": "Welches Tierzeichen gilt bei dir nach dem Saju-Kalender?",
  "es": "¿Qué animal te corresponde según el calendario Saju?",
  "fr": "Quel animal vous correspond selon le calendrier Saju ?",
  "en": "Which animal is yours by the Saju calendar?"},
 "elements": {
  "de": "Welches der fünf Elemente überwiegt in deinem Saju-Profil?",
  "es": "¿Qué elemento de los cinco predomina en tu perfil Saju?",
  "fr": "Lequel des cinq éléments domine dans votre profil Saju ?",
  "en": "Which of the five elements dominates your Saju profile?"},
 "pillars": {  # vier-saeulen, ilju, saju-bazi
  "de": "Sieh dir deine vier Säulen einmal selbst an.",
  "es": "Mira tus cuatro pilares por ti mismo.",
  "fr": "Découvrez vos quatre piliers par vous-même.",
  "en": "See your own four pillars."},
 "yinyang": {
  "de": "Wie verteilen sich Yin und Yang in deinem Profil?",
  "es": "¿Cómo se reparten el yin y el yang en tu perfil?",
  "fr": "Comment le yin et le yang se répartissent-ils dans votre profil ?",
  "en": "How are yin and yang spread across your profile?"},
 "compare": {
  "de": "Dein Sternzeichen kennst du. Welches Element steht in deinem Saju daneben?",
  "es": "Tu signo ya lo conoces. ¿Qué elemento lo acompaña en tu Saju?",
  "fr": "Vous connaissez votre signe. Quel élément l'accompagne dans votre Saju ?",
  "en": "You know your sign. Which element sits beside it in your Saju?"},
 "pair": {
  "de": "Wie passt ihr zusammen? Tierzeichen und Element geben einen ersten Eindruck.",
  "es": "¿Cómo encajáis? El animal y el elemento dan una primera impresión.",
  "fr": "Comment vous accordez-vous ? L'animal et l'élément donnent une première impression.",
  "en": "How do you two match? Animal and element give a first impression."},
 "gapja": {
  "de": "Welches Jahrespaar im 60er-Zyklus ist dein Geburtsjahr?",
  "es": "¿Qué pareja del ciclo de 60 es tu año de nacimiento?",
  "fr": "Quelle paire du cycle de 60 est votre année de naissance ?",
  "en": "Which pair of the 60-year cycle is your birth year?"},
}
GROUP = {"sternzeichen-saju": "compare", "seollal": "date", "neujahr-2027": "date", "feuer-schaf": "date", "horoskop-2027": "horoskop", "tierzeichen": "zodiac",
         "ddi": "zodiac", "fuenf-elemente": "elements", "vier-saeulen": "pillars", "ilju": "pillars",
         "saju-bazi": "pillars", "yin-yang": "yinyang", "gapja": "gapja", "paar": "pair"}
STYLE = 'style="margin:18px 0 6px;padding:12px 16px;background:#F3EEE4;border:1px solid #E4DCCF;border-radius:10px;font-size:15px;line-height:1.5"'
OLD = re.compile(r'\n  ' + re.escape(MARK) + r'<p class="cta-top".*?</p>', re.S)
for lang, (d, home) in DIRS.items():
    n = 0
    for f in sorted((ROOT / d).glob("*.html")):
        t = f.read_text(encoding="utf-8")
        if t.count('<div class="cta">') != 1:
            continue
        m = re.search(r'<a class="btn" href="[^"?]*\?src=cta-([^"&]+)"', t)
        if not m:
            continue
        key, _, frag = m.group(1).partition("#")
        frag = ("#" + frag) if frag else ""
        grp = GROUP.get(key, "animal")
        t0 = OLD.sub("", t)
        lead = re.search(r'<p class="lead">.*?</p>', t0, re.S)
        if not lead:
            continue
        txt = Q[grp][lang] + " " + SUF[lang]
        box = (f'\n  {MARK}<p class="cta-top" {STYLE}>{txt} '
               f'<a href="{home}?src=ctatop-{key}{frag}"><strong>{BTN[lang]} →</strong></a></p>')
        t1 = t0[:lead.end()] + box + t0[lead.end():]
        if t1 != t:
            f.write_text(t1, encoding="utf-8"); n += 1
    print(lang, n)
