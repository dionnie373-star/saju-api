"""친구 궁합 초대(스위치 INVITE_ENABLED=1 일 때만 동작, 꺼져 있으면 모든 경로가 404).

- POST /invite/create      : 내 기둥을 30일 저장하고 초대 링크(/i/<번호>)와 내 결과 링크(/r/<번호>)를 발급
- GET  /i/<번호>           : 친구 화면(생년월일 입력). 서버는 열람을 기록하지 않고, 화면의 JS가 POST /i/<번호>/open 으로 "열림" 1건(날짜별 합계, 개인정보 없음)만 센다.
- POST /i/<번호>/match     : 친구 제출 -> 두 사람 요약. 친구의 생년월일·기둥은 저장하지 않고 요약 1줄만 내 결과에 쌓는다.
- GET  /r/<번호>           : 내 결과 페이지(친구별 요약 목록)
- POST /r/<번호>/delete    : 내 정보와 쌓인 결과 즉시 삭제
링크에는 무작위 번호만 들어가고 생년월일·기둥·이름은 들어가지 않는다. 상대에게 보이는 것은 띠와 원소뿐이다.
"""
import html
import json
import os
import re
import secrets

from flask import Blueprint, Response, abort, jsonify, request

import invite_store

bp = Blueprint("invite_page", __name__)

_TOKEN_RE = re.compile(r"^[A-Za-z0-9_-]{20,64}$")
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
ELEMS = ["wood", "fire", "earth", "metal", "water"]

ANIMALS = {
    "de": ["Ratte", "Ochse", "Tiger", "Hase", "Drache", "Schlange", "Pferd", "Schaf", "Affe", "Hahn", "Hund", "Schwein"],
    "es": ["Rata", "Buey", "Tigre", "Conejo", "Dragón", "Serpiente", "Caballo", "Cabra", "Mono", "Gallo", "Perro", "Cerdo"],
    "fr": ["Rat", "Bœuf", "Tigre", "Lapin", "Dragon", "Serpent", "Cheval", "Chèvre", "Singe", "Coq", "Chien", "Cochon"],
    "en": ["Rat", "Ox", "Tiger", "Rabbit", "Dragon", "Snake", "Horse", "Sheep", "Monkey", "Rooster", "Dog", "Pig"],
}

