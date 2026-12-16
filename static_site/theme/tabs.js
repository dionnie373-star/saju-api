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


  /* FR/ES/EN: 무료 결과 맨 위 '내 2027' 카드 (독일어 페이지는 자체 카드가 있음). 일간 천간으로 문구 선택 */
  var Y27ALL = {"fr": {"label": "Votre année 2027", "sec": "Votre regard sur 2027", "foot": "Premier aperçu à partir de votre date de naissance selon le calendrier coréen – l'année Saju 2027 commence le 4 février. Le rapport annuel vous montre quels mois compteront pour l'argent, les relations et le travail.", "d": {"甲": ["2027 met votre voix au premier plan.", "Pour les personnes Bois yang, 2027 apporte un feu qui veut s'exprimer : de nouvelles idées, un projet que vous rendez visible, davantage votre mot à dire au travail. Des frictions peuvent naître là où règles et supérieurs donnent le ton.", "Les mois où votre voix porte et ceux où la retenue est plus sage, …"], "乙": ["2027 sera une année pour créer.", "Pour les personnes Bois yin, 2027 se présente comme une force calme et créative : un loisir qui devient plus sérieux, un talent qui pourrait rapporter, plus de joie au quotidien.", "Quand cela peut devenir concret et quand vous risquez de vous disperser, …"], "丙": ["2027 apporte de l'énergie – et de la concurrence.", "Pour les personnes Feu yang, 2027 est une année dans votre propre élément : beaucoup d'élan, mais aussi des personnes avec qui vous partagez ou vous mesurez – au travail, entre amis ou côté argent.", "Quand la coopération vous porte et quand mieux protéger vos limites et votre argent, …"], "丁": ["2027 sera votre année d'indépendance.", "Pour les personnes Feu yin, 2027 répète votre propre signe. Il s'agit de vous : vos propres décisions, plus de confiance en vous et des personnes qui vous rencontrent d'égal à égal.", "Là où cela vous soutient et là où cela peut tourner à l'entêtement, …"], "戊": ["2027 vous donne le vent dans le dos.", "Pour les personnes Terre yang, 2027 est synonyme de soutien : des mentors, une formation, un diplôme – ou simplement le sentiment d'être bien entouré.", "Quand profiter de cet élan pour un grand pas et quand il s'agit plutôt de repos, …"], "己": ["2027 aiguise votre intuition.", "Pour les personnes Terre yin, 2027 se manifeste comme un soutien discret : une bonne intuition, des savoirs inhabituels, de nouveaux centres d'intérêt et plus de temps pour vous.", "Les mois où cela apporte de la clarté et ceux où vous pourriez trop vous replier, …"], "庚": ["2027 peut vous apporter de la reconnaissance.", "Pour les personnes Métal yang, 2027 est synonyme de rôle et de responsabilité : une nouvelle mission, plus de poids au travail, une place où votre engagement est vu. En amour, il est question d'engagement.", "Quand vos efforts se remarquent et quand mieux trier les attentes, …"], "辛": ["2027 vous met à l'épreuve – et vous fait grandir.", "Pour les personnes Métal yin, 2027 agit comme une pierre de touche : des exigences plus élevées, des situations qui demandent du courage, et la chance de grandir de façon visible.", "Quand persévérer en vaut la peine et quand mieux ménager vos forces, …"], "壬": ["2027 met l'argent et les liens solides au premier plan.", "Pour les personnes Eau yang, 2027 est synonyme de revenus fiables et d'engagement dans les relations. Dans le Saju, ce lien est considéré comme particulier : planifier et tenir bon peut maintenant payer.", "Les mois où cela se manifeste et ceux où vous n'avez pas encore à vous engager, …"], "癸": ["2027 apporte des occasions – aussi côté argent.", "Pour les personnes Eau yin, 2027 est synonyme de chances mouvantes : projets, revenus d'appoint, argent qui va et vient – et des contacts qui ouvrent des portes.", "Quand saisir l'occasion peut valoir la peine et quand mieux limiter les risques, …"]}}, "es": {"label": "Tu año 2027", "sec": "Tu mirada a 2027", "foot": "Primera mirada desde tu fecha de nacimiento según el calendario coreano: el año Saju 2027 empieza el 4 de febrero. El informe anual te muestra qué meses serán importantes para el dinero, las relaciones y el trabajo.", "d": {"甲": ["2027 pone tu voz en primer plano.", "Para las personas de Madera yang, 2027 trae un fuego que quiere salir: ideas nuevas, un proyecto que haces visible, más voz en el trabajo. Puede haber roces donde mandan las normas y los jefes.", "En qué meses tu voz da frutos y cuándo es más sabio contenerte, …"], "乙": ["2027 será un año para crear.", "Para las personas de Madera yin, 2027 se presenta como una fuerza tranquila y creativa: un hobby que va en serio, un talento con el que podrías ganar algo, más alegría en el día a día.", "Cuándo puede volverse algo concreto y cuándo corres el riesgo de dispersarte, …"], "丙": ["2027 trae energía, y también competencia.", "Para las personas de Fuego yang, 2027 es un año en tu propio elemento: mucho impulso, pero también personas con las que compartes o te mides, en el trabajo, entre amigos o con el dinero.", "Cuándo la colaboración te sostiene y cuándo conviene proteger tus límites y tu dinero, …"], "丁": ["2027 será tu año de independencia.", "Para las personas de Fuego yin, en 2027 se repite tu propio signo. Se trata de ti: tus propias decisiones, más confianza en ti y personas que te tratan de igual a igual.", "Dónde eso te da apoyo y dónde puede volverse terquedad, …"], "戊": ["2027 te da viento a favor.", "Para las personas de Tierra yang, 2027 significa apoyo: mentores, una formación, un título o simplemente la sensación de tener respaldo.", "Cuándo aprovechar ese impulso para dar un gran paso y cuándo toca más bien descansar, …"], "己": ["2027 afina tu intuición.", "Para las personas de Tierra yin, 2027 se muestra como un apoyo silencioso: buena intuición, saberes poco comunes, nuevos intereses y más tiempo para ti.", "En qué meses eso aporta claridad y cuándo podrías aislarte demasiado, …"], "庚": ["2027 puede traerte reconocimiento.", "Para las personas de Metal yang, 2027 significa rol y responsabilidad: una tarea nueva, más peso en el trabajo, un lugar donde se vea tu esfuerzo. En la pareja, se trata de compromiso.", "Cuándo se nota tu esfuerzo y cuándo conviene ordenar las expectativas, …"], "辛": ["2027 te pone a prueba, y te hace crecer.", "Para las personas de Metal yin, 2027 actúa como una piedra de toque: más exigencias, situaciones que piden valor y la oportunidad de crecer de forma visible.", "Cuándo vale la pena aguantar y cuándo es mejor cuidar tus fuerzas, …"], "壬": ["2027 pone el dinero y los vínculos firmes en primer plano.", "Para las personas de Agua yang, 2027 significa ingresos fiables y compromiso en las relaciones. En el Saju esta unión se considera especial: planificar y ser constante puede dar frutos ahora.", "En qué meses se nota y cuándo todavía no tienes que comprometerte, …"], "癸": ["2027 trae oportunidades, también con el dinero.", "Para las personas de Agua yin, 2027 significa oportunidades en movimiento: proyectos, ingresos extra, dinero que viene y va, y contactos que abren puertas.", "Cuándo lanzarte puede valer la pena y cuándo es mejor mantener los riesgos bajos, …"]}}, "en": {"label": "Your year 2027", "sec": "A first look at 2027", "foot": "A first look from your birth date using the Korean calendar – the Saju year 2027 starts on 4 February. The annual report shows which months matter for money, relationships and work.", "d": {"甲": ["2027 puts your voice front and centre.", "For Yang Wood people, 2027 brings a fire that wants out: new ideas, a project you make visible, more say at work. Friction can come where rules and bosses set the tone.", "Which months reward speaking up and when holding back is wiser, …"], "乙": ["2027 will be a year for creating.", "For Yin Wood people, 2027 shows up as a calm, creative force: a hobby that gets serious, a talent you could earn from, more joy in everyday life.", "When it can turn into something real and when you might spread yourself too thin, …"], "丙": ["2027 brings energy – and competition.", "For Yang Fire people, 2027 is a year in your own element: lots of drive, but also people you share with or measure yourself against – at work, among friends or with money.", "When teamwork carries you and when to guard your limits and your money, …"], "丁": ["2027 will be your year of independence.", "For Yin Fire people, 2027 repeats your own sign. It is about you: your own decisions, more self-confidence and people who meet you as an equal.", "Where this gives you backbone and where it can tip into stubbornness, …"], "戊": ["2027 gives you a tailwind.", "For Yang Earth people, 2027 stands for support: mentors, a course, a qualification – or simply the feeling of being carried.", "When to use this tailwind for a big step and when it is more about rest, …"], "己": ["2027 sharpens your intuition.", "For Yin Earth people, 2027 shows up as quiet support: good gut feeling, unusual knowledge, new interests and more time for yourself.", "Which months bring clarity and when you might withdraw too much, …"], "庚": ["2027 can bring you recognition.", "For Yang Metal people, 2027 stands for role and responsibility: a new task, more weight at work, a place where your effort is seen. In relationships, it is about commitment.", "When your effort gets noticed and when to sort out expectations, …"], "辛": ["2027 puts you to the test – and helps you grow.", "For Yin Metal people, 2027 works like a touchstone: higher demands, situations that call for courage, and the chance to grow in a way others can see.", "When sticking with it pays off and when to look after your strength, …"], "壬": ["2027 puts money and firm commitments first.", "For Yang Water people, 2027 stands for reliable income and commitment in relationships. In Saju this link is seen as special: planning and staying steady can pay off now.", "Which months show it and when you don't need to commit yet, …"], "癸": ["2027 brings opportunities – with money too.", "For Yin Water people, 2027 stands for moving chances: projects, side income, money that comes and goes – and contacts that open doors.", "When reaching out can pay off and when to keep risks small, …"]}}};
  var Y27 = Y27ALL[lang];
  if (Y27 && up && !document.getElementById('yr27')) {
    var yc = document.createElement('div'); yc.id = 'yr27'; yc.style.display = 'none';
    var ylab = document.createElement('span'); ylab.className = 'y27-label'; ylab.textContent = Y27.label;
    var yt = document.createElement('h3'); yt.className = 'display'; yt.id = 'yr27Title';
    var ya = document.createElement('p'); ya.id = 'yr27Text';
    var yf = document.createElement('div'); yf.className = 'fade';
    var yb = document.createElement('p'); yb.id = 'yr27More'; yf.appendChild(yb);
    var yn = document.createElement('p'); yn.className = 'y27-foot'; yn.textContent = Y27.foot;
    [ylab, yt, ya, yf, yn].forEach(function (x) { yc.appendChild(x); });
    up.insertBefore(yc, up.firstChild);
    var yPill = document.getElementById('resPillars'), ySeen = false;
    var yFill = function () {
      if (!yPill || yPill.children.length < 3) { return; }
      var dayCard = yPill.children[2], kids = dayCard.children;
      var hz = kids.length >= 3 ? (kids[kids.length - 1].textContent || '').trim() : '';
      var e = hz && Y27.d[hz.charAt(0)];
      if (!e) { yc.style.display = 'none'; return; }
      yt.textContent = e[0]; ya.textContent = e[1]; yb.textContent = e[2];
      yc.style.display = 'flex';
      /* 같은 내용을 다루던 일반 2027 설명 카드는 숨김 */
      var rt = document.getElementById('resTexts');
      if (rt) { Array.prototype.forEach.call(rt.querySelectorAll('h3'), function (h) { if ((h.textContent || '').trim() === Y27.sec && h.parentNode) { h.parentNode.style.display = 'none'; } }); }
      if (!ySeen && 'IntersectionObserver' in window) {
        var yio = new IntersectionObserver(function (en) { if (en[0] && en[0].isIntersecting) { ySeen = true; if (window.paljaEv) { try { window.paljaEv('yr27_view'); } catch (er) {} } yio.disconnect(); } }, { threshold: 0.5 });
        yio.observe(yc);
      }
    };
    if (yPill && 'MutationObserver' in window) { new MutationObserver(function () { setTimeout(yFill, 30); }).observe(yPill, { childList: true }); }
    var yTexts = document.getElementById('resTexts');
    if (yTexts && 'MutationObserver' in window) { new MutationObserver(function () { setTimeout(yFill, 30); }).observe(yTexts, { childList: true }); }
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
