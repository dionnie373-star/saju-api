/* Palja "먹(ink)" 테마 — 2026-12-16. 4개 언어 공통.
   무료 결과 맨 위에 방문자의 사주 여덟 글자를 크게(한글 크게, 한자 작게). 첫 화면 한자 표지는 2026-12-16 제거.
   여덟 글자는 기존 #resPillars 카드에서 읽는다(페이지별 render 코드는 건드리지 않음). */
(function () {
  var root = document.documentElement;
  if (!root.classList.contains('ink')) { return; }
  var lang = (root.getAttribute('lang') || 'de').slice(0, 2);
  var T = {
    de: { big: 'Deine acht Zeichen', me: 'Du' },
    fr: { big: 'Tes huit caractères', me: 'Toi' },
    es: { big: 'Tus ocho caracteres', me: 'Tú' },
    en: { big: 'Your eight characters', me: 'You' }
  }[lang] || null;
  if (!T) { return; }
  var KO = { '甲':'갑','乙':'을','丙':'병','丁':'정','戊':'무','己':'기','庚':'경','辛':'신','壬':'임','癸':'계','子':'자','丑':'축','寅':'인','卯':'묘','辰':'진','巳':'사','午':'오','未':'미','申':'신','酉':'유','戌':'술','亥':'해' };
  /* 오행색은 기존 결과 카드의 점 색(#3F7A63 등)을 그대로 쓴다. */
  function big() {
    var P = document.getElementById('resPillars');
    if (!P || !P.children.length) { return; }
    var box = document.querySelector('.ink-big');
    if (!box) {
      box = document.createElement('div'); box.className = 'ink-big';
      var anchor = document.getElementById('resTyp') || P;
      anchor.parentNode.insertBefore(box, anchor);
    }
    box.textContent = '';
    var h = document.createElement('h3'); h.textContent = T.big; box.appendChild(h);
    var cols = document.createElement('div'); cols.className = 'ink-cols'; box.appendChild(cols);
    Array.prototype.forEach.call(P.children, function (card, i) {
      var kids = card.children, label = kids[0] ? kids[0].textContent : '';
      var hanja = kids.length >= 3 ? (kids[kids.length - 1].textContent || '').trim() : '';
      var dots = Array.prototype.filter.call(card.querySelectorAll('span'), function (s) { return s.style.borderRadius === '50%' && s.style.width === '9px'; });
      var c = document.createElement('div'); c.className = 'ink-col' + (i === 2 ? ' me' : '') + (hanja.length === 2 ? '' : ' none');
      var em = document.createElement('em'); em.textContent = i === 2 ? T.me : ''; c.appendChild(em);
      [0, 1].forEach(function (j) {
        var ch = document.createElement('i');
        var hz = hanja.length === 2 ? hanja.charAt(j) : '';
        ch.textContent = hz ? (KO[hz] || hz) : '–';
        if (dots[j]) { ch.style.color = getComputedStyle(dots[j]).backgroundColor; }
        c.appendChild(ch);
      });
      if (hanja.length === 2) { var hz2 = document.createElement('u'); hz2.textContent = hanja; c.appendChild(hz2); }
      var lb = document.createElement('small'); lb.textContent = label; c.appendChild(lb);
      cols.appendChild(c);
    });
  }

  function start() {
    var P = document.getElementById('resPillars');
    if (P && 'MutationObserver' in window) { new MutationObserver(big).observe(P, { childList: true }); }
    big();
  }
  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', start); } else { start(); }
})();
