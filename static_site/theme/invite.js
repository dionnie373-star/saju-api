/* Freundes-Einladung: Button im kostenlosen Ergebnis + gemeinsame Link-Anzeige (auch von /i/<token> genutzt).
   Erscheint nur, wenn der Server INVITE_ENABLED=1 meldet. Das Geburtsdatum wird nur zur Berechnung gesendet. */
(function () {
  var S = {
    de: { title: 'Neugierig, wie ihr zusammenpasst?', btn: 'Mit Freund:in vergleichen',
      consent: 'Wer den Link öffnet, sieht dein Tierzeichen und dein Element – nicht dein Geburtsdatum.',
      wait: 'Einen Moment …', err: 'Es ist ein Fehler aufgetreten. Bitte versuche es später erneut.',
      invite: 'Dein Einladungslink', share: 'Teilen', copy: 'Link kopieren', copied: 'Kopiert',
      own: 'Deine Ergebnisseite – nur für dich. Speichere diesen Link: Die Ergebnisse deiner Freunde erscheinen dort (30 Tage gültig).', open: 'Ergebnisseite öffnen' },
    es: { title: '¿Curiosidad por saber cómo encajáis?', btn: 'Comparar con un amigo',
      consent: 'Quien abra el enlace verá tu animal y tu elemento, no tu fecha de nacimiento.',
      wait: 'Un momento …', err: 'Se produjo un error. Inténtalo de nuevo más tarde.',
      invite: 'Tu enlace de invitación', share: 'Compartir', copy: 'Copiar enlace', copied: 'Copiado',
      own: 'Tu página de resultados, solo para ti. Guarda este enlace: allí aparecerán los resultados de tus amigos (válido 30 días).', open: 'Abrir resultados' },
    fr: { title: 'Curieux·se de savoir comment vous vous accordez ?', btn: 'Comparer avec un·e ami·e',
      consent: 'Toute personne qui ouvre le lien voit ton animal et ton élément, pas ta date de naissance.',
      wait: 'Un instant …', err: 'Une erreur est survenue. Réessaie plus tard.',
      invite: "Ton lien d'invitation", share: 'Partager', copy: 'Copier le lien', copied: 'Copié',
      own: 'Ta page de résultats, rien que pour toi. Garde ce lien : les résultats de tes amis y apparaîtront (valable 30 jours).', open: 'Ouvrir les résultats' },
    en: { title: 'Curious how you two match?', btn: 'Compare with a friend',
      consent: 'Anyone who opens the link sees your animal and element, not your birth date.',
      wait: 'One moment …', err: 'Something went wrong. Please try again later.',
      invite: 'Your invite link', share: 'Share', copy: 'Copy link', copied: 'Copied',
      own: 'Your results page, just for you. Keep this link: your friends\u2019 results will appear there (valid for 30 days).', open: 'Open results page' }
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
  }

  if ($('resultSection') && $('birthdate')) {
    fetch('/invite/config').then(function (r) { return r.json(); }).then(function (c) { if (c && c.enabled) mount(); }).catch(function () {});
  }
})();
