/* Palja 메인 화면 탭 (2026-12-16): 나(무료 프로필) / 2027(연간 리포트·가격) / 우리 둘(궁합).
   한 페이지 안에서 섹션을 보이고 숨긴다. 주소 #2027, #pricing → 2027 탭, 궁합 섹션 id(#kompatibilitaet 등) → 궁합 탭.
   FAQ, 하단 정보, 주문 창은 모든 탭에 공통. */
(function () {
  var root = document.documentElement;
  var pricing = document.getElementById('pricing');
  var compat = document.getElementById('kompatibilitaet') || document.getElementById('compatibilite') ||
    document.getElementById('compatibilidad') || document.getElementById('compatibility');
  var faq = document.getElementById('faq');
  if (!pricing || !compat || !faq) { return; }
  var wrap = pricing.parentElement, hero = wrap.firstElementChild;
  if (!hero || !hero.classList.contains('hero-pad')) { return; }
  var lang = (root.getAttribute('lang') || 'de').slice(0, 2);
  var L = {
    de: ['Mein Profil', '2027', 'Paar-Check', 'Was bringt dir 2027? Jahresreport ansehen →', 'Bereiche'],
    fr: ['Mon profil', '2027', 'Test de couple', 'Que vous réserve 2027 ? Voir le rapport annuel →', 'Sections'],
    es: ['Mi perfil', '2027', 'Test de pareja', '¿Qué te trae 2027? Ver el informe anual →', 'Secciones'],
    en: ['My profile', '2027', 'Couple check', 'What does 2027 hold for you? See the yearly report →', 'Sections']
  }[lang] || ['Profil', '2027', 'Paar', '2027 →', 'Tabs'];

  /* 1) 머리글(로고 줄)을 히어로 밖으로 꺼내고 그 아래에 탭 줄 */
  var head = hero.firstElementChild;
  if (head && !head.classList.contains('hero-content-pad')) { wrap.insertBefore(head, hero); head.classList.add('tab-head'); }
  var bar = document.createElement('nav');
  bar.className = 'palja-tabs'; bar.setAttribute('aria-label', L[4]); bar.setAttribute('data-ink-skip', '');
  var names = ['me', 'y27', 'pair'];
  var hashOf = { me: '', y27: '2027', pair: compat.id };
  var btns = {};
  names.forEach(function (n, i) {
    var a = document.createElement('a');
    a.href = '#' + hashOf[n]; a.textContent = L[i]; a.setAttribute('data-tab', n);
    a.addEventListener('click', function (e) { e.preventDefault(); show(n, true); });
    bar.appendChild(a); btns[n] = a;
  });
  wrap.insertBefore(bar, hero);

  /* 2) 섹션마다 탭 지정. 'Ein Blick hinein'(리포트 미리보기)은 가격 바로 앞이라 2027 탭으로 */
  var peek = pricing.previousElementSibling;
  Array.prototype.forEach.call(wrap.children, function (el) {
    if (el === bar || el === head || /SCRIPT|STYLE/.test(el.tagName)) { return; }
    if (el === faq || el.id === 'buyModal' || el.id === 'lbx' || el.id === 'stickyCta') { return; }
    if (el === pricing || (el === peek && !peek.id)) { el.setAttribute('data-tabsec', 'y27'); }
    else if (el === compat) { el.setAttribute('data-tabsec', 'pair'); }
    else if (el.compareDocumentPosition(faq) & Node.DOCUMENT_POSITION_FOLLOWING) { el.setAttribute('data-tabsec', 'me'); }
  });

  /* 2027 탭은 가격(연간 리포트)부터 보이고, 리포트 미리보기는 그 아래 */
  if (peek && !peek.id) { wrap.insertBefore(peek, pricing.nextSibling); }
  /* 머리글의 궁합 바로가기는 탭과 겹치므로 숨김 */
  if (head) { Array.prototype.forEach.call(head.querySelectorAll('a[href="#' + compat.id + '"]'), function (a) { a.classList.add('tab-dup'); }); }

  /* 3) 프로필 탭 끝에 2027 탭으로 가는 안내 */
  var cta = document.createElement('div');
  cta.className = 'tab-next'; cta.setAttribute('data-tabsec', 'me'); cta.setAttribute('data-ink-skip', '');
  var ca = document.createElement('a'); ca.href = '#2027'; ca.textContent = L[3];
  ca.addEventListener('click', function (e) { e.preventDefault(); show('y27', true); });
  cta.appendChild(ca);
  wrap.insertBefore(cta, pricing);


  /* 무료 결과 예시: 제목만 보이고 "예시 보기"로 펼침. 자기 결과를 본 뒤에는 예시 전체를 숨김 */
  var SX = {
    de: ['Beispiel ansehen', 'Beispiel ausblenden'], fr: ["Voir l'exemple", "Masquer l'exemple"],
    es: ['Ver el ejemplo', 'Ocultar el ejemplo'], en: ['View the example', 'Hide the example']
  }[lang] || ['+', '−'];
  var sample = document.getElementById('sampleResult');
  var card = sample && sample.firstElementChild;
  if (card && card.children.length > 2) {
    card.classList.add('sx-card', 'sx-closed');
    var sb = document.createElement('button');
    sb.type = 'button'; sb.className = 'sx-btn'; sb.setAttribute('aria-expanded', 'false'); sb.textContent = SX[0] + ' ▾';
    sb.addEventListener('click', function () {
      var open = card.classList.toggle('sx-closed') === false;
      sb.setAttribute('aria-expanded', open ? 'true' : 'false');
      sb.textContent = open ? SX[1] + ' ▴' : SX[0] + ' ▾';
      if (open && window.paljaEv) { try { window.paljaEv('sample_open'); } catch (e) {} }
    });
    card.insertBefore(sb, card.children[1]);
  }
  var resSec = document.getElementById('resultSection');
  if (resSec && sample && 'MutationObserver' in window) {
    var hideSample = function () { if (getComputedStyle(resSec).display !== 'none') { sample.classList.add('tab-off-sample'); } };
    new MutationObserver(hideSample).observe(resSec, { attributes: true, attributeFilter: ['style', 'class'] });
    hideSample();
  }


  /* 긴 설명 카드(원소 분포 등)는 처음엔 접어 두고 "더 읽기" */
  var MORE = { de: 'Weiterlesen', fr: 'Lire la suite', es: 'Seguir leyendo', en: 'Read more' }[lang] || '…';
  var texts = document.getElementById('resTexts');
  function clampTexts() {
    if (!texts) { return; }
    Array.prototype.forEach.call(texts.children, function (c) {
      if (c.getAttribute('data-clamped') || c.getBoundingClientRect().height < 330) { return; }
      c.setAttribute('data-clamped', '1'); c.classList.add('rt-clamp');
      var mb = document.createElement('button'); mb.type = 'button'; mb.className = 'rt-more'; mb.textContent = MORE + ' ▾';
      mb.addEventListener('click', function () { c.classList.remove('rt-clamp'); mb.remove(); });
      c.appendChild(mb);
    });
  }
  if (texts && 'MutationObserver' in window) {
    new MutationObserver(function () { setTimeout(clampTexts, 50); }).observe(texts, { childList: true });
    if (resSec) { new MutationObserver(function () { setTimeout(clampTexts, 50); }).observe(resSec, { attributes: true, attributeFilter: ['style'] }); }
  }


  /* 2027 탭 맨 위: 서울 겨울 야경 배너(글자 없음, 아래는 검정으로 흐려짐) */
  var ALT = { de: 'Seoul im Winter bei Nacht', fr: 'Séoul en hiver, la nuit', es: 'Seúl en invierno, de noche', en: 'Seoul at night in winter' }[lang] || 'Seoul';
  var hero27 = document.createElement('div');
  hero27.className = 'y27-hero'; hero27.setAttribute('data-tabsec', 'y27'); hero27.setAttribute('data-ink-skip', '');
  hero27.innerHTML = '<picture><source media="(max-width:700px)" srcset="/images/y27-mobile.webp"><img src="/images/y27-wide.webp" alt="" loading="lazy" decoding="async" width="1600" height="600"></picture>';
  hero27.querySelector('img').alt = ALT;
  wrap.insertBefore(hero27, pricing);


  /* 무료 결과: '내 2027'(맛보기 + 연간 리포트)을 성격 설명보다 먼저 */
  var up = document.getElementById('resUpsell'), typ = document.getElementById('resTyp');
  if (up && typ && typ.parentNode && (up.compareDocumentPosition(typ) & Node.DOCUMENT_POSITION_PRECEDING)) {
    typ.parentNode.insertBefore(up, typ);
  }

  var cur = null;
  function show(n, scroll) {
    if (n === cur) { if (scroll) { top(); } return; }
    cur = n;
    Array.prototype.forEach.call(wrap.querySelectorAll('[data-tabsec]'), function (el) {
      el.classList.toggle('tab-off', el.getAttribute('data-tabsec') !== n);
    });
    names.forEach(function (k) { btns[k].classList.toggle('on', k === n); if (k === n) { btns[k].setAttribute('aria-current', 'page'); } else { btns[k].removeAttribute('aria-current'); } });
    root.classList.remove('tab-me', 'tab-y27', 'tab-pair'); root.classList.add('tab-' + n);
    try { history.replaceState(null, '', location.pathname + location.search + (hashOf[n] ? '#' + hashOf[n] : '')); } catch (e) {}
    if (n !== 'me' && window.paljaEv) { try { window.paljaEv('tab_' + n); } catch (e) {} }
    if (scroll) { top(); }
  }
  /* 탭 줄이 화면 맨 위에 오도록(이미 그보다 위에 있으면 그대로) */
  function top() { var y = head ? head.offsetTop + head.offsetHeight : 0; if (window.pageYOffset > y) { window.scrollTo(0, y); } }
  function tabOfHash(h) {
    h = (h || '').replace(/^#/, '');
    if (h === '2027' || h === 'pricing') { return 'y27'; }
    if (h === compat.id) { return 'pair'; }
    return null;
  }
  function tabOfEl(el) { var s = el && el.closest ? el.closest('[data-tabsec]') : null; return s ? s.getAttribute('data-tabsec') : null; }

  /* 기존 코드의 #궁합 링크, scrollIntoView 가 숨은 탭의 요소를 가리키면 그 탭을 먼저 연다 */
  document.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a[href^="#"]') : null;
    if (!a || a.closest('.palja-tabs,.tab-next')) { return; }
    var t = tabOfHash(a.getAttribute('href'));
    if (t) { e.preventDefault(); show(t, false); var target = t === 'pair' ? compat : pricing; setTimeout(function () { target.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 0); }
  }, true);
  var siv = Element.prototype.scrollIntoView;
  Element.prototype.scrollIntoView = function () { var t = tabOfEl(this); if (t && t !== cur) { show(t, false); } return siv.apply(this, arguments); };
  window.addEventListener('hashchange', function () { var t = tabOfHash(location.hash); if (t) { show(t, true); } });

  root.classList.add('ink-tabs');
  show(tabOfHash(location.hash) || 'me', false);
  if (cur !== 'me') { setTimeout(function () { var t = cur === 'pair' ? compat : pricing; siv.call(t, { block: 'start' }); }, 50); }
})();