UI = {
    "de": {
        "home": "/", "privacy": "/datenschutz", "privacy_t": "Datenschutz",
        "pair_href": "/?src=inv-pair#kompatibilitaet", "year_href": "/?src=inv-year",
        "inv_title": "%(animal)s · %(element)s fragt: Wie passen wir zusammen?",
        "share": "Ich bin %(animal)s, Element %(element)s. Wie passen wir zusammen?",
        "intro": "Gib dein Geburtsdatum ein und sieh sofort, wie ihr zusammenpasst. Dein Geburtsdatum wird nicht gespeichert.",
        "who": "%(animal)s · %(element)s fragt dich", "date": "Dein Geburtsdatum", "go": "Passen wir zusammen?",
        "consent": "Dein Freund sieht danach dein Tierzeichen, dein Element und die Einschätzung – nicht dein Geburtsdatum.",
        "you": "Du", "friend": "Dein Freund / deine Freundin", "pattern": "Euer Muster", "counts": "%(c)s Verbindungen · %(f)s Abstimmungspunkte",
        "again": "Auch mit jemand anderem vergleichen", "bad": "Bitte prüfe das Geburtsdatum.", "full": "Dieser Link hat sein Limit erreicht.",
        "err": "Es ist ein Fehler aufgetreten. Bitte versuche es später erneut.", "wait": "Einen Moment …",
        "tagline": "Koreanisches Saju – kostenlos, ohne E-Mail", "cta_profile": "Mein kostenloses Profil ansehen", "profile_href": "/?src=inv-profile", "brand_href": "/?src=inv-brand", "og_img": "/images/og-image.jpg", "year": "Mein Jahr 2027 lesen – 9,90 €", "pair": "Paar-Check – 9,90 €",
        "rel": {"same": "Gleiches Element: nach der Tradition versteht ihr euch oft ohne viele Worte.",
                "support": "Die Elemente nähren einander: nach der Tradition stärkt das eine das andere.",
                "tension": "Die Elemente fordern sich heraus: nach der Tradition braucht es hier etwas mehr Abstimmung – dafür könnt ihr viel voneinander lernen."},
        "r_title": "Deine Freundes-Ergebnisse", "r_empty": "Noch niemand hat den Link genutzt. Schick ihn an einen Freund oder eine Freundin.",
        "r_note": "Hier erscheinen nur Tierzeichen, Element und eine kurze Einschätzung – keine Geburtsdaten. Gespeichert für 30 Tage.",
        "r_link": "Dein Einladungslink", "r_copy": "Link kopieren", "r_copied": "Kopiert", "r_del": "Meine Daten jetzt löschen",
        "r_del2": "Wirklich löschen? Noch einmal tippen.", "r_deleted": "Gelöscht. Dein Link funktioniert nicht mehr.",
    },
    "es": {
        "home": "/", "privacy": "/privacidad", "privacy_t": "Privacidad",
        "pair_href": "/?src=inv-pair#compatibilidad", "year_href": "/?src=inv-year",
        "inv_title": "%(animal)s · %(element)s pregunta: ¿cómo encajamos?",
        "share": "Soy %(animal)s, elemento %(element)s. ¿Cómo encajamos?",
        "intro": "Escribe tu fecha de nacimiento y mira al instante cómo encajáis. Tu fecha de nacimiento no se guarda.",
        "who": "%(animal)s · %(element)s te pregunta", "date": "Tu fecha de nacimiento", "go": "¿Encajamos?",
        "consent": "Tu amigo verá después tu animal, tu elemento y la valoración, no tu fecha de nacimiento.",
        "you": "Tú", "friend": "Tu amigo o amiga", "pattern": "Vuestro patrón", "counts": "%(c)s conexiones · %(f)s puntos por afinar",
        "again": "Comparar también con otra persona", "bad": "Comprueba la fecha de nacimiento.", "full": "Este enlace ha llegado a su límite.",
        "err": "Se produjo un error. Inténtalo de nuevo más tarde.", "wait": "Un momento …",
        "tagline": "Saju coreano: gratis, sin correo", "cta_profile": "Ver mi perfil gratis", "profile_href": "/?src=inv-profile", "brand_href": "/?src=inv-brand", "og_img": "/images/og-image-es.jpg", "year": "Leer mi año 2027 – 9,90 €", "pair": "Test de pareja – 9,90 €",
        "rel": {"same": "Mismo elemento: según la tradición, suelen entenderse sin muchas palabras.",
                "support": "Los elementos se nutren entre sí: según la tradición, uno refuerza al otro.",
                "tension": "Los elementos se desafían: según la tradición, hace falta algo más de entendimiento, y pueden aprender mucho el uno del otro."},
        "r_title": "Resultados de tus amigos", "r_empty": "Todavía nadie ha usado el enlace. Envíaselo a un amigo o una amiga.",
        "r_note": "Aquí solo aparecen el animal, el elemento y una breve valoración, sin fechas de nacimiento. Se guarda 30 días.",
        "r_link": "Tu enlace de invitación", "r_copy": "Copiar enlace", "r_copied": "Copiado", "r_del": "Borrar mis datos ahora",
        "r_del2": "¿Seguro? Pulsa otra vez.", "r_deleted": "Borrado. Tu enlace ya no funciona.",
    },
    "fr": {
        "home": "/", "privacy": "/confidentialite", "privacy_t": "Confidentialité",
        "pair_href": "/?src=inv-pair#compatibilite", "year_href": "/?src=inv-year",
        "inv_title": "%(animal)s · %(element)s demande : comment s'accorde-t-on ?",
        "share": "Je suis %(animal)s, élément %(element)s. Comment s'accorde-t-on ?",
        "intro": "Indiquez votre date de naissance et voyez tout de suite comment vous vous accordez. Votre date de naissance n'est pas enregistrée.",
        "who": "%(animal)s · %(element)s vous demande", "date": "Votre date de naissance", "go": "On s'accorde ?",
        "consent": "Votre ami·e verra ensuite votre animal, votre élément et l'évaluation, pas votre date de naissance.",
        "you": "Vous", "friend": "Votre ami·e", "pattern": "Votre schéma", "counts": "%(c)s connexions · %(f)s points à ajuster",
        "again": "Comparer aussi avec quelqu'un d'autre", "bad": "Vérifiez la date de naissance.", "full": "Ce lien a atteint sa limite.",
        "err": "Une erreur est survenue. Réessayez plus tard.", "wait": "Un instant …",
        "tagline": "Saju coréen : gratuit, sans e-mail", "cta_profile": "Voir mon profil gratuit", "profile_href": "/?src=inv-profile", "brand_href": "/?src=inv-brand", "og_img": "/images/og-image-fr.jpg", "year": "Lire mon année 2027 – 9,90 €", "pair": "Test de couple – 9,90 €",
        "rel": {"same": "Même élément : selon la tradition, vous vous comprenez souvent sans beaucoup de mots.",
                "support": "Les éléments se nourrissent : selon la tradition, l'un renforce l'autre.",
                "tension": "Les éléments se défient : selon la tradition, il faut un peu plus d'ajustement, mais vous avez beaucoup à apprendre l'un de l'autre."},
        "r_title": "Les résultats de vos amis", "r_empty": "Personne n'a encore utilisé le lien. Envoyez-le à un ami ou une amie.",
        "r_note": "Seuls l'animal, l'élément et une courte évaluation apparaissent ici, sans date de naissance. Conservé 30 jours.",
        "r_link": "Votre lien d'invitation", "r_copy": "Copier le lien", "r_copied": "Copié", "r_del": "Supprimer mes données maintenant",
        "r_del2": "Vraiment ? Appuyez encore une fois.", "r_deleted": "Supprimé. Votre lien ne fonctionne plus.",
    },
    "en": {
        "home": "/", "privacy": "/en/privacy", "privacy_t": "Privacy",
        "pair_href": "/?src=inv-pair#compatibility", "year_href": "/?src=inv-year",
        "inv_title": "%(animal)s · %(element)s asks: how do we match?",
        "share": "I'm a %(element)s %(animal)s. How do we match?",
        "intro": "Enter your birth date and see right away how you two match. Your birth date is not stored.",
        "who": "%(animal)s · %(element)s is asking you", "date": "Your birth date", "go": "Do we match?",
        "consent": "Your friend will then see your animal, your element and the summary, not your birth date.",
        "you": "You", "friend": "Your friend", "pattern": "Your pattern", "counts": "%(c)s connections · %(f)s points to tune",
        "again": "Compare with someone else too", "bad": "Please check the birth date.", "full": "This link has reached its limit.",
        "err": "Something went wrong. Please try again later.", "wait": "One moment …",
        "tagline": "Korean Saju, free, no email", "cta_profile": "See my free profile", "profile_href": "/?src=inv-profile", "brand_href": "/?src=inv-brand", "og_img": "/images/og-image-en.jpg", "year": "Read my 2027 – $10", "pair": "Couple Check – $10",
        "rel": {"same": "Same element: by tradition, you often understand each other without many words.",
                "support": "The elements nourish each other: by tradition, one strengthens the other.",
                "tension": "The elements challenge each other: by tradition, this pairing needs a little more tuning, and you can learn a lot from each other."},
        "r_title": "Your friends' results", "r_empty": "Nobody has used the link yet. Send it to a friend.",
        "r_note": "Only animal, element and a short summary appear here, no birth dates. Stored for 30 days.",
        "r_link": "Your invite link", "r_copy": "Copy link", "r_copied": "Copied", "r_del": "Delete my data now",
        "r_del2": "Really? Tap once more.", "r_deleted": "Deleted. Your link no longer works.",
    },
}
DEFAULT_CITY = {"de": "Berlin", "fr": "Paris", "es": "Madrid", "en": "London"}


