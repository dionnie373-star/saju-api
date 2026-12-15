/* Palja "먹(ink)" 테마 — 2026-12-16. 4개 언어 공통.
   1) 첫 화면 제목 위에 "四柱八字" 표지  2) 무료 결과 맨 위에 방문자의 사주 여덟 글자를 크게.
   여덟 글자는 기존 #resPillars 카드에서 읽는다(페이지별 render 코드는 건드리지 않음). */
(function () {
  var root = document.documentElement;
  if (!root.classList.contains('ink')) { return; }
  var lang = (root.getAttribute('lang') || 'de').slice(0, 2);
  var T = {
    de: { mark: 'Saju · vier Säulen, acht Zeichen', big: 'Deine acht Zeichen', me: 'Du' },
    fr: { mark: 'Saju · quatre piliers, huit caractères', big: 'Tes huit caractères', me: 'Toi' },
    es: { mark: 'Saju · cuatro pilares, ocho caracteres', big: 'Tus ocho caracteres', me: 'Tú' },
    en: { mark: 'Saju · four pillars, eight characters', big: 'Your eight characters', me: 'You' }
  }[lang] || null;
  if (!T) { return; }
  /* 오행색: 먹색 바탕에서 읽히도록 조금 밝힌 저채도 색. 기존 페이지 색(#3F7A63 등)을 키로 찾는다. */
  var ON_DARK = {
    'rgb(63, 122, 99)': '#7DB59A',   /* 목 wood */
    'rgb(193, 68, 46)': '#E2684F',   /* 화 fire */
    'rgb(169, 126, 42)': '#D6AA4E',  /* 토 earth */
    'rgb(117, 132, 146)': '#E6E1D6', /* 금 metal (백) */
    'rgb(38, 54, 79)': '#8FA7CC'     /* 수 water */
  };

  function mark() {
    var h1 = document.querySelector('.hero-left h1');
    if (!h1 || document.querySelector('.ink-mark')) { return; }
    var m = document.createElement('div'); m.className = 'ink-mark'; m.setAttribute('aria-hidden', 'true');
    var b = document.createElement('b'); b.textContent = '四柱八字';
    var s = document.createElement('span'); s.textContent = T.mark;
    m.appendChild(b); m.appendChild(s);
    h1.parentNode.insertBefore(m, h1);
  }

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
        ch.textContent = hanja.length === 2 ? hanja.charAt(j) : '–';
        if (dots[j]) { var col = ON_DARK[getComputedStyle(dots[j]).backgroundColor]; if (col) { ch.style.color = col; } }
        c.appendChild(ch);
      });
      var lb = document.createElement('small'); lb.textContent = label; c.appendChild(lb);
      cols.appendChild(c);
    });
  }

  function start() {
    mark();
    var P = document.getElementById('resPillars');
    if (P && 'MutationObserver' in window) { new MutationObserver(big).observe(P, { childList: true }); }
    big();
  }
  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', start); } else { start(); }
})();
