#!/usr/bin/env python3
"""Adds a compact CTA right after the lead paragraph of every guide page (idempotent).
Post-processing step like enrich_*.py: re-run after build_guides.py / build_zodiac_pages*.py."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent / "static_site"
MARK = "<!--top-cta-->"
T = {
 "de": ("wissen", "/", "Neugierig auf dein eigenes Profil? Dein Geburtsdatum genügt, kostenlos und ohne E-Mail.", "Mein Profil ansehen"),
 "es": ("es/guias", "/es/", "¿Curiosidad por tu propio perfil? Basta tu fecha de nacimiento, gratis y sin correo.", "Ver mi perfil"),
 "fr": ("fr/guides", "/fr/", "Envie de voir votre propre profil ? Votre date de naissance suffit, gratuit et sans e-mail.", "Voir mon profil"),
 "en": ("en/guides", "/en/", "Curious about your own profile? Your birth date is enough, free and no email needed.", "See my profile"),
}
STYLE = 'style="margin:18px 0 6px;padding:12px 16px;background:#F3EEE4;border:1px solid #E4DCCF;border-radius:10px;font-size:15px;line-height:1.5"'
for lang, (d, home, txt, btn) in T.items():
    n = 0
    for f in sorted((ROOT / d).glob("*.html")):
        t = f.read_text(encoding="utf-8")
        if MARK in t or t.count('<div class="cta">') != 1:
            continue
        m = re.search(r'<a class="btn" href="[^"?]*\?src=cta-([^"&]+)"', t)
        lead = re.search(r'<p class="lead">.*?</p>', t, re.S)
        if not m or not lead:
            continue
        box = (f'\n  {MARK}<p class="cta-top" {STYLE}>{txt} '
               f'<a href="{home}?src=ctatop-{m.group(1)}"><strong>{btn} →</strong></a></p>')
        t = t[:lead.end()] + box + t[lead.end():]
        f.write_text(t, encoding="utf-8"); n += 1
    print(lang, n)