def enabled():
    """INVITE_ENABLED: 1(모든 사이트) 또는 켤 사이트 목록(예: es 또는 es,de). 비어 있으면 꺼짐."""
    v = os.environ.get("INVITE_ENABLED", "").strip().lower()
    if v in ("1", "true", "yes", "on", "all"):
        return True
    langs = {x.strip() for x in v.split(",") if x.strip()}
    return bool(langs & set(UI)) and _host_lang() in langs


def _guard():
    if not enabled():
        abort(404)


def _host_lang():
    import app as _a
    if _a._is_one_host():
        return "en"
    if _a._is_fr_host():
        return "fr"
    if _a._is_es_host():
        return "es"
    return "de"


def _lang_of(payload):
    lang = str((payload or {}).get("lang") or "").strip().lower()
    return lang if lang in UI else _host_lang()


def _json():
    try:
        p = request.get_json(force=True, silent=False) or {}
    except Exception:
        return None
    return p if isinstance(p, dict) else None


def _noindex(resp):
    resp.headers["X-Robots-Tag"] = "noindex, nofollow"
    resp.headers["Referrer-Policy"] = "no-referrer"
    resp.headers["Cache-Control"] = "no-store"
    return resp


def _animal_element(calc):
    """calc -> (띠 번호 0~11, 원소 키). 띠는 연주(입춘 기준) 지지, 원소는 연주 천간 원소."""
    import profile_view
    yp = calc["pillars"]["year"]
    hanja = (yp.get("hanja") or "")
    animal = BRANCHES.index(hanja[1])
    return animal, profile_view.ELEM_KEY[yp["cheon_gan_element"]]


