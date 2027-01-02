/* Freundes-Einladung: Button im kostenlosen Ergebnis + gemeinsame Link-Anzeige (auch von /i/<token> genutzt).
   Erscheint nur, wenn der Server INVITE_ENABLED=1 meldet. Das Geburtsdatum wird nur zur Berechnung gesendet. */
(function () {
  var S = {
    de: { title: 'Neugierig, wie ihr zusammenpasst?', btn: 'Mit Freund:in vergleichen',
      consent: 'Wer den Link öffnet, sieht dein Tierzeichen und dein Element – nicht dein Geburtsdatum.',
      wait: 'Einen Moment …', err: 'Es ist ein Fehler aufgetreten. Bitte versuche es später erneut.',
      invite: 'Dein Einladungslink', share: 'Teilen', threads: 'Auf Threads teilen', copy: 'Link kopieren', copied: 'Kopiert',
      own: 'Deine Ergebnisseite – nur für dich. Speichere diesen Link: Die Ergebnisse deiner Freunde erscheinen dort (30 Tage gültig).', open: 'Ergebnisseite öffnen',
      land: 'Sieh dein kostenloses Ergebnis und vergleiche es mit einem Freund: Geteilt werden nur Tierzeichen und Element, nie dein Geburtsdatum.',
      pairHint: 'Das Geburtsdatum der anderen Person fehlt? Lade sie per Link ein – du siehst ihr Datum nicht, sie nicht deins.', pairBtn: 'Einladungslink erstellen (kostenlos)', need: 'Bitte trage zuerst dein Geburtsdatum ein.' },
    es: { title: '¿Curiosidad por saber cómo encajáis?', btn: 'Comparar con un amigo',
      consent: 'Quien abra el enlace verá tu animal y tu elemento, no tu fecha de nacimiento.',
      wait: 'Un momento …', err: 'Se produjo un error. Inténtalo de nuevo más tarde.',
      invite: 'Tu enlace de invitación', share: 'Compartir', threads: 'Compartir en Threads', copy: 'Copiar enlace', copied: 'Copiado',
      own: 'Tu página de resultados, solo para ti. Guarda este enlace: allí aparecerán los resultados de tus amigos (válido 30 días).', open: 'Abrir resultados',
      land: 'Mira tu resultado gratis y compáralo con un amigo: solo se comparte tu animal y tu elemento, nunca tu fecha de nacimiento.',
      pairHint: '¿No tienes la fecha de la otra persona? Invítala con un enlace: tú no verás su fecha y ella no verá la tuya.', pairBtn: 'Crear enlace de invitación (gratis)', need: 'Escribe primero tu fecha de nacimiento.' },
    fr: { title: 'Curieux·se de savoir comment vous vous accordez ?', btn: 'Comparer avec un·e ami·e',
      consent: 'Toute personne qui ouvre le lien voit votre animal et votre élément, pas votre date de naissance.',
      wait: 'Un instant …', err: 'Une erreur est survenue. Réessayez plus tard.',
      invite: "Votre lien d'invitation", share: 'Partager', threads: 'Partager sur Threads', copy: 'Copier le lien', copied: 'Copié',
      own: 'Votre page de résultats, rien que pour vous. Gardez ce lien : les résultats de vos amis y apparaîtront (valable 30 jours).', open: 'Ouvrir les résultats',
      land: 'Découvrez votre résultat gratuit et comparez-le avec un·e ami·e : seuls votre animal et votre élément sont partagés, jamais votre date de naissance.',
      pairHint: "Vous n'avez pas la date de naissance de l'autre personne ? Invitez-la par lien : vous ne verrez pas sa date, et elle ne verra pas la vôtre.", pairBtn: "Créer un lien d'invitation (gratuit)", need: 'Saisissez d\'abord votre date de naissance.' },
    en: { title: 'Curious how you two match?', btn: 'Compare with a friend',
      consent: 'Anyone who opens the link sees your animal and element, not your birth date.',
      wait: 'One moment …', err: 'Something went wrong. Please try again later.',
      invite: 'Your invite link', share: 'Share', threads: 'Share on Threads', copy: 'Copy link', copied: 'Copied',
      own: 'Your results page, just for you. Keep this link: your friends\u2019 results will appear there (valid for 30 days).', open: 'Open results page',
      land: 'See your free result and compare it with a friend: only your animal and element are shared, never your birth date.',
      pairHint: "Don't have the other person's birth date? Invite them with a link: you won't see theirs and they won't see yours.", pairBtn: 'Create invite link (free)', need: 'Please enter your birth date first.' }
  };
  var lang = (document.documentElement.lang || 'de').slice(0, 2);
  if (!S[lang]) lang = 'de';
  var T = S[lang];

  function mk(tag, css, text) {
    var n = document.createElement(tag);
    if (css) n.style.cssText = css;
    if (text != null) n.textContent = text;
    return n;
  }
  var BTN = 'padding:12px 18px;border-radius:8px;font-size:15px;font-weight:600;font-family:inherit;cursor:pointer;border:1px solid #D8CFC2;background:#FFFDF9;color:#3B3630;';

  function create(data, cb) {
    fetch('/invite/create', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) })
      .then(function (r) { return r.json(); })
      .then(function (d) { cb(d); })
      .catch(function () { cb({ ok: false, error: T.err }); });
  }

  function renderLinks(box, r) {
    box.textContent = '';
    box.appendChild(mk('div', 'font-weight:600;margin:12px 0 6px;', T.invite));
    box.appendChild(mk('div', 'font-size:13px;word-break:break-all;color:#6B625A;margin-bottom:8px;', r.invite_url));
    var row = mk('div', 'display:flex;flex-wrap:wrap;gap:10px;');
    if (navigator.share) {
      var sh = mk('button', BTN + 'background:#C1442E;color:#fff;border-color:#C1442E;', T.share);
      sh.type = 'button';
      sh.addEventListener('click', function () { navigator.share({ text: r.share_text, url: r.invite_url }).catch(function () {}); });
      row.appendChild(sh);
    }
    var th = mk('a', BTN + 'text-decoration:none;display:inline-block;', T.threads);
    th.href = 'https://www.threads.com/intent/post?text=' + encodeURIComponent(r.share_text + ' ' + r.invite_url);
    th.target = '_blank'; th.rel = 'noopener';
    th.addEventListener('click', function () { if (window.paljaEv) window.paljaEv('inv_share_threads'); });
    row.appendChild(th);
    var cp = mk('button', BTN, T.copy);
    cp.type = 'button';
    cp.addEventListener('click', function () {
      var text = r.share_text + ' ' + r.invite_url;
      if (navigator.clipboard) navigator.clipboard.writeText(text).then(function () { cp.textContent = T.copied; });
    });
    row.appendChild(cp);
    box.appendChild(row);
    box.appendChild(mk('div', 'font-size:13px;color:#4A4239;margin:12px 0 6px;line-height:1.5;', T.own));
    var a = mk('a', 'font-size:14px;color:#C1442E;font-weight:600;', T.open);
    a.href = r.result_url;
    box.appendChild(a);
  }

  window.PaljaInvite = { create: create, renderLinks: renderLinks };

  function $(id) { return document.getElementById(id); }

  function mount() {
    var rs = $('resultSection');
    if (!rs || !$('birthdate') || $('invBox')) return;
    var box = mk('div', 'background:#FFFFFF;border:1px solid #E6DFD2;border-radius:12px;padding:18px 20px;display:flex;flex-direction:column;gap:8px;');
    box.id = 'invBox';
    box.appendChild(mk('div', 'font-size:19px;font-weight:500;font-family:Fraunces,serif;', T.title));
    box.appendChild(mk('div', 'font-size:13px;color:#6B625A;line-height:1.5;', T.consent));
    var go = mk('button', BTN + 'align-self:flex-start;background:#C1442E;color:#fff;border-color:#C1442E;', T.btn);
    go.type = 'button';
    var out = mk('div', '');
    go.addEventListener('click', function () {
      go.disabled = true; go.textContent = T.wait;
      var time = $('birthtime') ? $('birthtime').value.trim() : '';
      create({ birth_date: $('birthdate').value.trim(), birth_time: time,
               birth_city: time && $('birthplace') ? $('birthplace').value.trim() : '', lang: lang }, function (r) {
        if (r && r.ok) { go.style.display = 'none'; renderLinks(out, r); }
        else { go.disabled = false; go.textContent = T.btn; out.textContent = ''; out.appendChild(mk('div', 'color:#A5321F;font-size:14px;', (r && r.error) || T.err)); }
      });
    });
    box.appendChild(go);
    box.appendChild(out);
    // 원소 카드 공유 영역 바로 아래(같은 공유 순간). 카드가 없으면 기존 위치(궁합 카드 앞).
    var typ = $('resTyp'), anchor = $('resCompatCard');
    if (typ && typ.parentNode) typ.parentNode.insertBefore(box, typ.nextSibling);
    else if (anchor && anchor.parentNode) anchor.parentNode.insertBefore(box, anchor);
    else rs.appendChild(box);
    // 노출 측정: 초대 박스가 화면에 절반 이상 보이면 한 번만 기록(위치는 바꾸지 않는다).
    try {
      if ('IntersectionObserver' in window) {
        var io = new IntersectionObserver(function (en) {
          if (en[0] && en[0].isIntersecting) { io.disconnect(); if (window.paljaEv) window.paljaEv('inv_box_view'); }
        }, { threshold: 0.5 });
        io.observe(box);
      }
    } catch (e) {}
  }

  // 유입 표시가 '-inv'로 끝나는 방문자(영상·Threads 등)에게만: 폼 카드 안에 한 줄 안내.
  function mountLanding() {
    var src = '';
    try { src = new URLSearchParams(location.search).get('src') || ''; } catch (e) {}
    if (!/-inv$/.test(src) && src.indexOf('inv') !== 0) return;
    var card = $('signupCard');
    if (!card || $('invLand')) return;
    var p = mk('p', 'margin:0;font-size:13.5px;line-height:1.5;color:#4A4239;border-left:3px solid #C1442E;padding:2px 0 2px 10px;', T.land);
    p.id = 'invLand';
    var h = card.querySelector('h2');
    if (h && h.parentNode === card) card.insertBefore(p, h.nextSibling); else card.insertBefore(p, card.firstChild);
  }

  // 커플 궁합 영역: 상대 생년월일을 모를 때 링크로 초대(상대 날짜는 서로 보이지 않는다).
  function mountPair() {
    var a = $('compatDate_a');
    if (!a || $('invPair')) return;
    var sec = a;
    while (sec && !sec.querySelector(':scope > h2')) sec = sec.parentElement;
    if (!sec) return;
    var h = sec.querySelector(':scope > h2');
    var after = h.nextElementSibling || h;
    var box = mk('div', 'width:100%;max-width:480px;display:flex;flex-direction:column;gap:8px;align-items:center;margin:-6px 0 14px;');
    box.id = 'invPair';
    box.appendChild(mk('div', 'font-size:13.5px;line-height:1.5;color:#4A4239;', T.pairHint));
    var go = mk('button', BTN, T.pairBtn);
    go.type = 'button';
    var out = mk('div', 'width:100%;text-align:left;');
    go.addEventListener('click', function () {
      var d = a.value.trim();
      out.textContent = '';
      if (!d) { out.appendChild(mk('div', 'color:#A5321F;font-size:14px;text-align:center;', T.need)); return; }
      go.disabled = true; go.textContent = T.wait;
      create({ birth_date: d, lang: lang }, function (r) {
        if (r && r.ok) { go.style.display = 'none'; renderLinks(out, r); }
        else { go.disabled = false; go.textContent = T.pairBtn; out.appendChild(mk('div', 'color:#A5321F;font-size:14px;text-align:center;', (r && r.error) || T.err)); }
      });
    });
    box.appendChild(go);
    box.appendChild(out);
    // 순서: 두 날짜 칸 다음(상대 날짜를 모를 때 막히는 지점). 내 날짜 칸이 이미 채워진 뒤라 버튼이 바로 동작한다.
    var b = $('compatDate_b'), row = b;
    while (row && !row.contains(a)) row = row.parentElement;
    if (row && row !== a && row.parentNode) {
      box.style.margin = '0';
      row.parentNode.insertBefore(box, row.nextSibling);
    } else {
      after.parentNode.insertBefore(box, after.nextSibling);
    }
  }

  if ($('birthdate')) {
    fetch('/invite/config').then(function (r) { return r.json(); }).then(function (c) {
      if (!c || !c.enabled) return;
      if ($('resultSection')) mount();
      mountLanding();
      mountPair();
    }).catch(function () {});
  }
})();
