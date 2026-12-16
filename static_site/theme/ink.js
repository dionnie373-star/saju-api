/* Palja 테마 v5 "모던 서울 블랙" — 2026-12-16. 모든 페이지 공통.
   1) 페이지의 밝은 무채색 면·글자·선을 검정 톤으로 바꾼다(인라인 스타일 포함, 나중에 그려지는 결과 화면도).
      채도가 있는 색(테라코타, 오행색, 체크 표시)은 그대로 둔다.
   2) 첫 화면 제목 위에 한글 "팔자" 그래픽.
   3) 무료 결과 맨 위에 방문자의 여덟 글자(한글 크게, 한자 작게). 기존 #resPillars 카드에서 읽는다. */
(function () {
  var root = document.documentElement;
  if (!root.classList.contains('ink')) { return; }
  var lang = (root.getAttribute('lang') || 'de').slice(0, 2);
  var T = {
    de: { mark: 'Acht Zeichen', big: 'Deine acht Zeichen', me: 'Du' },
    fr: { mark: 'Huit caractères', big: 'Tes huit caractères', me: 'Toi' },
    es: { mark: 'Ocho caracteres', big: 'Tus ocho caracteres', me: 'Tú' },
    en: { mark: 'Eight characters', big: 'Your eight characters', me: 'You' }
  }[lang] || { mark: 'Saju', big: '', me: '' };

  var BG = '#0D0D0D', S1 = '#161616', S2 = '#1F1F1F', LINE = '#2B2B2B';
  function rgb(s) { var m = /rgba?\(([\d.]+),\s*([\d.]+),\s*([\d.]+)(?:,\s*([\d.]+))?/.exec(s || ''); return m ? [+m[1], +m[2], +m[3], m[4] === undefined ? 1 : +m[4]] : null; }
  function lum(c) { var a = [c[0], c[1], c[2]].map(function (v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }); return 0.2126 * a[0] + 0.7152 * a[1] + 0.0722 * a[2]; }
  /* 채도 대신 색 폭(chroma): 흰색에 가까운 베이지도 무채색으로 본다. */
  function sat(c) { return (Math.max(c[0], c[1], c[2]) - Math.min(c[0], c[1], c[2])) / 255; }
  function set(el, p, v) { el.style.setProperty(p, v, 'important'); }
  var done = (typeof WeakSet !== 'undefined') ? new WeakSet() : { add: function () {}, has: function () { return false; } };
  /* 정확히 일치로 비교(부분 문자열로 보면 P, A, B 같은 태그가 걸러져 버림) */
  var SKIP = { IMG: 1, PICTURE: 1, VIDEO: 1, CANVAS: 1, IFRAME: 1, SCRIPT: 1, STYLE: 1, LINK: 1, META: 1, BR: 1, SOURCE: 1 };

  function paint(el) {
    if (!el || el.nodeType !== 1 || SKIP[el.tagName]) { return; }
    if (done.has(el) || el.closest('.ink-big,.seoul-mark,[data-ink-skip],#buyPaidBtn,#resBuyPaid,#resCompatCard')) { return; }
    var svg = el.ownerSVGElement || el.tagName === 'svg';
    var cs = getComputedStyle(el), b = rgb(cs.backgroundColor), madeLight = false;
    if (!svg && cs.backgroundImage && cs.backgroundImage.indexOf('hanji') >= 0) { set(el, 'background-image', 'none'); }
    var r = svg ? null : el.getBoundingClientRect(), hidden = r && r.width === 0 && r.height === 0;
    /* 숨은 요소는 폭을 알 수 없으니 면 색은 보일 때(다시 칠할 때) 정한다. */
    if (!svg && !hidden) { done.add(el); }
    if (!svg && !hidden && b && b[3] > 0.05 && sat(b) < 0.12) {
      var L = lum(b), wide = r.width >= window.innerWidth * 0.9;
      var btn = /^(BUTTON|A|SUMMARY)$/.test(el.tagName) || el.getAttribute('role') === 'button';
      if (L > 0.5) { set(el, 'background-color', wide ? BG : (btn ? S2 : S1)); }
      else if (L > 0.2) { set(el, 'background-color', S2); }
      else if (L < 0.06 && b[3] > 0.9) {
        if (btn && el.tagName !== 'SUMMARY' && !el.closest('.lang-sw')) { set(el, 'background-color', '#EDEAE4'); set(el, 'color', '#111'); madeLight = true; }
        else if (!(el.getAttribute('role') === 'dialog' || cs.position === 'fixed')) { set(el, 'background-color', S1); }
      }
    }
    if (!madeLight && !svg) {
      var c = rgb(cs.color);
      /* 테라코타 글자(링크 등)는 검정 바탕에서 어두워서 한 단계 밝게 */
      if (c && c[0] > 150 && c[0] < 225 && c[1] < 110 && c[2] < 80 && lum(bgUnder(el)) < 0.05) { set(el, 'color', '#E8735A'); }
      if (c && sat(c) < 0.15) {
        var lc = lum(c);
        if (lc < 0.03) { set(el, 'color', '#EDEAE4'); } else if (lc < 0.09) { set(el, 'color', '#CFCAC2'); } else if (lc < 0.45) { set(el, 'color', '#9A948B'); }
      }
    }
    if (!svg) {
      ['top', 'right', 'bottom', 'left'].forEach(function (s) {
        if (parseFloat(cs['border-' + s + '-width']) > 0) {
          var bc = rgb(cs['border-' + s + '-color']);
          if (bc && sat(bc) < 0.15 && lum(bc) > 0.25) { set(el, 'border-' + s + '-color', LINE); }
        }
      });
      if (cs.boxShadow && cs.boxShadow !== 'none') { set(el, 'box-shadow', 'none'); }
    }
  }
  function bgUnder(el) {
    while (el && el.nodeType === 1) { var b = rgb(getComputedStyle(el).backgroundColor); if (b && b[3] > 0.5) { return b; } el = el.parentElement; }
    return [13, 13, 13, 1];
  }
  function paintTree(node) {
    if (!node || node.nodeType !== 1) { return; }
    try { paint(node); } catch (e) {}
    var all = node.getElementsByTagName('*');
    for (var i = 0; i < all.length; i++) { try { paint(all[i]); } catch (e) {} }
  }

  function mark() {
    var h1 = document.querySelector('.hero-left h1');
    if (!h1 || document.querySelector('.seoul-mark')) { return; }
    var m = document.createElement('div'); m.className = 'seoul-mark'; m.setAttribute('aria-hidden', 'true');
    var b = document.createElement('b'); b.textContent = '팔자';
    var s = document.createElement('span'); s.textContent = T.mark;
    m.appendChild(b); m.appendChild(s);
    h1.parentNode.insertBefore(m, h1);
  }

  var KO = { '甲':'갑','乙':'을','丙':'병','丁':'정','戊':'무','己':'기','庚':'경','辛':'신','壬':'임','癸':'계','子':'자','丑':'축','寅':'인','卯':'묘','辰':'진','巳':'사','午':'오','未':'미','申':'신','酉':'유','戌':'술','亥':'해' };
  /* 오행색을 검정 바탕에서 읽히게 조금 밝힌다(키: 기존 결과 카드의 점 색). */
  var ON_DARK = { 'rgb(63, 122, 99)': '#7DB59A', 'rgb(193, 68, 46)': '#E2684F', 'rgb(169, 126, 42)': '#D6AA4E', 'rgb(117, 132, 146)': '#C9D0D8', 'rgb(38, 54, 79)': '#8FA7CC' };
  function big() {
    var P = document.getElementById('resPillars');
    if (!P || !P.children.length || !T.big) { return; }
    var box = document.querySelector('.ink-big');
    if (!box) {
      box = document.createElement('div'); box.className = 'ink-big';
      var up = document.getElementById('resUpsell'), typ = document.getElementById('resTyp');
      var anchor = (up && typ && (up.compareDocumentPosition(typ) & Node.DOCUMENT_POSITION_FOLLOWING)) ? up : (typ || P);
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
        if (dots[j]) { var col = ON_DARK[dots[j].style.backgroundColor]; if (col) { ch.style.color = col; } }
        c.appendChild(ch);
      });
      if (hanja.length === 2) { var hz2 = document.createElement('u'); hz2.textContent = hanja; c.appendChild(hz2); }
      var lb = document.createElement('small'); lb.textContent = label; c.appendChild(lb);
      cols.appendChild(c);
    });
  }

  var queue = [], timer = null;
  function flush() { timer = null; var q = queue; queue = []; q.forEach(paintTree); }
  function start() {
    mark();
    paintTree(document.body);
    root.classList.add('ink-ready');
    var P = document.getElementById('resPillars');
    if ('MutationObserver' in window) {
      if (P) { new MutationObserver(big).observe(P, { childList: true }); }
      new MutationObserver(function (list) {
        list.forEach(function (m) { Array.prototype.forEach.call(m.addedNodes, function (n) { if (n.nodeType === 1) { queue.push(n); } }); });
        if (queue.length && !timer) { timer = setTimeout(flush, 0); }
      }).observe(document.body, { childList: true, subtree: true });
    }
    big();
    /* 처음엔 숨어 있다가 보이는 부분(결과, 주문창 등)은 보일 때 칠한다. 이미 보이는 상태로 칠한 요소는 건너뛴다(자기 변경으로 도는 것 방지). */
    if ('MutationObserver' in window) {
      new MutationObserver(function (list) {
        list.forEach(function (m) { if (m.target.nodeType === 1 && !done.has(m.target)) { queue.push(m.target); } });
        if (queue.length && !timer) { timer = setTimeout(flush, 0); }
      }).observe(document.body, { attributes: true, subtree: true, attributeFilter: ['style', 'class', 'hidden', 'open'] });
    }
  }
  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', start); } else { start(); }
})();