def relation(el_a, el_b):
    d = (ELEMS.index(el_b) - ELEMS.index(el_a)) % 5
    return "same" if d == 0 else ("support" if d in (1, 4) else "tension")


def _calc_for(payload, lang):
    """생년월일 1명 계산. 실패 시 None."""
    import app as _a
    date = str(payload.get("birth_date") or "")
    if not (date[:4].isdigit() and 1900 <= int(date[:4]) <= 2100):
        return None
    time_ = str(payload.get("birth_time") or "")[:8]
    city = str(payload.get("birth_city") or "").strip()[:100] or DEFAULT_CITY[lang]
    try:
        return _a.run_calculation({"birth_date": date, "birth_time": time_, "birth_city": city,
                                   "lang": lang, "target_years": [2026, 2027]})
    except _a.CalcError:
        return None


def _site(lang):
    return lang if lang in ("en", "fr", "es") else "de"


def _event(ev, lang):
    try:
        from flask import request as _rq
        if _rq.headers.get("X-Palja-Test") == "1":   # 운영자 점검 요청은 집계하지 않는다
            return
        import orders_store
        orders_store.record_event("inv", ev, _site(lang))
    except Exception:
        pass


def _names(lang, animal, element):
    import typen
    return ANIMALS[lang][animal], typen.EL_NAME[lang][element]


_COUNT_WORDS = {
    "de": (("Verbindung", "Verbindungen"), ("Abstimmungspunkt", "Abstimmungspunkte")),
    "es": (("conexión", "conexiones"), ("punto por afinar", "puntos por afinar")),
    "fr": (("connexion", "connexions"), ("point à ajuster", "points à ajuster")),
    "en": (("connection", "connections"), ("point to tune", "points to tune")),
}


def _counts(lang, c, f):
    """Count line with correct singular/plural."""
    (c1, cn), (f1, fn) = _COUNT_WORDS.get(lang, _COUNT_WORDS["en"])
    return "%d %s · %d %s" % (c, c1 if c == 1 else cn, f, f1 if f == 1 else fn)


# ---- 공유 카드(궁합 결과 이미지) + 친구 화면 추가 문구 -------------------------------------
_CARD = {
    "de": {"head": "Unser Saju-Check", "hook": "Und ihr beide?", "host": "palja.de", "note": "Zur Unterhaltung und als Orientierung"},
    "es": {"head": "Nuestro test Saju", "hook": "¿Y vosotros?", "host": "palja.es", "note": "Para entretenimiento y reflexión"},
    "fr": {"head": "Notre test Saju", "hook": "Et vous deux ?", "host": "palja.fr", "note": "Pour le plaisir et la réflexion"},
    "en": {"head": "Our Saju check", "hook": "And you two?", "host": "palja.one", "note": "For entertainment and personal orientation"},
}
_X = {
    "de": {"save_pair": "Ergebnis als Bild speichern", "own_title": "Deine Elemente-Karte", "own_save": "Karte speichern",
           "own_copy": "Link kopieren", "copied": "Kopiert", "own_note": "Der Link zeigt nur die Verteilung deiner fünf Elemente, keine Daten."},
    "es": {"save_pair": "Guardar el resultado como imagen", "own_title": "Tu tarjeta de elementos", "own_save": "Guardar la tarjeta",
           "own_copy": "Copiar enlace", "copied": "Copiado", "own_note": "El enlace solo muestra la distribución de tus cinco elementos, sin datos personales."},
    "fr": {"save_pair": "Enregistrer le résultat en image", "own_title": "Votre carte des éléments", "own_save": "Enregistrer la carte",
           "own_copy": "Copier le lien", "copied": "Copié", "own_note": "Le lien montre seulement la répartition de vos cinq éléments, sans données personnelles."},
    "en": {"save_pair": "Save the result as an image", "own_title": "Your element card", "own_save": "Save the card",
           "own_copy": "Copy link", "copied": "Copied", "own_note": "The link only shows the spread of your five elements, no personal data."},
}
_REL_KEYS = ["same", "support", "tension"]
_CARD_RE = re.compile(r"^[0-9ab][0-4][0-9ab][0-4][0-2][0-9][0-9]$")


def _card_code(a_animal, a_el, b_animal, b_el, rel, c, f):
    """두 사람의 띠·원소·관계·개수만 담은 7자리 코드. 생년월일은 들어가지 않는다."""
    ch = "0123456789ab"
    return "%s%d%s%d%d%d%d" % (ch[a_animal], ELEMS.index(a_el), ch[b_animal], ELEMS.index(b_el),
                               _REL_KEYS.index(rel), min(9, max(0, int(c))), min(9, max(0, int(f))))


def _parse_card(code):
    if not _CARD_RE.match(code or ""):
        return None
    ch = "0123456789ab"
    return {"a_animal": ch.index(code[0]), "a_el": ELEMS[int(code[1])], "b_animal": ch.index(code[2]),
            "b_el": ELEMS[int(code[3])], "rel": _REL_KEYS[int(code[4])], "c": int(code[5]), "f": int(code[6])}


_PNG_CACHE = {}


def _friend_png(code, lang):
    key = (code, lang)
    if key not in _PNG_CACHE:
        import share_card
        p = _parse_card(code)
        t = UI[lang]
        an, en = _names(lang, p["a_animal"], p["a_el"])
        bn, bn_el = _names(lang, p["b_animal"], p["b_el"])
        d = dict(_CARD[lang])
        d.update({"a_name": "%s · %s" % (an, en), "a_el": p["a_el"], "b_name": "%s · %s" % (bn, bn_el), "b_el": p["b_el"],
                  "rel": t["rel"][p["rel"]], "counts": _counts(lang, p["c"], p["f"])})
        if len(_PNG_CACHE) > 300:
            _PNG_CACHE.clear()
        _PNG_CACHE[key] = share_card.render_friend_card(d)
    return _PNG_CACHE[key]


@bp.route("/v/<code>.png", methods=["GET"])
def friend_card_png(code):
    _guard()
    if not _parse_card(code):
        abort(404)
    resp = Response(_friend_png(code, _host_lang()), mimetype="image/png")
    resp.headers["Cache-Control"] = "public, max-age=86400"
    return _noindex(resp)


def _own_code(side):
    """친구 본인의 원소 카드 코드(/t/<code>): 오행 개수와 일간 원소만. 실패하면 빈 문자열."""
    try:
        import share_page
        counts = {c["key"]: c["n"] for c in side["counts"]}
        code = share_page.make_code(counts, side["day_key"])
        return code if share_page.parse_code(code) else ""
    except Exception:
        return ""


@bp.route("/invite/config", methods=["GET"])
def config():
    resp = jsonify({"enabled": enabled()})
    resp.headers["Cache-Control"] = "no-store"
    return resp


@bp.route("/invite/create", methods=["POST"])
def create():
    _guard()
    import app as _a
    payload = _json()
    if payload is None:
        return jsonify({"ok": False, "error": "bad json"}), 400
    lang = _lang_of(payload)
    t = UI[lang]
    if _a._rate_limited("invite_create_ip", _a._client_ip(), max_count=10, window_seconds=3600):
        return jsonify({"ok": False, "error": _a._msg("too_many", lang)}), 429
    calc = _calc_for(payload, lang)
    if calc is None:
        return jsonify({"ok": False, "error": t["bad"]}), 400
    animal, element = _animal_element(calc)
    invite_token = secrets.token_urlsafe(24)
    owner_token = secrets.token_urlsafe(24)
    try:
        invite_store.sweep()
        invite_store.create(invite_token, owner_token, calc, lang, animal, element)
    except Exception:
        return jsonify({"ok": False, "error": t["err"]}), 500
    an, en = _names(lang, animal, element)
    host = (request.host or "").split(":")[0]
    _event("invite_create", lang)
    if payload.get("chain"):
        _event("invite_chain", lang)
    return _noindex(jsonify({
        "ok": True,
        "invite_url": "https://%s/i/%s" % (host, invite_token),
        "result_url": "https://%s/r/%s" % (host, owner_token),
        "share_text": t["share"] % {"animal": an, "element": en},
    }))


def _page(lang, title, body, extra_head="", script=""):
    e = html.escape
    return """<!doctype html>
<html lang="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s – Palja</title><meta name="robots" content="noindex,nofollow"><meta name="referrer" content="no-referrer">
%s
<style>
@font-face{font-family:'Fraunces';src:url('/assets/fonts/Fraunces-SemiBold.ttf');font-display:swap}
@font-face{font-family:'Work Sans';src:url('/assets/fonts/WorkSans-Regular.ttf');font-display:swap}
body{margin:0;background:#FAF7F1;color:#211D1A;font-family:'Work Sans',sans-serif;line-height:1.6}
main{max-width:520px;margin:0 auto;padding:28px 20px 48px}
h1{font-family:'Fraunces',serif;font-weight:600;font-size:26px;line-height:1.25;margin:0 0 12px}
p{margin:0 0 12px;font-size:15.5px;color:#3B3630}
.card{background:#FFFDF9;border:1px solid #E6DFD2;border-radius:12px;padding:18px 20px;margin:0 0 14px}
.small{font-size:13px;color:#6B625A}
input[type=date]{width:100%%;box-sizing:border-box;padding:12px 14px;border:1px solid #D8CFC2;border-radius:8px;font-size:16px;background:#FAF7F1;font-family:inherit}
button,a.btn{display:inline-block;padding:13px 20px;background:#C1442E;color:#fff;border:0;border-radius:8px;font-size:16px;font-weight:600;font-family:inherit;cursor:pointer;text-decoration:none}
button.sec,a.sec{background:#FFFDF9;color:#3B3630;border:1px solid #D8CFC2;font-weight:500}
.row{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px}
.err{color:#A5321F;font-size:14px;margin:8px 0 0}
footer{margin-top:28px;font-size:13px}
.brand{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:0 0 20px}
.brand a{display:flex;align-items:center;gap:8px;color:#211D1A;text-decoration:none;font-family:'Fraunces',serif;font-weight:600;letter-spacing:.08em;font-size:17px}
.brand .small{margin:0}footer a{color:#6B625A}
</style></head><body><main>%s
<footer><a href="%s">%s</a></footer></main>%s</body></html>""" % (
        lang, e(title), extra_head, body, e(UI[lang]["privacy"]), e(UI[lang]["privacy_t"]), script)


def _js(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


@bp.route("/i/<token>", methods=["GET"])
def friend_page(token):
    _guard()
    if not _TOKEN_RE.match(token):
        abort(404)
    inv = invite_store.get_by_invite(token)
    if not inv:
        abort(404)
    lang = _host_lang()
    t = UI[lang]
    an, en = _names(lang, inv["animal"], inv["element"])
    who = t["who"] % {"animal": an, "element": en}
    title = t["inv_title"] % {"animal": an, "element": en}
    e = html.escape
    host = request.host
    head = ('<meta property="og:title" content="%s"><meta property="og:description" content="%s">'
            '<meta property="og:type" content="website"><meta property="og:site_name" content="Palja">'
            '<meta property="og:image" content="https://%s%s"><meta name="twitter:card" content="summary_large_image">'
            ) % (e(title, quote=True), e(t["intro"], quote=True), e(host, quote=True), t["og_img"])
    body = """<div class="brand"><a href="%s"><img src="/favicon.svg" alt="" width="22" height="22">PALJA</a><span class="small">%s</span></div>
<h1>%s</h1><p>%s</p>
<form id="f" class="card"><label for="d" class="small">%s</label><div style="height:6px"></div>
<input id="d" type="date" required min="1900-01-01" max="2100-12-31"><div style="height:10px"></div>
<button type="submit" id="go">%s</button><p class="small" style="margin:10px 0 0">%s</p><p class="err" id="e" style="display:none"></p></form>
<div id="res" style="display:none"></div>""" % (e(t["brand_href"], quote=True), e(t["tagline"]), e(who), e(t["intro"]), e(t["date"]), e(t["go"]), e(t["consent"]))
    cfg = {"token": token, "lang": lang, "t": {k: t[k] for k in ("you", "friend", "pattern", "again", "year", "pair", "pair_href",
                                                             "year_href", "wait", "err", "cta_profile", "profile_href")}, "x": _X[lang]}
    script = ('<script>window.PALJA_INV=%s;</script><script src="/assets/theme/invite.js?v=5"></script>'
              '<script>(function(){var C=window.PALJA_INV,f=document.getElementById("f"),err=document.getElementById("e"),'
              'res=document.getElementById("res"),go=document.getElementById("go"),bd="";'
              'function say(m){err.textContent=m;err.style.display=m?"block":"none"}'
              'function card(h,p){var c=document.createElement("div");c.className="card";var a=document.createElement("b");a.textContent=h;'
              'c.appendChild(a);var x=document.createElement("p");x.style.margin="6px 0 0";x.textContent=p;c.appendChild(x);return c}'
              'f.addEventListener("submit",function(ev){ev.preventDefault();say("");bd=document.getElementById("d").value;if(!bd)return;'
              'go.disabled=true;go.textContent=C.t.wait;'
              'fetch("/i/"+C.token+"/match",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({birth_date:bd,lang:C.lang})})'
              '.then(function(r){return r.json()}).then(function(d){go.disabled=false;go.textContent=f.dataset.go||go.textContent;'
              'if(!d.ok){say(d.error||C.t.err);return}'
              'f.style.display="none";res.textContent="";res.style.display="block";'
              'res.appendChild(card(C.t.you,d.you));res.appendChild(card(C.t.friend,d.inviter));'
              'res.appendChild(card(C.t.pattern,d.pattern));var cl=document.createElement("p");cl.className="small";cl.textContent=d.counts+" — "+d.rel;res.appendChild(cl);'
              'var pa=document.createElement("a");pa.className="btn";pa.style.cssText="display:block;text-align:center;margin:6px 0 14px";pa.href=C.t.profile_href;pa.textContent=C.t.cta_profile;res.appendChild(pa);'
              'function rw(){var r=document.createElement("div");r.className="row";return r}'
              'function bt(t,c,fn){var x=document.createElement("button");x.type="button";x.className=c;x.textContent=t;x.addEventListener("click",fn);return x}'
              'function dl(u,n){fetch(u).then(function(r){return r.blob()}).then(function(bl){var a=document.createElement("a");a.href=URL.createObjectURL(bl);a.download=n;'
              'document.body.appendChild(a);a.click();document.body.removeChild(a);setTimeout(function(){URL.revokeObjectURL(a.href)},4000)}).catch(function(){say(C.t.err)})}'
              'if(d.pair_png){var r1=rw();r1.appendChild(bt(C.x.save_pair,"sec",function(){dl(d.pair_png,"palja-saju-check.png")}));res.appendChild(r1)}'
              'if(d.own_code){var oc=document.createElement("div");oc.className="card";oc.style.marginTop="18px";var ot=document.createElement("b");ot.textContent=C.x.own_title;oc.appendChild(ot);'
              'var im=document.createElement("img");im.src="/t/"+d.own_code+".png";im.alt="";im.style.cssText="display:block;width:220px;max-width:60%%;height:auto;margin:10px 0;border-radius:8px";oc.appendChild(im);'
              'var r2=rw();r2.appendChild(bt(C.x.own_save,"sec",function(){dl("/t/"+d.own_code+".png","palja-elemente.png")}));'
              'var cpb=bt(C.x.own_copy,"sec",function(){var u=location.origin+"/t/"+d.own_code;if(navigator.clipboard){navigator.clipboard.writeText(u).then(function(){cpb.textContent=C.x.copied})}});'
              'r2.appendChild(cpb);oc.appendChild(r2);var on=document.createElement("p");on.className="small";on.style.margin="10px 0 0";on.textContent=C.x.own_note;oc.appendChild(on);res.appendChild(oc)}'
              'var b=document.createElement("button");b.className="sec";b.style.marginTop="6px";b.textContent=C.t.again;res.appendChild(b);var box=document.createElement("div");res.appendChild(box);'
              'b.addEventListener("click",function(){b.disabled=true;window.PaljaInvite.create({birth_date:bd,lang:C.lang,chain:true},function(r){'
              'b.style.display="none";if(r&&r.ok){window.PaljaInvite.renderLinks(box,r)}else{say((r&&r.error)||C.t.err)}})});'
              'var l=document.createElement("div");l.className="row";[["year_href","year"],["pair_href","pair"]].forEach(function(k){'
              'var a=document.createElement("a");a.className="btn sec";a.href=C.t[k[0]];a.textContent=C.t[k[1]];l.appendChild(a)});res.appendChild(l)})'
              '.catch(function(){go.disabled=false;say(C.t.err)})});'
              'f.dataset.go=go.textContent;try{fetch("/i/"+C.token+"/open",{method:"POST"})}catch(x){}})();</script>') % _js(cfg)
    resp = Response(_page(lang, title, body, head, script), mimetype="text/html")
    return _noindex(resp)


@bp.route("/i/<token>/open", methods=["POST"])
def opened(token):
    """친구 화면이 실제 브라우저에서 열렸다는 표시(JS가 보냄). 링크 미리보기 봇은 JS를 실행하지 않아 세지 않는다. 개인정보 없음."""
    _guard()
    if not _TOKEN_RE.match(token) or not invite_store.get_by_invite(token):
        abort(404)
    _event("invite_open", _host_lang())
    return _noindex(Response(status=204))


@bp.route("/i/<token>/match", methods=["POST"])
def match(token):
    _guard()
    import app as _a
    import compat_preview
    if not _TOKEN_RE.match(token):
        abort(404)
    payload = _json()
    if payload is None:
        return jsonify({"ok": False, "error": "bad json"}), 400
    lang = _lang_of(payload)
    t = UI[lang]
    inv = invite_store.get_by_invite(token)
    if not inv:
        abort(404)
    if _a._rate_limited("invite_match_ip", _a._client_ip(), max_count=20, window_seconds=3600):
        return jsonify({"ok": False, "error": _a._msg("too_many", lang)}), 429
    calc = _calc_for(payload, lang)
    if calc is None:
        return jsonify({"ok": False, "error": t["bad"]}), 400
    f_animal, f_el = _animal_element(calc)
    pv = compat_preview.build(inv["calc"], calc, lang)
    rel = relation(inv["element"], f_el)
    fa, fe = _names(lang, f_animal, f_el)
    ia, ie = _names(lang, inv["animal"], inv["element"])
    summary = {"animal": f_animal, "element": f_el, "rel": rel, "pattern": pv["pattern_name"],
               "c": pv["n_connections"], "f": pv["n_frictions"], "lang": lang}
    if not invite_store.add_match(token, summary):
        return jsonify({"ok": False, "error": t["full"]}), 429
    _event("invite_match", lang)
    return _noindex(jsonify({
        "ok": True,
        "you": "%s · %s" % (fa, fe), "inviter": "%s · %s" % (ia, ie),
        "pattern": pv["pattern_name"], "rel": t["rel"][rel],
        "counts": _counts(lang, pv["n_connections"], pv["n_frictions"]),
        "pair_png": "/v/%s.png" % _card_code(inv["animal"], inv["element"], f_animal, f_el, rel,
                                              pv["n_connections"], pv["n_frictions"]),
        "own_code": _own_code(pv["b"]),
    }))


@bp.route("/r/<token>", methods=["GET"])
def my_results(token):
    _guard()
    if not _TOKEN_RE.match(token):
        abort(404)
    got = invite_store.get_by_owner(token)
    if not got:
        abort(404)
    inv, ms = got
    lang = _host_lang()
    t = UI[lang]
    e = html.escape
    host = (request.host or "").split(":")[0]
    invite_url = "https://%s/i/%s" % (host, inv["invite"])
    items = ""
    for m in ms:
        try:
            a, el = _names(lang, int(m["animal"]), m["element"])
            items += '<div class="card"><b>%s · %s</b><p style="margin:6px 0 0">%s</p><p class="small" style="margin:4px 0 0">%s · %s</p></div>' % (
                e(a), e(el), e(t["rel"].get(m.get("rel"), "")), e(str(m.get("pattern", ""))),
                e(_counts(lang, int(m.get("c", 0)), int(m.get("f", 0)))))
        except (KeyError, ValueError, TypeError):
            continue
    if not items:
        items = '<p>%s</p>' % e(t["r_empty"])
    body = """<h1>%s</h1><p class="small">%s</p>%s
<div class="card"><b>%s</b><p class="small" style="word-break:break-all;margin:6px 0">%s</p>
<div class="row"><button type="button" class="sec" id="cp">%s</button></div></div>
<div class="row"><button type="button" class="sec" id="del">%s</button></div><p id="m" class="small"></p>""" % (
        e(t["r_title"]), e(t["r_note"]), items, e(t["r_link"]), e(invite_url), e(t["r_copy"]), e(t["r_del"]))
    script = ('<script>(function(){var u=%s,t=%s,tok=%s;var cp=document.getElementById("cp"),d=document.getElementById("del"),m=document.getElementById("m"),s=0;'
              'cp.addEventListener("click",function(){if(navigator.clipboard){navigator.clipboard.writeText(u).then(function(){cp.textContent=t.copied})}});'
              'd.addEventListener("click",function(){if(!s){s=1;d.textContent=t.del2;return}'
              'fetch("/r/"+tok+"/delete",{method:"POST"}).then(function(){document.querySelector("main").textContent=t.deleted})})})();</script>') % (
        _js(invite_url), _js({"copied": t["r_copied"], "del2": t["r_del2"], "deleted": t["r_deleted"]}), _js(token))
    resp = Response(_page(lang, t["r_title"], body, "", script), mimetype="text/html")
    return _noindex(resp)


@bp.route("/r/<token>/delete", methods=["POST"])
def delete(token):
    _guard()
    if not _TOKEN_RE.match(token):
        abort(404)
    ok = invite_store.delete_by_owner(token)
    return _noindex(jsonify({"ok": bool(ok)}))
