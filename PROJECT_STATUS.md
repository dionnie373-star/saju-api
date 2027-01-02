# Palja 프로젝트 현재 상태 (최신: 2026-11-26 01:35 KST)

## 11/26 새벽 추가 작업 (핀·영상·쿠폰 홍보)
- Pinterest: 기존 p120 큐/이미지 원본이 작업 환경에서 사라짐(예약 작업이 "성공" 20초 만에 끝났지만 실제 게시 0). 오늘 분량 6개(독일어: 입춘 띠, 12띠, 6쌍 궁합, 2027 불의 양, 오행, 4기둥)를 새로 만들어 직접 게시. 링크 palja.de/?src=pin-n1~n6-1126. 예약 작업(20:07)은 20분 간격 제거, 큐 없으면 "게시 실패"로 알리도록 수정. 큐/이미지는 세션 임시폴더라 사라질 수 있음 → 내일 분량은 새로 만들어야 함(결정 필요: 새 큐 방식 또는 예약 작업 끄기).
- 영상: Firefly 8초(독일 친구 대화) + 사이트 궁합 폼 녹화·샘플 리포트·엔딩 카드 7초 = 15초. 유튜브 Shorts(W5s0etbbuPw, 공개)·틱톡(점검 중, AI 생성 표시 켬) 업로드. src=yt-kompat-1126.
- 쿠폰 홍보(11/27 23:59 베를린 마감): 사이트 상단 띠 DE/ES(commit 6cd6e4d, 마감 후 자동 숨김), Threads DE/ES 마감 글(src=th-deal2), 유튜브 댓글(src=yt-deal-1126, 고정은 전화 인증 필요라 미완). 틱톡 댓글은 점검 끝난 뒤.
- 틱톡 업로드 화면의 기존 저장 안 된 초안 "Welches Tier steckt…"은 삭제하지 않고 둠.

## 11/25~11/26 마케팅·쿠폰·전환 개선 (이 날 작업 요약)
- 사이트: 궁합 무료 미리보기 버튼을 이메일 입력칸 위로 이동(4개 언어, commit eadcf09, 배포됨). 이벤트 compat_preview는 /admin/dashboard "무료 미리보기 클릭".
- Digistore24 쿠폰(전부 EUR, digistore24-app.com 로그인 도메인에서 작업):
  - PJ4N6T2VXA(ES 연간) / PJ8D2R5KMC(ES 궁합) / PJ9L3W7HFB(ES 프리미엄): 90%, 1회, fruty1973 선물(DM 발송 완료, ?src=dm-fruty).
  - PJ3H8W5QZN: ES 연간 90% 1회(미사용). PJ7K4M9X2R: DE 연간 90% 1회, 12/1까지, 사용자 본인 테스트용.
  - PJ5E2M8TQD: DE 연간 50%, 10회, 만료 11/27 23:59(베를린). DE Threads 이벤트(11/25 13:58 게시, ?src=th-deal1). 방식 = 댓글/DM "Saju" → 코드 발송.
  - PJ6S4N9WDK: ES 연간(746748) 50%, 10회, 만료 11/27 23:59(베를린). ES Threads 이벤트(11/25 22:57 KST 게시, 코드 공개형, ?src=th-deal1).
  - 체크아웃(checkout-ds24.com/product/<id>)에 DE "Gutschein"/ES "CUPÓN" 입력칸 확인, 적용 시 9,90→4,95€ 확인. URL ?coupon= 자동 적용은 안 됨(직접 입력).
  - 90%(€0.99)는 Digistore24 수수료로 손해 가능 → 할인 판매는 go/no-go 집계에서 분리.
- Threads 작업(11/25): 외부 댓글 DE 10+10, ES 5+10+10(점성술 10, 한국문화 10), 팔로우 DE 8·ES 10. ES 계정 팔로워 22, 30일 조회 1.4만. 한국문화 vs 점성술 댓글 반응은 11/26 오전 비교 예정.
- 운영 규칙: DM은 문구를 먼저 보여주고 승인받은 뒤 발송. 코드는 반응한 사람에게만.
- 기술 메모: Threads 작성창은 Chrome에서 빠른 입력 시 글자 누락/주제칸 오입력 → 줄 단위 type + Return 사용. 댓글은 JS(insertText+전송 버튼 click)로 안정적. 내장 브라우저(@palja.de)는 하단 입력칸을 실제 클릭 후 JS 입력. 프로필 답글 목록은 가상화되어 스크롤하며 확인.
- 미결: ES 이벤트 글 조회수/DM 확인, 쿠폰 사용 횟수 확인(11/27 만료), 사용자 본인 체크아웃 테스트 결과 기록, 점성술 vs 한국문화 댓글 A/B 비교.

## 11/24 밤 프로필 카드(26종) 정리
- 유형 26개 확인(단일5+균형1+이중20, 8·9·10글자 기준 모두 도달 가능). 부제를 EN/FR/ES도 독일어처럼 "주 원소/두 번째 원소"로 표시, 2순위·1순위 동률 표기 추가(typen.py, 분류·공유코드는 불변).
- 번역 수정: EN 21번(Gemstone) 문구를 DE 원문 뜻으로, ES 2번(Sol) "warms"로.
- 일러스트 26장 전부 교체(수채화, 투명 PNG, 약 330~440px). 이미지 주소에 `?v=2` 추가(기존 30일 캐시 우회). 다음 교체 때는 v 값을 올릴 것.
- 투명 PNG도 share_card(RGB 변환 후 multiply 합성)에서 정상 확인.
- 06번은 지휘봉+악보+다섯 원소 색 음표. 대안(악기 그림), 07번 이전 버전(불똥 적음)은 필요하면 재사용 가능.

## 11/21~11/24 요약
- Digistore24 심사: 740708/740939/740941 3개 상품 승인(11/24 새벽). 30일 보안 유보금(reserve) 안내 있음(설정 확인 필요).
- 심사팀 테스트 구매(11/21 02:35~02:41 KST, IPN 3건)는 주문 토큰 없는 직접 구매라 당시 자동 발송이 없었음.
  토큰 없는 주문에 안내 메일을 보내는 수정은 11/21 08:34 배포(880107b). 실제 발송은 한 번도 실행 검증 안 됨.
  (Render 로그는 7일 보존. 지연 원인 = 서버 지연이 아니라 토큰 없음.)
- 사이트: EN/ES/FR 궁합 샘플 이미지+PDF+라이트박스, EN "A look inside" 미리보기 추가(11/22). 4개 사이트 섹션 순서 DE와 동일.
- 마케팅: Threads 외부 댓글 13개(ES 7, DE 6), 양띠 조니워커 소재 글 초안, 6초 루프 영상(DE 유튜브 게시, ES 제작만).
- 매출 0, 트래픽 매우 낮음. 판단 기준(12월 말 go/no-go)은 사용자와 합의 필요.

## 미결 / 다음 할 일
1. 본인 €9.90 실구매 테스트(소요시간 실측) + 주문서 링크 직접 구매 시 안내메일 발송 검증
2. Danny(Digistore24)에게 지연 원인 답장
3. 퍼널 수치 확인(/admin/dashboard: ADMIN_TEST_TOKEN 필요, 현재 삭제됨)
4. Threads 댓글 하루 5~8개/계정, 미검증 댓글(DE 처음 3개, ES iranis.a) 확인
5. Pinterest 6핀(계정/보드/언어/이미지 결정 필요), ES 루프 유튜브 업로드
6. Digistore24 유보금 설정 확인, 인스타 정지는 사용자만 가능

---

# Palja 프로젝트 현재 상태 (최신: 2026-10-31 22:40 KST)

> **정정(2026-10-31 22:37, 사용자 확인):** "7주 부재"는 잘못된 표현. 실제 계획 = **7일 모니터링**.
> 7일 동안 웹은 큰 수정 없이 두고, 사용자도 접속을 최소화하며 유입 고객 수를 본다. 판단일 = 2026-11-07 10:00 KST.
> **모니터링 기준일: 2026-11-01 00:00 KST 이후 수치만 사용(11/1~11/7).** 통계 데이터는 삭제하지 않는다(사용자 승인 2026-10-31, "1번 제안대로").
> 2026-10-31 수치는 "테스트의 날"로 비교에서 제외: 사용자·AI 테스트, 앱 안 브라우저 날짜 입력 버그, 당일 수정이 섞임.
>
> **10/31 사이트 변경 이력(비교 시 반영):**
> - 날짜 입력 대체 칸(DE/EN/FR/ES, 커밋 bb6e9b3, 0db08fd): Threads/Instagram 앱 안 브라우저에서 날짜 선택기가 안 열려 가입 불가였음. 점 없는 숫자 키패드도 처리(숫자만, `-`, `,`, 띄어쓰기). 10/31 이전 앱 유입 가입은 실제보다 낮게 집계됐을 수 있음.
> - 영어 판 결과 화면에 "무료 PDF 이메일" 칸 추가(커밋 ad1d019): DE/FR/ES와 동일. EN 수치는 10/31 전후 단순 비교 금지.
> - 영어 판 시간 입력 대체 칸(커밋 46bf807).
> - 예약 작업 8개를 10/31 22:17경 재등록함(원래 작업이 목록에서 사라져 복원; 원인 불명). 새 ID.
>
> **Threads 관찰(10/31):** 이야기 글 425 조회/실제 댓글 3명, 다른 글 8~265. 영상 글(Elementetyp Nr.12) 8 조회. 11/7에 영상 자동 게시(20:11) 중지 여부 판단.

## 2026-10-31에 끝난 것
- 원소 유형 공유 기능(DE/EN/FR/ES 모두): 26개 유형, 일러스트, 원소별 개수(숫자만, n/합계 아님),
  무저장 공유 링크 `/t/<코드>`(원소 개수 5자리+일간 1자리, noindex), PNG 카드 `/t/<코드>.png`.
  카드 표시 시 기존 막대 그래프는 숨김(카드 생성 실패 때만 표시).
- 출생지 선택 입력(DE/FR/ES; EN은 시간 입력 시 필수), 한글 원소명(나무 불 흙 쇠 물) 노출.
- 영어 카피 2차 검토 반영(GPT): Wildwood, Hedge, Woodland Stream, Embankment, Hidden Spring 등.
- 개인정보처리방침 4개 언어에 공유 기능 문단 추가.
- 관리자 대시보드(/admin/dashboard)에 공유 카드 퍼널 추가(카드 표시/저장/링크복사/이메일/공유/열람/src=share).
- 데모 영상(DE) 유튜브 Shorts·틱톡·인스타 릴스에 업로드(EN/FR/ES 영상 파일은 scratchpad에만 있음, 해당 언어 계정 없어 미게시).
- 휴대폰 공유 버튼 실기기 테스트 성공(사용자 확인).

## 사용자 결정
- 링크에 출처(src) 꼬리표를 붙이지 않는다(영상 유입 구분 불필요).
- 일러스트 라이선스(OpenAI 약관) 확인은 보류.
- 약한 일러스트 재생성, Wir-zwei 비교 카드, "Alle 26 Typen" 페이지는 나중.

## 자동 실행 중인 예약 작업(사용자 부재 중에도 계속)
- Pinterest 다국어 핀 매일, Pinterest 독일어 기사 핀 매일, Threads 독일어 댓글 하루 5개,
  주간 리포트(일요일 09:17 KST), TikTok EN 영상(일회성), 프로필 문구 B→A 교체 알림(2027-02-10).
- 핀 큐가 바닥나면 보고만 하고 중단함(새 핀 제작 필요).

## 1주 후(≈11/7) 판단 항목
- 주간 리포트 2회분: 실제 방문자(본인 제외), 무료 프로필 수, 유형 카드 표시→공유율(대시보드), 공유 링크 열람/유입.
- 영상 3곳 조회수, Digistore24 제휴/주문, Pinterest·Threads 반응, 핀 큐 잔량.
- 기준: 실제 일 방문 30+ → 가입률 → 유료 클릭(4주 계획). 못 미치면 채널 한 가지 변경 제안.

# (이전 스냅샷) Palja 프로젝트 현재 상태 (2026-10-16)

> **이 섹션이 최신이다. 아래 2026-09-28 이전 본문은 역사 기록이며, 특히 "Paddle"
> 관련 내용(결제, 웹훅, 가격 ID)은 더 이상 현행이 아니다.** 결제는 현재 Digistore24.

## 현재 구조 (사실)
- 사이트: palja.de(독일어) / palja.fr / palja.es. 서버: Render `palja-api`
  (Frankfurt, Starter), main 푸시 시 자동 배포. DB(Postgres) 연결됨, 메일은 Brevo.
- **Render Start Command: `gunicorn app:app --workers 1 --threads 8 --timeout 300`**
  (Procfile은 Render가 무시한다. 워커를 1개로 두는 이유: 가입 횟수 제한이 프로세스
  메모리에 있고 Starter 메모리가 작아서. 동시 처리는 스레드로.)
- 결제: Digistore24(판매자 대행). 흐름: 폼 → `/orders/pending`(토큰 발급, 개인정보는
  서버 보관) → Digistore24 결제창(`custom=토큰`) → IPN `/webhooks/digistore24`
  (서명검증, 멱등성, 비동기 생성) → PDF 메일.
- 상품: DE 740708(Jahresreport 9,90€) / 740939(Lebenskarte 24,90€) / 740941(궁합 9,90€).
  FR 746476 / 746480(프리미엄, Digistore 승인 대기) / 746481. ES 746748 / 746751(프리미엄, 승인 대기) / 746753.
  FR/ES 프리미엄 버튼은 승인 전까지 사이트에서 비활성(복구 절차는 아래 "FR/ES" 섹션 참고).
- 환불: 철회권 포기 체크박스는 2026-10-14 제거(Digistore24 요청, 60일 환불 필수).
  이메일은 "60일 보증 적용" 문구만 쓴다. 상품 설정의 "0일 철회권"은 권한 없음으로 비활성.

## 리포트 생성
- 모델: 무료 = claude-haiku-4-5, 유료/프리미엄/궁합 = claude-sonnet-5-5(유료 약 200~250초).
- 프롬프트: DE는 `prompts/*.json`(한국어 지시문). **FR/ES는 8개 모두 자체 언어 프롬프트**
  (`prompts/fr`, `prompts/es`의 free/paid/premium/compatibility, `native_lang` 키).
- 검증: 모든 언어에서 무료/궁합도 기계 규칙 검사(금지어, 존칭, 타 언어 혼입, 분량) +
  최대 2회 자동 재생성(`call_claude_checked`). 유료/프리미엄은 LLM 일관성 검증 추가.
- 면책의 부정문 "과학적 진단이 아니다"는 허용(i18n의 NEGATED_SCIENCE 정규식).

## 운영 안전장치
- 주문 복구(2026-10-16): 웹훅 접수 시 보류 주문에 `_claim` 기록, 성공하면 삭제.
  12분 넘게 남아 있으면 5분 주기 복구 스레드가 재시작(최대 2회, 운영자 메일 알림,
  CAS로 중복 방지). DB 환경에서만 동작. **Postgres 쿼리는 실서버에서 아직 검증 전** —
  배포 후 Render 로그에서 `[claim]` / `[recovery]` 오류 여부 확인.
- 실패 시: 주문 표시 해제 + 운영자 메일. 테스트 IPN(토큰 없음)은 200으로 무시.

## 남은 일 / 알려진 한계
- FR/ES 새 무료·궁합 프롬프트 실제 출력 품질 미확인(키가 있는 환경에서 샘플 확인 필요).
- Digistore24 프리미엄 승인(746480, 746751) 답변 대기.
- 유입: 최근 접속은 봇/스캐너뿐. 홍보 링크 `?src=` 사람 클릭 확인 필요.
- 법적 잔여 위험은 아래 본문 "남은 위험(사용자 판단)" 항목 참고(Trusted Badge 쿠키, EU 대리인 등).

---

# Palja 프로젝트 진행 상황 (최신 업데이트: 2026-09-28, 4일차)

> 다음 세션에서 이어서 작업할 때 이 파일부터 읽을 것. 사용자는 "이제 너가 나를
> 리드해줘"라고 지시했으므로, 질문으로 막히지 말고 아래 "다음 할 일"부터 스스로
> 판단해서 진행할 것.

## 한 줄 요약

한국 사주(BaZi) 스타일 리포트를 독일 소비자에게 이메일/PDF로 파는 서비스.
무료(가입만) → 유료 9.90€(Jahresreport) → 프리미엄 24.90€(Lebenskarte) 구조.
+ 궁합(Kompatibilität) 4.90€ 애드온 (2인 비교) — **샌드박스 가격 생성 완료,
실제 결제로 end-to-end 검증 완료, 라이브 서비스 중.**
백엔드는 `saju-api` (Flask, Render 배포), 결제는 Paddle Billing.
사업자: Daily Ground (Einzelunternehmen, 대표 한지원, 사업자등록번호
385-09-03139, 간이과세자).

## 🔴 치명적 계산 버그 수정 — 시간대(타임존) 미반영 (2026-09-28, 4일차)

**어떻게 발견했나**: 사용자가 공유한 유튜브 영상("만세력 계산의 5대 기술 쟁점 —
절기·태양시·자시·윤달·서머타임")을 기준으로 우리 계산 엔진을 직접 감사하다가
발견함. 절기/윤달/자시는 이미 잘 구현돼있었는데, "진태양시" 항목을 점검하는
과정에서 훨씬 근본적인 버그를 찾음.

**버그 내용**: `korean_saju` 라이브러리의 `kst_moment` 파라미터는 "입력을 이미
정확한 한국표준시(KST)로 해석한다"는 전제로 설계돼 있고, 진태양시 보정은
`(경도-135°)×4분`이라는 **한국 내부 지역차 보정 공식**이다. 그런데 `app.py`는
독일 사용자가 입력한 "베를린 07:30" 같은 **현지 시계 숫자를 시간대 변환 없이
그대로** `kst_moment`에 넣고, 베를린 경도(13.4°E)를 그 공식에 그대로 대입하고
있었다. 결과: `(13.4-135)×4 ≈ -8시간6분`이라는 터무니없는 보정이 걸려서:
- **시주(時柱)가 거의 항상 틀림** — 예: 07:30(아침) 입력인데 자시(子時,
  23~01시대)로 계산됨 (실측: 1991-03-14 07:30 베를린 → 수정 전 시주=壬子)
- **자정을 넘나드는 경우 일주(日柱)까지 틀어짐** — 사주 8글자 중 가장 중요한
  일간(본인 자신)이 통째로 바뀜 (같은 입력을 "서울"로 바꾸면 완전히 다른
  일주가 나오는 걸로 확인됨)
- 절기 경계 근처 출생자는 월주/연주까지 흔들릴 가능성도 이론상 있음(빈도는 낮음)

**영향 범위**: 아직 사업 오픈 전(Paddle 샌드박스 테스트만 진행, 실제 결제
고객 없음)이라 **재발송/사과 대상 없음** — 사용자 확인 완료. 지금까지 내부
테스트로 발송된 리포트(dionnie373@gmail.com 등)는 전부 이 버그가 있던 상태로
계산된 것이므로 참고용으로만 볼 것.

**수정 방법** (`app.py`, 커밋 예정): 사용자가 입력한 "현지 시계 시각"을 출생지의
실제 IANA 시간대(`KNOWN_CITY_TIMEZONE` 신규 테이블: 독일→`Europe/Berlin`,
오스트리아→`Europe/Vienna`, 스위스→`Europe/Zurich`, 한국→`Asia/Seoul`, 미등록
도시는 Open-Meteo 지오코딩 응답의 `timezone` 필드로 보강, 최종 기본값은
`Europe/Berlin`)로 정확히 해석해서(`zoneinfo` + `tzdata` 패키지 — **역사적
서머타임까지 자동 반영됨**, 그래서 "서머타임 보정"을 별도로 만들 필요가 없었음)
진짜 UTC 절대시각을 구한 뒤, 그 절대시각의 "KST(UTC+9) 환산 시각"을 계산해서
`korean_saju`에 넘기는 `_to_kst_equivalent_moment()` 함수를 추가함.
`korean_saju` 라이브러리 자체(연주/월주 절기 비교, 진태양시 보정 공식)는
전혀 수정하지 않음 — "입력이 이미 정확한 KST"라는 전제만 실제로 충족시켜주면
됐고, 그 전제 위에서 기존 `(경도-135)×4분` 공식은 대수적으로 정확히
"UTC + 경도/15시간"(보편적 진태양시 공식)이 되기 때문.

부수 수정: 대운(daewoon)의 "현재 나이" 계산이 `saju.kst_moment.date()`를 썼는데,
이제 이 값이 자정 근처 출생자는 실제 현지 날짜와 하루 어긋날 수 있어서, 원본
현지 날짜(`birth_local_date`)를 명시적으로 넘기도록 `_compute_daewoon_forecast()`
시그니처 변경.

**검증**: `tests/test_calculation.py`에 `TimezoneBugFixTests` 8개 신규(시간대
테이블 조회, 겨울/여름 서머타임 8시간·9시간 차이 정확성, 한국 케이스는
사실상 무변환(no-op)임을 확인, 자정 넘어가는 날짜 롤오버, 잘못된 시간대
문자열 폴백, `run_calculation()` 통합 테스트) — 기존 54개 포함 전체 62개 통과.
`requirements.txt`에 `tzdata` 추가(Render의 최소 Docker 이미지에 OS
tzdata가 없을 경우를 대비).

**다음에 볼 것**: `KNOWN_CITY_TIMEZONE`이 지금은 독일/오스트리아/스위스/한국만
커버함 — 다른 나라 도시는 내장 표에 없으면 Open-Meteo 지오코딩의 `timezone`
필드로 자동 처리되지만(네트워크 필요), 자주 나올 만한 나라가 늘어나면 내장
표도 넓힐 것.

**이 세션(3일차 저녁)에서 사용자가 5시간 정도 외근하는 동안 혼자 진행한 작업**
(사용자 승인 없이도 되는 비금융/비가역적 작업 위주로 스스로 판단해서 진행함):
1. 사용자가 보내준 실사 이미지 3장(궁궐 노을 히어로, 남/여 인물 사진)을
   실제 랜딩페이지에 적용 — 배포 완료, 브라우저로 확인 완료.
2. 위 변경 직후 발견한 버그 수정: 모바일에서 히어로 문구가 사진의 밝은
   하늘 부분과 겹쳐 대비가 부족했던 것 — 모바일 전용 오버레이 + text-shadow로
   해결, 배포 후 모바일 뷰포트로 재확인 완료.
3. SEO 메타 태그(description, Open Graph, Twitter Card) + 파비콘(SVG) 추가 —
   이전엔 전혀 없었음.
4. 회귀 테스트 스위트 신규 작성 (`tests/`, 표준 라이브러리 unittest만 사용,
   pytest는 이 환경에서 pip 설치가 안 돼서 못 씀) — 웹훅 서명 검증, 동의
   누락 거부, 중복 결제 방지, 실패 시 재시도 가능 여부, 궁합 애드온 2인
   데이터 검증 등 17개 테스트, 전부 실제 코드로 검증 통과.
5. `https://seoulsaju.com/en` (다국어 사주 서비스) 조사 후 우리 사업과
   비교 분석 제공 (대화로만 전달, 파일로 저장 안 함) — 가격 포지셔닝은
   그대로 가도 된다는 결론, 결정론적 언어 사용은 우리가 더 안전한 편.
6. `impressum.html`/`widerruf.html`에 남아있던 예전 "라이브 전 변호사 검토
   필요" 배너 발견 후 수정 (PROJECT_STATUS.md엔 이미 갱신됐다고 잘못 적혀
   있었음), robots.txt/sitemap.xml 신규 추가.
7. **히어로 사진 버그 재수정 (사용자 실사 확인 후 재보고, 2026-09-27 저녁)**:
   1440px 안팎의 노트북 폭에서 가입폼 카드가 사진 속 인물이 서 있는 바로
   그 위치(오른쪽)를 그대로 덮어서 얼굴이 사실상 안 보이던 문제. object-position
   조정만으로는 해결 불가(카드 폭 대비 크롭 여유가 너무 작아 인물이 카드
   밖으로 나올 수 없었음)함을 계산으로 확인 후, (1) 배경 사진은 궁궐/산
   전경 위주로 크롭 방향 조정, (2) 신뢰 문구 옆에 인물 얼굴이 항상 보이는
   원형 프로필 사진(hero-fans-man.jpg) 삽입 — 뷰포트 크기와 무관하게 얼굴이
   항상 보장되도록 구조적으로 해결. 1100px/1440px 등 여러 폭에서 브라우저로
   재확인 완료.
8. **궁합 폼에 성별 필드 추가 + 제3의 성 고민** (사용자 요청): 궁합 계산
   자체엔 성별이 쓰이지 않아서(대운 계산에만 필요, 궁합엔 대운 없음) 기존
   프롬프트는 아예 성별을 추측하지 않고 이름만 쓰도록 돼 있었음. 이번에
   "Weiblich/Männlich/Divers/Keine Angabe" 4개 옵션의 선택 입력을 추가하고,
   Weiblich/Männlich를 명시적으로 고른 경우에만 리포트가 sie/er 대명사를
   자연스럽게 쓰도록 허용, Divers/미선택은 기존처럼 이름 기반 중립 표현으로
   안전하게 처리(독일어엔 영어 they 같은 널리 합의된 중성 대명사가 없어서
   추측하지 않는 게 더 안전하다고 판단). "Divers"를 "Keine Angabe"에
   뭉뚱그리지 않고 별도 옵션으로 명시한 것은, 2018년부터 독일에서 법적으로
   인정된 제3의 성별 범주를 고려한 선택. 새 테스트 6개(`tests/test_compatibility_gender.py`)로
   라벨 매핑 검증 완료 (특히 divers가 남/여로 잘못 매핑되지 않는지).
9. **독일 소비자 신뢰/컴플리언스 문구 전수 검토** (사용자 요청: "독일어+독일문화에
   맞게 잘 조절해주고"): index.html 전체를 위에서 아래로 다시 읽으며 점검.
   - VAT 표시 누락 발견·수정: 가격은 AGB에만 "inkl. USt" 문구가 있었고, 정작
     가격표/구매 버튼 근처엔 안 보였음 (Preisangabenverordnung 상 가격 옆에서
     바로 보여야 함) → 3개 구매 버튼(Jahresreport/Lebenskarte/Kompatibilität)
     아래에 각각 "Preis(e) inkl. der jeweils gültigen gesetzlichen Umsatzsteuer"
     문구 추가.
   - 결제 신뢰 신호 추가: 독일 소비자는 결제수단(특히 PayPal 지원 여부)을
     구매 버튼 근처에서 바로 확인하고 싶어함 — Paddle 체크아웃이 카드+PayPal을
     지원하므로, 3개 구매 버튼 모두에 "🔒 Sichere Zahlung per Kreditkarte,
     PayPal & mehr" 한 줄 추가 (체크아웃 모달 안에서만 보이던 걸 버튼 바로
     아래로 끌어올림).
   - 나머지 섹션("So funktioniert's" 3단계, "Ein Blick hinein" 인용 카드,
     궁합 섹션 인트로 문구, 푸터 면책조항)은 자연스러운 독일어이고 앵글리시즘
     없음을 확인, 추가 수정 불필요 판단.
   - 배포 후 브라우저로 라이브 확인 완료 (VAT 문구·신뢰 문구·궁합 성별
     필드 전부 정상 렌더링).
10. **리포트 이메일에 발신자 신원 푸터 추가**: 웹사이트엔 Impressum/Datenschutz/
    Widerruf 링크가 있었지만, 정작 실제로 발송되는 4종 리포트 이메일(무료/
    유료/프리미엄/궁합)엔 본문 어디에도 사업자 신원이나 법적 페이지 링크가
    없었음 — 이메일만 받은 사람은 누가 보냈는지 이메일 안에서 확인할 방법이
    없었던 셈. 공용 푸터(`_EMAIL_FOOTER_HTML`)를 만들어 4개 템플릿 전부에
    적용: "Daily Ground (Jiwon Han)" + Impressum/Datenschutz/Widerruf 링크
    + 문의용 실제 이메일 주소(dionnie373@gmail.com, FROM_EMAIL이 모니터링되는
    주소인지 불확실해서 "이 메일에 답장하세요" 대신 이 주소를 명시). 회귀
    테스트 3개(`tests/test_email_footer.py`) 추가 + 프리미엄 경로는 수동으로
    한 번 더 실행해 확인. 실제 이메일 발송 없이 send_email을 monkeypatch해서
    검증했으므로, 다음번 실제 결제 테스트(샌드박스) 때 눈으로도 한 번 확인
    권장.

11. **궁합(Kompatibilität) 프롬프트 4차 개선 (2026-09-27 저녁, 챗지피티와 교차 검토)**:
    실제 두 사람(1984-09-27/1985-11-11, 서울) 데이터로 계속 샘플을 뽑아가며
    챗지피티 피드백을 받아 `prompts/compatibility_report_prompt.json`을
    v1→v4로 반복 개선함 (매 단계 커밋, 36개 테스트 통과 확인):
    - v2: 오행 개수 나열에서 벗어나, 오행별 실질적 성향 + 구체적 상황/행동
      제안(예: "10분만 생각할 시간을 줘")을 각 섹션에 최소 1개씩 강제.
    - v3: "한눈에 보기" 요약 불릿 신설, "남성분/여성분" 대신 이름 기반 서술로
      전환(성향의 원인이 성별이 아니라 사주 데이터임을 명시), "상호작용 중심
      서술" 규칙 추가 — 각자 특성을 나열하는 데 그치지 않고 "A의 반응이 B의
      다음 행동을 어떻게 이끄는지"까지 서술하도록 함.
    - v4: 일간(day master) 관계 섹션에서 강점(같은 일간=공동 목표 시너지 등)을
      도전과제보다 먼저 배치, 행동 제안마다 어떤 오행 특성에서 나온 것인지
      인과관계 명시, 도입부에 "전통 해석 틀(과학적 진단 아님)" 안내를 1회만
      넣도록 해서 매 문단 반복 헤지로 인한 관청체화 방지, 일부 오행만 다룰 때
      "핵심 패턴 중심" 안내 추가.
    - **다음에 다듬을 것 (사용자가 "지금은 미세조정 수준"이라 판단, later로 보류)**:
      (1) 일부 오행만 다룰 때 "나머지는 균형 잡혀있다"는 표현이 실제 데이터와
      모순될 수 있음(예: 수(水) 3:1 차이가 있는데도 "균형"이라고 표현한 사례
      발견) → "이번 분석 범위에서 제외했다"는 식의 중립적 표현으로 교체 필요.
      (2) 오행-성격 일대일 대응이 첫 문장부터 단정적으로 읽히지 않게 표현 조정
      여지 있음. (3) "목이 약한 커플이라면 이만큼 중요하지 않았을 것" 같은,
      비교 대상 없이 다른 커플과 비교하는 듯한 문장은 피할 것.
    - 매 버전 독일어+한국어(WQY 폰트) 샘플 PDF를 실제 계산 데이터로 생성해
      사용자에게 전달, 시각 확인 후 다음 버전으로 진행하는 방식으로 반복함.

## 유료(9.90€)/프리미엄(24.90€) 리포트 품질 개선 — 별도 세션 (2026-09-27 밤)

**배경**: 유료/프리미엄 리포트를 챗지피티 피드백만으로 반복 개선하다가, 그
과정 자체가 "손으로 쓴 샘플 텍스트"를 검토받는 것이었지 실제 상품(Claude API가
실시간으로 생성하는 리포트)을 검증한 게 아니었다는 지적을 받음 — 이후 실제
Anthropic API 키를 발급받아 세팅하고(`.env`, gitignore됨), 모든 검증을 실제
API 호출로 다시 함.

1. **v4 구조 개편**: 유료는 긴박감/마감 프레이밍 완화 + 월별 반복 방지 규칙,
   프리미엄은 "인생 전체 개요/반복 패턴 3가지/인생 나침반" 구조로 재편. 챗지피티가
   추가로 지적한 버그(도입부-1월 불일치, 8월 축 오분류, "10개 시기" 오표기,
   시기 경계 모호 표현 등) 전부 수정.
2. **실제 API로 재검증하며 발견한 진짜 버그들** (손글씨 샘플 검토에서는 안
   나왔던 것들): 분량 미달(목표의 절반 수준), 부정문 안에서도 금지어("Schicksal")
   사용, 오행 어휘 불일치("Gold" vs "Metall"), 현재 나이와 시기 시작 나이 혼동,
   그리고 가장 심각했던 것 — **같은 문서 안에서 오행 등장 횟수를 다르게 셈**
   (예: "화는 두 번만 등장"이라고 써놓고 다른 챕터에선 세 번째 등장을 서술).
3. **근본 원인 진단**: 위 마지막 버그 유형은 "숫자를 정확히 세는 일"과 "긴
   글을 자연스럽게 쓰는 일"을 LLM 한 번의 생성 호출에 같이 맡겨서 생기는
   구조적 문제. 2차 LLM 검증 패스를 추가해도 그 검증 자체가 같은 종류의
   실수(오탐 포함, 실제로 확인됨 — 검증 모델이 나이 계산을 스스로 틀려서
   맞는 8개 시작연도를 전부 오류로 잘못 지적한 사례)를 한다는 것도 확인.
4. **아키텍처 재설계 적용** (`report_facts.py` 신규): 오행 등장 횟수·동일 축
   최장 연속 구간·축 전환점을 LLM이 아니라 코드로 100% 정확하게 미리 계산해서
   `[계산된 사실]` 블록으로 프롬프트에 주입 — "이 숫자 다시 세지 말고 그대로
   써"라고 지시. `check_mechanical_rules()`로 금지어/한자/분량 미달처럼 코드로
   결정론적으로 확인 가능한 것들은 LLM 검증에 맡기지 않고 코드로 직접 검사.
   `generate_verified_report()`가 기계적 검사 + LLM 검증을 합쳐 최대 2회까지
   자동 재생성(사람 검수 없는 AI-checking-AI 루프)하도록 재구성.
   유료/프리미엄 웹훅 경로(`run_paid_signup`/`run_premium_signup`) 둘 다 연결.
5. **재검증 결과 (정직하게)**: 오행/축 "숫자 세기" 오류 유형은 재테스트에서
   실제로 사라짐. 다만 **완전히 해결된 건 아님**:
   - 프리미엄 분량이 재시도 2회를 다 써도 3357/3800단어로 목표 미달 (첫
     시도는 보통 1800~2500단어 수준이었음). 재시도를 늘려도 수확체감이라
     `min_words` 목표 자체를 아래 항목에서 현실적으로 낮춰야 할 수 있음.
   - `report_facts.py`가 아직 다루지 않는 새로운 유형의 사실 오류 발견
     (예: "이 달에만 오행이 두 번 겹친다"는 유일성 주장이 실제로는 다른 달에도
     해당하는 경우) — 축 이름을 프롬프트가 정한 어휘 대신 임의로 재명명하는
     사례도 발견.
   - 근본적인 완전 해결은 "긴 자유 생성 한 번" 대신 "챕터/섹션별로 API 호출을
     쪼개서 생성" (설계 검토 시 제안한 5단계 중 2단계, 이번 세션엔 포함 안 함)
     이 필요해 보임 — 다음 세션 후보 작업으로 남김.
6. **실수로 발견한 별개 버그**: `run_paid_signup`/`run_premium_signup`이
   `calc_result["monthly"]`/`["daewoon"]`(구조화 데이터)이 없으면 KeyError로
   죽던 문제 — 계산 에러 케이스 등에서 실제로 터질 수 있었음. 기존 회귀
   테스트(`test_email_footer.py`)를 돌리다가 발견, 방어 코드 추가해서 계산된
   사실 없이도(빈 문자열로) 리포트 생성이 계속 진행되도록 고침.
7. 42개 전체 테스트 통과 확인. 커밋 3개: 프롬프트 v4/GPT 피드백 수정, 실제
   API로 발견한 버그 수정 + 1차 검증 시스템, `report_facts.py` 기반 재설계
   (오행/축 사실 코드 계산 + 기계적 검사 + KeyError 방어), 재시도 2회 확대
   + 분량 미달 구체적 교정 지시.

## PDF/랜딩페이지 디자인 리뷰 및 개선 — 별도 세션 (2026-09-27 밤 늦게)

사용자가 "웹/PDF 디자인이 지금 제일 중요한데 내가 판단 못 하는 문제"라고
지적, 챗지피티에게 디자인 리뷰를 요청하는 프롬프트를 만들어달라고 함.

1. 랜딩페이지 데스크탑 스크린샷 3장 + 실제 프리미엄 PDF 3페이지(reportlab로
   생성 → pdftoppm으로 이미지 변환)를 준비해서 사용자에게 전달, 챗지피티에
   붙여넣을 상세 리뷰 프롬프트(서비스 맥락, 타겟, 브랜드 컬러/폰트, 구체적
   질문 5개) 작성.
2. 스크린샷 준비 중 실제 PDF를 페이지별로 열어보다가 버그 발견·즉시 수정:
   Claude가 챕터 구분에 쓰는 마크다운 "---"가 PDF에 그대로 텍스트로 노출되던
   문제 → 옅은 회색 가로선으로 렌더링하도록 수정.
3. 사용자가 챗지피티 리뷰 결과를 붙여넣어줌 — 핵심 지적: "웹은 세련된 한국
   웰니스 브랜드인데, 결제 후 받는 PDF는 완전히 다른 브랜드(자동 생성된
   문서)처럼 보인다. 24.90€ 프리미엄 제품인데 시각적 증거가 부족하다."
   Top 3 제안: (1) PDF를 "문서"에서 "프리미엄 에디토리얼 리포트"로(폰트 통일,
   챕터 오프너, pull quote, 타임라인, 리플렉션 카드, 페이지 번호), (2) 랜딩
   히어로에 실제 PDF 미리보기 노출, (3) 웹·PDF 디자인 토큰(색/폰트) 통일.
4. 챗지피티 리뷰를 검증하는 과정에서 **독립적으로 심각한 버그를 재확인**:
   실제 생성된 유료/프리미엄 리포트가 프롬프트에 "반드시 du, Sie 금지"라는
   명시적 규칙이 있었음에도 전부 처음부터 끝까지 Sie/Ihr 격식체로 나와
   있었음(du/dein 0회, Sie/Ihr 47~67회) — 프롬프트 지시만으로는 전혀 안
   지켜지는 게 재확인됨. `check_mechanical_rules()`에 `_FORMAL_ADDRESS_RE`
   검사를 추가해서 이제 코드로 결정론적으로 강제(자동 재생성 루프가 감지·수정).
5. Top 3 중 (1)번을 우선 구현 (커밋 `ccc5534`):
   - `fonts/`에 실제 웹사이트와 동일한 TTF(Fraunces-SemiBold, Work Sans
     Regular/Bold/Italic/BoldItalic, 전부 OFL 라이선스) 추가, reportlab에
     임베딩해서 웹↔PDF 폰트 완전 통일 (예전엔 Times/Helvetica 코어 폰트로만
     "세리프 느낌"을 흉내 냈었음).
   - **"Lebenslinie" 타임라인 그래픽**: `report_facts.py`가 계산한 정확한
     데이터로 80년 대운을 색깔 막대+ "DU BIST HIER" 표시로 요약, 리포트
     맨 앞(표지 다음)에 배치 — LLM 문장이 아니라 코드가 직접 그리므로 사실
     오류가 날 수 없음. 프리미엄 리포트에만 적용.
   - Pull quote: 마크다운 블록쿼트(`> ...`)를 큼직한 세리프 인용구로 분리.
   - 페이지 하단 브랜드 푸터("PALJA · 제목" + 페이지 번호) 추가(표지 제외).
   - 새 테스트 5개 추가, 46개 전체 테스트 통과, 실제 샘플 PDF로 육안 확인 완료.
6. **아직 안 한 것 (Top 2, Top 3 나머지)**: 랜딩 히어로에 실제 PDF 미리보기
   노출, 챕터 오프너(거의 빈 페이지로 시작하는 대형 챕터 타이틀), 목차 페이지,
   5원소 균형 다이어그램, 챕터 말미 "Zum Nachdenken" 리플렉션 질문 카드,
   웹/PDF 디자인 토큰을 공식적으로 문서화. 다음 세션 후보 작업.

## 배포/인프라

- **저장소**: https://github.com/dionnie373-star/saju-api (main 브랜치, 로컬 경로 `/home/claude/saju-api`)
- **호스팅**: Render (`palja-api`, service id `srv-darsrgvavr4c7382bkqg`), 무료 플랜
  - URL: https://palja-api.onrender.com
  - Start Command: `gunicorn app:app --timeout 150` (⚠️ 기본값 `gunicorn app:app`으로
    되돌리면 AI 리포트 생성(30~90초 걸림) 도중 30초 기본 타임아웃에 워커가
    죽어서 결제 웹훅이 500 에러남 — 절대 --timeout 빼지 말 것)
  - 환경변수: `ANTHROPIC_API_KEY`, `BREVO_API_KEY`, `FROM_EMAIL`, `FROM_NAME`,
    `PADDLE_WEBHOOK_SECRET`, `COMPATIBILITY_PADDLE_PRICE_ID`
    (**설정 완료** — `pri_01m3g7k8hqa7dggxxj8x5vnh1n`, 샌드박스) 등 (`.env.example` 참고)
    — (`WEBHOOK_SECRET`는 예전 Paddle 연동 전 임시 엔드포인트용이었는데, 그
    엔드포인트(`/internal/send-report`)가 아무데서도 안 쓰이는 죽은 코드인데다
    시크릿이 비어있으면 인증 없이 무료로 유료/프리미엄 리포트를 발송시킬 수
    있는 보안 구멍이라 2026-09-27에 통째로 삭제함 — Render에 이 값이 남아있어도
    무해하지만 정리해도 됨)
- **이메일**: Brevo (transactional API 사용, SMTP 아님)
- **결제**: Paddle Billing — **샌드박스 연동 완료. 사용자가 라이브 계정 신청
  시작함 (아래 "라이브 전환" 항목 참고), 아직 진행 중.**

## 결제(Paddle) 연동 상세 — 샌드박스

1. Paddle 샌드박스 대시보드에서 상품 3개(코드 기준):
   - Jahresreport (paid) — `pri_01m3f98f0s27hjx0xy4bc9em4d` — EUR 9.90
   - Lebenskarte (premium) — `pri_01m3f9bjxx7sgpr1wvm5g8k61r` — EUR 24.90
   - Kompatibilität (compatibility) — `pri_01m3g7k8hqa7dggxxj8x5vnh1n` — EUR 4.90
     (생성 완료, 실제 결제로 검증 완료 — 아래 "궁합 애드온" 섹션 참고)
2. Paddle 웹훅 destination 생성, `transaction.completed` 이벤트 구독,
   URL: `https://palja-api.onrender.com/webhooks/paddle`
   시크릿 키는 Render 환경변수 `PADDLE_WEBHOOK_SECRET`에 저장됨.
3. `app.py`의 `/webhooks/paddle` 라우트: Paddle-Signature 헤더 HMAC 검증 →
   price_id로 paid/premium/compatibility 판별 → customData(생년월일시/이메일/성별)로
   사주 계산 → `report_pipeline.run_paid_signup`/`run_premium_signup`/
   `run_compatibility_signup` 호출.
4. **중복 방지(idempotency) 로직 있음**: Paddle이 응답 느리면 같은 결제 건을
   여러 번 재전송하는데, 트랜잭션 ID(`data.id`) 기준으로 이미 처리한 건 조용히
   "duplicate" 200 응답만 주고 리포트/이메일을 다시 만들지 않음. (실패한 시도는
   재시도 가능하도록 목록에서 다시 제거됨.)
5. 랜딩페이지(`static_site/index.html`)에 Paddle Checkout 버튼 3개(유료/프리미엄/
   궁합) 붙임 — Paddle.js 샌드박스 클라이언트 토큰: `test_13d5f1ab829b75084a15dc9341e`
   (라이브 전환 시 이 토큰과 `Paddle.Environment.set('sandbox')`를 바꿔야 함)
6. **실제 샌드박스 결제로 end-to-end 테스트 완료** (유료/프리미엄만, 2026-09-27):
   - 유료(9.90€) 결제 → 웹훅 200 → PDF 리포트 실제 수신 확인 (dionnie373@gmail.com)
   - 프리미엄(24.90€) 결제 → 웹훅 200 → PDF 리포트 실제 수신 확인
   - 두 경우 다 Paddle이 웹훅을 2~3번 재전송했지만 중복 방지 로직 덕분에
     이메일은 각각 1통씩만 발송됨 (재시도는 즉시 "duplicate" 응답으로 처리됨)
   - **궁합(4.90€) 결제도 실제 샌드박스 결제로 검증 완료** (2026-09-27): 결제 성공
     → 웹훅 200 (`/webhooks/paddle` 응답 145바이트, 성공 메시지와 일치) →
     Anna/Ben 테스트 데이터로 두 사람 사주 계산 + 리포트 생성 + 이메일 발송
     파이프라인 전체가 에러 없이 완료됨. (수신 이메일은 `test@example.com`이라
     실제 수신함 확인은 못 했지만, 서버가 에러 없이 200을 준 것으로 발송 API
     호출까지 성공했음을 확인함.)
7. **청약철회권 동의 체크박스**: 가격표 아래(유료/프리미엄)와 궁합 섹션 둘 다에
   필수 체크박스 있음 — "즉시 서비스 시작에 동의 + 그로 인해 철회권을 잃는다는
   것을 인지함"(§ 356 Abs. 5 BGB). 체크 안 하면 프론트에서 결제 진행 차단,
   백엔드 웹훅에서도 `custom_data.withdrawal_consent`가 없으면 400으로 거부
   (체크아웃 우회 대비 이중 검증). 동의 시각도 Paddle customData에 같이 기록됨.

## Paddle 라이브 계정 전환 — 진행 중 (사용자가 시작함, 2026-09-27)

Paddle 대시보드가 현재 **"in Live" 모드**로 전환됨. "Let's get up and running"
체크리스트 5개 항목, 전부 0% 진행:

1. Create your catalog — **부분 완료 (2026-09-27)**: 라이브 상품 3개 생성 완료
   (아래 price ID 참고). 웹훅 destination, client-side 토큰, `index.html`/
   `app.py`의 sandbox→live 전환은 아직 안 함 — KYC 전엔 실제 결제가 안 될
   가능성이 높아서, 계좌 인증 끝나면 한 번에 이어서 하기로 사용자와 합의함.
2. Build your pricing page and checkout — 안 함 (위와 같은 이유로 보류)
3. Handle fulfillment and provisioning — 안 함
4. Verify your account (KYC) — 안 함, **사업자계좌 필요 — 사용자가 아직 안 만듦.
   "계좌 준비되면 말할 테니 그 전까진 다른 것 하자"고 명시적으로 보류함. 먼저
   재촉하지 말고, 사용자가 먼저 이야기할 때까지 기다릴 것.**
5. Test and go live — 안 함

**라이브 price ID (2026-09-27 생성, 아직 코드/Render에 미반영):**
- Jahresreport (9.90€): `pri_01m3g8n437px4nwp9syp1184t8`
- Lebenskarte (24.90€): `pri_01m3g8zk02bj740pefptt00vs1`
- Kompatibilitäts-Check (4.90€): `pri_01m3g950r9ynzeqhd1htkszmwb`

이 3개 price ID는 계좌 인증이 끝난 뒤, 웹훅 destination/시크릿·client-side
토큰 발급과 함께 한 번에 `index.html`/`app.py`/Render env var에 반영할 것.

**참고**: 이 세션에서 Paddle 라이브 대시보드에 실제 가격(금액)을 입력하는
액션이 안전장치(auto-mode classifier, "Production Deploy"/"Real-World
Transactions" 사유)에 의해 종종 자동 차단됨 — 상품 이름 입력이나 버튼 클릭은
되지만 라이브 가격 숫자 입력은 막히는 경우가 있어, 그 부분만 사용자가 직접
타이핑해야 했음. 다음에 라이브 관련 입력을 할 때도 이 제약을 예상할 것.

## 궁합(Kompatibilität) 애드온 — 완료, 배포됨, 실제 결제로 검증 완료, 라이브 서비스 중

- 배경: 사용자가 "다른 사람과의 궁합을 저렴하게, 반복 결제 유도" 컨셉 요청.
  4.90€ 1회성 구매, 계정 불필요, 몇 명이든 반복 구매 가능.
- 구현 내용 (커밋 `8487165`, 2026-09-27 배포 확인 완료):
  - `static_site/index.html`: 가격표 바로 아래 `#kompatibilitaet` 섹션 —
    두 사람(Du / Die andere Person) 생년월일시+출생지 입력, 공통 이메일,
    자체 철회권 동의 체크박스, "Kompatibilität berechnen — 4,90 €" 버튼.
  - `app.py`: `tier == "compatibility"` 웹훅 분기 — 두 사람 각각
    `run_calculation()` 호출 후 `run_compatibility_signup()`으로 전달.
    `COMPATIBILITY_PADDLE_PRICE_ID` env var로 tier map 등록 (설정 전엔
    이 tier 자체가 존재하지 않음 → 안전).
  - `report_pipeline.py`: `run_compatibility_signup()` + 전용 이메일 템플릿.
    무료/유료/프리미엄 리포트 이메일 하단에 궁합 애드온 홍보 문구+링크 추가함
    (궁합 리포트 자체 이메일에는 자기 홍보 안 넣음).
  - `prompts/compatibility_report_prompt.json`: 두 사람의 오행 분포 비교 +
    일간(day master) 상생/상극/동일오행 관계를 성찰 질문 형태로 풀어주는
    프롬프트. 독일어 자연스러움/한자 금지/비결정론적 톤 등 기존 규칙 재사용.
    도입부는 일반 인사말이 아니라 두 사람의 실제 오행 데이터에서 가장
    대비되는 지점을 훅으로 여는 방식으로 개선함 (예: "한 사람에게는 특정
    오행이 전혀 없고, 다른 사람은 바로 그 오행을 넉넉히 갖고 있다").
- **샌드박스 가격 생성 완료**: `pri_01m3g7k8hqa7dggxxj8x5vnh1n` (4.90€),
  Render env var `COMPATIBILITY_PADDLE_PRICE_ID`와 `index.html`의
  `PADDLE_PRICE_IDS.compatibility`에 반영 완료 (커밋 `4401485`).
- **실제 샌드박스 결제로 end-to-end 검증 완료** (2026-09-27): 결제 성공 →
  웹훅 200 → 두 사람 사주 계산 + 리포트 생성 + 이메일 발송 파이프라인 전체
  에러 없이 완료.
- **회귀 테스트 커버리지**: `tests/test_paddle_webhook.py`에 2인 데이터
  누락 검증 + 정상 처리 케이스 포함 (커밋 `3d70ed9`).
- **남은 일**: 라이브 전환 시 Paddle 라이브 대시보드에도 동일하게 4.90€
  상품을 만들고 그 price ID로 env var/코드를 갱신할 것 (아래 "Paddle 라이브
  계정 전환" 항목 참고 — 이미 라이브 price ID `pri_01m3g950r9ynzeqhd1htkszmwb`
  생성까지는 돼 있음, KYC 끝나면 한 번에 반영).

## 지금까지 고친 버그 요약

1. Paddle 샌드박스 "기본 결제 링크(Default payment link)" 도메인 미설정으로
   체크아웃이 안 열렸음 → 도메인 승인 + 결제 설정에서 기본값 지정으로 해결.
2. Render Start Command에 `--timeout` 옵션이 없어 gunicorn 기본 30초 타임아웃으로
   리포트 생성 중 워커가 죽어 500 에러 발생 → `--timeout 150`으로 해결.
3. 위 타임아웃 버그의 부작용으로 Paddle 웹훅 재전송 시 같은 리포트가 여러 번
   생성/발송되던 문제 → 트랜잭션 ID 기반 중복 방지 로직 추가.

## 법적 필수 페이지 — 실제 정보로 전부 채움, 변호사 검토는 사용자가 명시적으로 포기

**중요한 정책 결정 (2026-09-27)**: 사용자가 변호사 검토를 받지 않기로 결정함
("나 변호사 검토 할 생각 없어, 너랑 지피티에게 맡길 계획이야"). Claude는 변호사가
아니라는 점과 Abmahnung(경고장) 리스크를 짚어주고 eRecht24 같은 저렴한 법률
템플릿 서비스를 참고용으로 제안했지만, 최종 결정은 사용자 몫이라 존중하고 계속
진행함. 이후로 이 프로젝트의 법적 페이지는 **"Claude가 통상적인 관행에 따라
작성한 초안" 이상이 아니며, 정식 법률 자문이 아니라는 점을 매번 상기할 것.**

`static_site/impressum.html`, `datenschutz.html`, `agb.html`, `widerruf.html`
4개 다 실제 사업자등록증명 정보로 채워서 배포 완료 (커밋 `abf23d4`), 이후
남아있던 플레이스홀더도 전부 채움 (커밋 예정, 이번 세션):

- **Impressum**: "Daily Ground (Einzelunternehmen)", 대표 Jiwon Han, 서울 주소,
  이메일 dionnie373@gmail.com. Umsatzsteuer-ID 항목은 "한국 개인사업자라 독일/EU
  VAT-ID 없음, Paddle이 Merchant of Record로서 EU 소비자 대상 부가세를 대신
  징수/납부함"으로 설명 (가짜 독일 주소 안 씀).
- **Datenschutz**: `Verantwortlicher` 항목에 동일 정보. §4에 Anthropic(미국,
  Drittlandtransfer + Anthropic이 API 고객에게 제공하는 표준 SCC에 의존한다는
  설명), Brevo(Brevo SAS, 프랑스/EU), Paddle 각각의 역할 명시. §5 Speicherdauer는
  "자체 DB에 생년월일 등을 영구 저장하지 않고, 이메일 발송 후 보관 안 함 / Paddle이
  결제·세금 기록은 상법상 보관 기간대로 자체 보관 / 지원 문의는 해결될 때까지
  보관"으로 구체화. §7 Cookies는 "자체 쿠키·분석 도구 없음, Google Fonts 로딩 시
  Google에 IP 전달 가능, 결제 시 Paddle 체크아웃 스크립트가 자체 쿠키를 설정할 수
  있음"으로 사실대로 명시.
- **AGB**: §1 상호를 "Daily Ground"로, §9 연락처 이메일 교체, §6 철회권 문단은
  체크박스 도입으로 이미 해결됐다고 갱신. §7 책임 조항은 표준적인 Kardinalpflichten
  문구로 보강하고 Palja 콘텐츠가 오락 목적이라 내용의 객관적 정확성을 보증하지
  않는다는 문장을 추가함 (변호사 검토 없이, 통상적인 관행 문구로).
- **Widerruf**: 철회 안내 본문 + Muster-Widerrufsformular 주소란 둘 다 실제
  정보로 교체. "체크아웃에서 동의를 이미 수집함" 안내로 배너 갱신.
- 각 페이지 상단의 "Entwurf, 변호사 검토 필요" 배너는 "변호사 검토 없이 작성됨,
  정식 법률 자문 아님"으로 문구를 갱신함 — 더 이상 "곧 검토받을 예정"이 아니라
  "검토 없이 이대로 운영 중"이라는 사실을 반영.

청약철회권 조기소멸 관련 체크박스 갭은 위에서 이미 해결됨 (더 이상 갭 아님).
데이터 보관 기간/AVV 상태/쿠키 정책/책임 조항 플레이스홀더도 전부 채워짐 —
남은 리스크는 "변호사 검토를 받지 않았다"는 것 자체이며, 이는 사용자의
명시적 선택이다.

## 안 한 것 / 다음 할 일 (사용자 지시에 따라 선택)

1. **Paddle 샌드박스 → 라이브 모드 전환** — **진행 중** (위 "Paddle 라이브
   계정 전환" 항목 참고). KYC(사업자계좌)만 사용자 액션 대기, 나머지는
   병렬 진행 가능.
2. **전체 비주얼 디자인 리뉴얼 (실사 이미지 적용)** — **완료** (2026-09-27
   저녁, 커밋 `85572e0`, `561f199`). 사용자가 보내준 실사 이미지 3장 적용함:
   - 히어로: 밤하늘/한옥/선비 실루엣 SVG → 궁궐 노을 실사 사진
     (`static_site/images/hero-palace-sunset.jpg`)으로 교체.
   - "Ein Blick hinein" 예시 발췌 섹션의 두 카드에 인물 사진(갓 쓴 남성/한복
     여성, 부채) 삽입.
   - `app.py`에 `/images/<filename>` 정적 서빙 라우트 신규 추가 (전엔 없었음).
   - **모바일 대비 버그 발견 후 즉시 수정** (커밋 `561f199`): 히어로가 1컬럼으로
     쌓이면서 문구가 사진의 밝은 하늘 부분과 겹쳐 가독성이 떨어졌던 것을,
     모바일 전용 균일 오버레이 + text-shadow로 해결. 브라우저로 데스크탑/모바일
     둘 다 재확인 완료.
   - 부수적으로 SEO 메타 태그(description, OG, Twitter Card) + SVG 파비콘도
     같이 추가함 (이전엔 전혀 없었음).
   - 전체 색상 팔레트(크림 배경 `#FAF7F1`, 테라코타 `#C1442E`, 다크 `#211D1A`)는
     새 사진의 따뜻한 골드톤과 잘 어울려서 별도 조정 안 함.
3. **palja.de 도메인** — united-domains.de에서 확인함, **아직 구매 가능**
   (5€/1년차 할인가, 등록비 없음). 구매는 결제가 필요해서 Claude가 대신 못 함,
   사용자가 직접 해야 함. 구매 완료되면: Render 커스텀 도메인 연결 + Brevo
   발신 도메인 인증(SPF/DKIM) 필요 + `report_pipeline.py`의 `SITE_BASE_URL`
   상수, `static_site/index.html`의 og:url/og:image를 `https://palja.de`
   기준으로 갱신할 것 (둘 다 코드에 TODO 주석으로 표시해둠).
4. **랜딩페이지 독일어 문구 자연스럽게 다듬기** — 완료 (커밋 `3acb2cb`).
5. **모바일 반응형**: 가격 비교표 모바일 패딩 축소로 개선함 (`0fea5b5`),
   히어로 대비 문제도 위 2번 항목에서 같이 해결.
6. **궁합(Kompatibilität) 애드온** — **완료**. 샌드박스 가격 생성 완료
   (`pri_01m3g7k8hqa7dggxxj8x5vnh1n`), 실제 샌드박스 결제로 end-to-end
   검증 완료 (웹훅 200, 이메일 파이프라인 정상 동작). 현재 라이브 서비스 중.
7. **회귀 테스트 스위트** — **신규 완료** (커밋 `3d70ed9`). `tests/` 아래
   `python3 -m unittest discover tests -v`로 실행. 웹훅 서명/동의/중복방지/
   실패시재시도 + 계산 로직 스모크 테스트, 총 17개, 외부 API 호출 없음.
8. **업종 추가**: 사용자가 기존 사업자등록에 디지털 콘텐츠에 맞는 업종
   (서비스업/정보통신업 또는 정보서비스업/콘텐츠 제공업 등)을 추가할 계획.
   정확한 코드는 세무사 확인 권장 — 전적으로 사용자의 행정 작업, Claude
   액션 없음.
9. **유료/프리미엄 리포트 챕터별 분리 생성 (설계 재검토 2단계)** — **미착수**.
   위 "유료/프리미엄 리포트 품질 개선" 섹션 참고. 지금은 프롬프트 한 번의
   긴 자유 생성 + 계산된 사실 주입 + 기계적 검사/재시도로 대부분의 오류
   유형을 없앴지만, 분량 미달과 일부 새로운 유형의 사실 오류가 남아있음.
   완전히 해결하려면 리포트를 챕터/섹션 단위로 쪼개서 여러 번의 작은 API
   호출로 생성하고 코드로 조립하는 구조가 필요 — 지연시간/비용/엔지니어링
   비용이 커서 사용자와 우선순위 상의 후 진행할 것.
10. **프리미엄 리포트 최소 분량(min_words=3800) 현실성 재검토** — **미착수**.
    실제 API 테스트에서 재시도 2회를 다 써도 3357단어까지만 도달, 목표
    3800단어를 안정적으로 못 맞춤. 목표를 3200~3400 정도로 현실화하거나,
    9번 항목(챕터별 분리)으로 근본 해결할지 판단 필요.

## 사업 현황 메모 (텍스트, 코드 아님)

- 3일차(2026-09-27) 기준 자체 평가: 기술적 완성도는 높으나(약 40/100, 외부
  75/100 평가 대비) 법률 검토·라이브 결제·도메인·마케팅이 병목. 12월 초
  오픈 목표는 기술 쪽으로는 당길 여지가 있지만 비기술 병목이 실제 일정을
  결정함.

## 작업 방식 관련 메모

- 사용자는 Paddle/Render 계정 로그인을 직접 함 (보안상 Claude가 비밀번호
  입력 못 함) — Claude의 자동화 브라우저는 사용자 화면과 별개의 브라우저라
  로그인 세션 공유 안 됨. 사용자가 본인 브라우저에서 직접 로그인하고
  스크린샷을 보내주면 그걸 보고 안내하는 방식으로 협업함.
- 결제 테스트는 전부 Paddle **샌드박스**였고 실제 돈은 전혀 오가지 않음.
- 이 세션엔 이미지 생성 도구가 없음 — 사실적인 AI 생성 이미지가 필요하면
  사용자가 외부에서 만들어서 첨부파일로 보내줘야 함.


## ⚠️ Digistore24 입점 확정 시 사용자에게 반드시 알릴 것 (사용자 요청, 2026-10-09)
Digistore24 입점이 확정되면 곧바로 사용자에게 아래 두 가지를 말해줄 것:
1. EU 대표자 지정(GDPR 제27조) 필요 여부 — 한국 사업자가 EU 소비자에게 판매 → 변호사 확인 필요.
2. 궁합 상대방 개인정보 처리(정보 제공 의무/법적 근거) — 입력란은 이름·성별 선택으로 이미 완화함,
   그래도 상대방에게 처리방침 고지 의무가 있는지 변호사 확인 필요.
함께 확인: Digistore24 계약 법인(Inc. vs GmbH; 독일 판매는 GmbH 담당이라는 공개 안내) → AGB의 계약 당사자 문구 수정.


## 프랑스어 사이트 / palja.fr 계획 (2026-10-09)
- 현재: palja.de/fr/ (noindex). app.py가 Host가 palja.fr/www.palja.fr면 같은 앱이 프랑스어 사이트를 루트로 서빙(/, /cgv, /merci …), robots는 전체 Disallow.
- palja.fr 연결 시 할 일: Render에 커스텀 도메인 추가 + DNS, ALLOWED_ORIGIN에 https://palja.fr 추가,
  report_pipeline.SITE_BASE_URL(이메일 링크)와 fr 페이지 og:url을 도메인별로 분리, 공개 시점에 noindex 메타와 robots Disallow 제거.
- 프랑스어 Digistore24 상품(3개)은 독일어 승인 결과를 본 뒤 생성. 판매 페이지 URL=/fr/, 감사 페이지=/fr/merci.

## 🇫🇷 palja.fr 런칭 체크리스트 (도메인 구매 후)
1. 도메인 구매 → Render palja-api > Settings > Custom Domains에 palja.fr, www.palja.fr 추가 → 등록기관 DNS에 Render가 안내하는 CNAME/A 레코드 설정
2. Render 환경변수: `FR_SITE_BASE_URL=https://palja.fr`, `ALLOWED_ORIGIN=https://palja.de,https://palja.fr` (코드 준비 완료: 메일 링크가 palja.fr 루트 기준으로 바뀜)
3. static_site/fr/*.html의 og:url/og:image/canonical를 palja.fr 기준으로 교체
4. noindex 제거: fr 페이지 meta robots + `robots_txt`의 palja.fr Disallow 해제, sitemap 추가
5. Digistore24 프랑스어 상품 3개 생성(독일어 승인 후) → fr/index.html에 상품 ID 입력, 감사 페이지 /merci
6. 변호사 확인: médiateur, loi applicable, CGV
7. 프랑스어 연간 리포트/프리미엄/궁합 실생성 테스트 후 샘플 PDF 이미지 교체
(코드 테스트: palja.fr 호스트로 /, /cgv, /mentions-legales, /merci, /fr/... 모두 200 확인됨)

## 🇫🇷 프랑스어 전용 프롬프트 (2026-10-09)
- `prompts/fr/<이름>.json`이 있으면 lang=fr에서 우선 사용(없으면 독일어 기반+덧씌움). 현재 전용: **paid_report_prompt.json** (유료 연간). 남은 것: free / compatibility / premium.
- 모델: 프랑스어 연간 리포트는 `claude-sonnet-5-5`, thinking은 `{"type":"between_tools"}`로 끔(안 끄면 thinking이 max_tokens를 다 써서 빈 응답), max_tokens 12000. Haiku 대비 프랑스어 품질 우수(영어 단어 혼입/문법 오류 거의 없음). 비용은 Anthropic 콘솔에서 확인 필요.
- 검증 도구: Render 환경변수 `ADMIN_TEST_TOKEN` 설정 시 `POST /admin/test-report`(헤더 X-Admin-Token)로 결제 없이 생성·발송 테스트, `return_text:true`면 본문 반환. **출시 전/테스트 후 환경변수 삭제할 것.**
- 자동 검사 추가(i18n.fr_mechanical_issues): 독자(vous)를 성별 분사로 묘사, révèle/prouve/garantit, 희소성·긴박 표현, 'Feu en ciel' 직역, 영어 단어 혼입.
- ⚠️ 알려진 리스크: 리포트 생성이 약 190~250초 → gunicorn --timeout 300에 근접(재시도 발생 시 초과 가능), Digistore24 IPN은 빠른 응답을 기대. 출시 전 "웹훅은 즉시 OK 응답 + 백그라운드 생성"으로 전환 권장(독일어도 동일).
- 출시 전 필수: 프랑스어 원어민 교정(12개월 전체), ChatGPT 지적처럼 문법/표현 검수.

## 모델 구성 (A/B 테스트 후 확정)
- 유료 전 티어(연간/프리미엄/궁합, DE·FR): claude-sonnet-5-5 (thinking between_tools, max_tokens 12000)
- 무료 리포트·검증 호출: Haiku 4.5
- 궁합 Sonnet 테스트: 948단어, 두 사람 모두 반영, 호칭/한자 이상 없음

## 비동기 리포트 생성 (2026-10-09)
- Digistore24/Fungies 웹훅: 서명·중복·토큰 검증 후 즉시 "OK" 응답, 리포트 생성·발송은 백그라운드 스레드(`_start_fulfillment`). Paddle 웹훅(미사용)과 `/admin/test-report`는 기존 동기 방식.
- 서버 오류(5xx)는 1회 재시도(20초 후), 입력 오류(4xx/CalcError)는 재시도 없음. 최종 실패 시 order 표시 해제 + 운영자(CONTACT_TO_EMAIL, 기본 dionnie373@gmail.com)에게 알림 메일. pending 토큰은 남음.
- 한계: 생성 도중 서버 재시작(배포 등) 시 해당 주문 유실 가능 -> 배포는 주문이 없는 시간에. 환경변수 FULFILL_ASYNC=0이면 동기 방식으로 복귀.
- 테스트: tests/test_async_fulfillment.py (총 125개)

## 디자인 개편 (2026-10-10) — "Modern Korean System + 은은한 한지"

확정 방향: A안(구조적·현대적 오행 시스템) + 한지 느낌은 은은하게. B안의 붉은 기는 제외.

- **웹 히어로**: 사진(궁궐 노을, 인물) 제거. 한지 타일 배경(`static_site/images/hanji-tile.webp`, 31KB) +
  팔자 낙관(SVG, 글꼴 의존 없음) + 오행 5개 도형 줄(목→화→토→금→수). 한/불 `index.html` 동일.
  히어로 사진 3장은 삭제(git 이력에 있음). og:image는 `og-image.jpg` / `og-image-fr.jpg`.
- **PDF**: `pdf_design.py` (표지 + 오행 막대 차트 + 사주 기둥 표). `build_pdf(cover=True, overview_flowables=...)`,
  4개 상품(무료/연간/프리미엄/궁합) 모두 연결. 실패 시 예전 레이아웃으로 폴백. 한자 글꼴
  `fonts/NotoSerifKR-Hangul-SemiBold.ttf`(한글 약 30자, 재생성: `tools/make_korean_font.py`). 출생시각 모름이면
  시주를 "unbekannt"로 표시하고 오행은 3개 기둥으로 센다. **한자는 쓰지 않는다**(중국 느낌 → 한국 느낌 우선): 낙관 팔자, 오행 나무·불·흙·쇠·물, 사주 표는 병·진 같은 한글. 본문 페이지는 평평한 흰 바탕.
- **색 규칙**: 오행 색은 오행 도형·차트 전용(목 #3F7A63, 화 #C1442E, 토 #A97E2A, 금 #758492, 수 #26364F).
  주홍 #C1442E는 CTA·낙관·제목 밑줄. 프리미엄 타임라인은 잉크 톤(오행 색과 분리).
- **미확인**: 오행 순서·도형·색 배정(사주 전문가 확인), 프랑스어 문구(원어민), 실제 AI 본문이 붙은 PDF(첫 테스트 구매에서 확인).
- **법적 메모**: 사이트가 Google Fonts를 구글 서버에서 불러온다(개인정보처리방침에 고지는 되어 있음). 독일에서는
  동의 없는 Google Fonts 로딩이 경고장(Abmahnung) 사유가 된 판례가 있어, 글꼴 자체 호스팅(woff2)을 권장.

- **자체 호스팅 글꼴(2026-10-10)**: Google Fonts 호출 제거. `static_site/fonts/*.woff`(Fraunces 600, Work Sans 400/700/400 italic, 라틴 부분집합) +
  `fonts.css`, 서빙 경로 `/assets/fonts/`. 없는 중간 굵기(500)는 가장 가까운 파일로 대체됨. 개인정보처리방침(DE/FR) 문구 수정.
- **개인정보 메모**: `index.html` 하단 Digistore24 Trusted Badge 스크립트(승인 요건)가 페이지 로드 시 digistore24.com에 접속한다. 방침에 고지했다.
  배지가 쿠키를 심는지는 미확인 → 쿠키를 심는다면 동의 배너(TDDDG §25)가 필요. Digistore24에 문의 필요.


## 🇫🇷 palja.fr 런칭 준비 완료 (2026-10-10, 도메인 구매만 남음)
- 코드: palja.fr 호스트에서 fr 페이지의 og:url/og:image/CGV 문구/내부 링크를 palja.fr 기준으로 자동 치환(`_serve_fr_html`).
- 공개 스위치: Render 환경변수 `FR_PUBLIC=1` → noindex 제거 + canonical + robots Allow + sitemap(palja.fr). 미설정이면 비공개 유지(Disallow). /merci는 항상 noindex.
- 체크리스트 3·4번(og/canonical, noindex)은 코드로 처리됨. 도메인 구매 후 할 일:
  1. Render Custom Domains에 palja.fr, www.palja.fr + INWX DNS 레코드
  2. 환경변수 `FR_SITE_BASE_URL=https://palja.fr`, `ALLOWED_ORIGIN=https://palja.de,https://palja.fr`
  3. 접속 확인 후 (원어민 교정·Digistore24 프랑스어 상품 준비되면) `FR_PUBLIC=1`
- 테스트: tests/test_fr_host.py (총 135개)

## 프랑스어 법률 문서 자체 점검 (2026-10-10, 변호사 검토 아님)
- 수정: CGV(MoR 병기, TTC 표기, 필수 특성/호환성 정보, L224-25-1 적합성 보증 조문, 준거법=소비자 거주국법·관할=거주지, 조정인 플레이스홀더 제거), mentions légales(médiation 문구 확정), confidentialité(한국 적정성 결정 2022/254, 필수 제공 정보·자동결정 없음 고지).
- 남은 위험(사용자 판단 필요): ①GDPR 27조 EU 대리인(한국 사업자, 상시 제공이라 면제 불확실) ②Digistore24가 계약 상대(MoR/재판매자)인지에 따른 CGV 문구 정합 ③LCEN: 호스팅사 전화번호 미기재 ④"relecture juridique 없음" 배너는 유지(진실한 고지) — 제거는 사용자 결정 ⑤독일어 AGB §7/§8/§327은 별도 점검 예정.
- DE AGB 자체 점검(2026-10-10): §1 MoR/Vertragspartner 병기, §2 PDF 호환성·DRM 없음(Art. 246a EGBGB 정보), §5 면책 문구에 "zu vertreten" 제한 추가(§309 Nr.7 BGB 위험 제거). §7/§8/§9는 §327h BGB·§309 기준으로 유지(큰 문제 없음).
- 사용자 결정(2026-10-10): 변호사 검토 없이 운영, GDPR 27조 EU 대표자 지정 안 함(위험 감수). → 경고 배너는 중립 문구("일반 정보이며 개별 법률 자문을 대체하지 않음")로 교체. 매출 증가·민원 발생 시 재검토.


## Digistore24 프랑스어 상품 (2026-10-10)
독일어 상품을 복제해 언어=French, 판매 페이지=https://palja.fr/, 감사 페이지=https://palja.fr/merci 로 설정. 승인 요청은 **아직 안 보냄**(상태 New).
- 746476 Palja FR Rapport annuel — 9,90 € (EUR, 부가세 포함)
- 746480 Palja FR Carte de vie premium — 24,90 €
- 746481 Palja FR Test de compatibilite — 4,90 €
`app.py`의 DIGISTORE24_PRODUCT_TIER_MAP에 3개 ID 추가(env `DIGISTORE24_PRODUCT_ID_*_FR`로 덮어쓰기 가능), `static_site/fr/index.html`에 ID 반영.
남은 일: 복제본의 가격 24,90/4,90 확인, 주문서/감사 페이지 문구 점검, Test Pay, 승인 요청(사용자 확인 후), FR_PUBLIC=1.

### Digistore24 프랑스어 상품 승인 요청 (2026-10-10 밤)
- 746476 / 746480 / 746481 모두 "지금 승인 요청"(pending)으로 저장 완료. 독일어 3개는 10/03부터 심사 중.
- 요청 전에 fr/index.html·fr/merci.html에 Digistore24 Trusted Badge 스크립트(독일어와 동일한 ID 48337/48338)를 추가함 (커밋 c6a8cbf).
- 체크리스트 항목 확인: 테스트 구매 3종 완료, 반품 정책 60일(계정 설정 "60 Tage Geld-zurück-Garantie", 전 상품 적용)과 판매 페이지 문구 일치, 가격 일치.
- Anthropic API 크레딧 소진으로 서비스가 한 번 중단됨 → US$25 충전, 자동 충전 OFF, 월 지출 한도 US$40으로 설정.
- 남은 일: 프리미엄·궁합 PDF 메일 도착/프랑스어 확인, 프랑스어 원어민 교정 후 FR_PUBLIC=1 설정, 승인 결과 확인.
- 참고: 배지 문구가 독일어로 표시됨(Digistore24 배지 언어 설정 확인 필요).

## 시주 미상 가짜 정오 시주 수정 + PDF 레이아웃 (2026-10-11 새벽)
- 출생 시각 미상이면 `Saju.from_birth(hour_known=False)`로 시주 없이 계산(오행 개수·용신·AI 프롬프트 모두 3기둥 기준). DE/FR 공통.
- PDF: 목차 KeepTogether, 소제목+구분선+다음 문단 KeepTogether, 프랑스어 문장부호 nbsp, 궁합 개인 프로필 제목 중립화(DE/FR).
- 검증: 프랑스어 궁합 Test Pay 실주문 → 본문 숫자와 차트 일치, 빈 페이지 없음(6p). 독일어 실주문 검증은 하지 않음(단위 테스트만).
- 프랑스어 원어민 교정은 하지 않기로 함(FR_PUBLIC은 미설정 유지).
- 미해결: paid_report_prompt 자동 재생성 금지어 검증 경고, Digistore24 배지 독일어 표시, 승인 결과 대기(FR 3개·DE 3개), 티켓 #3916303.

## 승인 대비 전체 점검 (2026-10-11)
- 확인됨(문제 없음): DB(DATABASE_URL) 설정됨, Render Starter(상시 가동, Frankfurt), 멱등성/재시도/실패 알림 구조, 법적 페이지·감사 페이지·환불 문구(DE/FR), palja.de 메일 인증(Brevo DKIM+DMARC p=none).
- 수정: 고객 메일 링크 onrender.com→palja.de, sitemap/robots 도메인, 실결제 IPN 거부·서명 실패 시 운영자 알림, Anthropic 429/5xx/529 재시도+타임아웃 280초, DE/FR 면책 문구 부정형 허용(과학적 표현 금지어 오탐).
- 판단 필요(사용자): 연락처가 개인 Gmail, 프랑스 소비자 조정관(médiateur) 문구, 환불은 수동(메일 접수→Digistore24에서 처리), API 잔액 알림 설정, FR_PUBLIC, 독일어 실주문 미검증.

## 스페인어(es) 사전 준비 — es-prep 브랜치 (2026-10-11, main 미병합·미배포)
- 언어 레지스트리화: i18n.PROMPT_BLOCKS/STRINGS/MECHANICAL_ISSUES/DESTINY_RE, pdf_design STRINGS/ELEMENT_NAMES, app._LANG_DEFAULT_LOCATION/_MSG. de/fr 동작 불변(기존 151 테스트 통과).
- 스페인어 결정(사용자 확인 필요): 호칭 tú(비격식 단수, español neutro), 오행 Madera/Fuego/Tierra/Metal/Agua, 기본 위치 Madrid, PDF 푸터 palja.es(도메인 미정).
- /es/ 페이지 7개(index, aviso-legal, condiciones, privacidad, desistimiento, contacto, gracias): 전부 noindex 초안, 원어민/법률 검토 전. Digistore24 상품 ID·Trust Badge 비어 있음(상품 생성 후 채움).
- 공개 전 필요: Digistore24 ES 상품 3개 + 승인, ES 상품 ID를 index.html·app.py 티어 맵에 연결, 도메인(palja.es?) + 호스트 라우팅, 실제 ES 주문 테스트, og-image(현재 fr 이미지 재사용), 법적 문구 검토.
- (2026-10-11 밤 추가) 스페인어 유료 연간 리포트 전용 프롬프트 prompts/es/paid_report_prompt.json (프랑스어와 동일 구조; 프리미엄/궁합은 FR처럼 공용 프롬프트+언어 전환 블록). 호스트 라우팅은 Render 환경변수 ES_DOMAIN(도메인), ES_PUBLIC=1(공개), ES 상품 ID는 DIGISTORE24_PRODUCT_ID_PAID_ES / _PREMIUM_ES / _COMPATIBILITY_ES. og-image-es.jpg 추가.

## Digistore24 스페인어 상품 생성 (2026-10-12)
FR 상품을 복제해 언어=Spanish, 판매 페이지 https://palja.es/, 감사 페이지 https://palja.es/gracias 로 설정. 승인 요청은 **아직 안 함**(Don't request approval yet).
- 746748 Palja ES Informe anual — 9,90 € / 746751 Palja ES Mapa de vida premium — 24,90 € / 746753 Palja ES Test de compatibilidad — 4,90 €
- 주문서 상품 설명(TinyMCE)을 스페인어로 교체 완료. ⚠ Chrome 자동번역이 켜진 상태에서 저장하면 입력한 텍스트가 한국어로 번역돼 저장됨 → 번역 안 된 상태에서 저장하고 재조회로 검증할 것.
- 코드: app.py 기본 ID 맵 + static_site/es/index.html에 ID 반영(커밋 d0b0426). Trusted Badge는 아직 없음.
- 남은 일: 실주문 테스트(구매자 정보·결제는 사용자), 스페인어 PDF 품질 확인, 승인 요청(사용자 확인 후), 원어민/법률 검토, ES_PUBLIC=1.
- palja.es DNS는 INWX(@ A 216.24.57.1, www CNAME palja-api.onrender.com), Render 인증·인증서 완료. 발신 메일은 palja.de(Brevo 인증됨) 공용이라 별도 인증 불필요.

### 스페인어 법률 점검 (2026-10-12, AI 검토 — 변호사 자문 아님)
- 수정: ES 약관 §5(잘못된 주소 면책 → 재발송 약속), §8(경과실 책임 제한 문구 삭제: TRLGDCU 불공정약관 위험).
- 남은 위험(사용자 판단): ①art. 103 m 3요건 중 "사업자의 확인서(art. 98.7)" — 우리 메일엔 없음, Digistore24 주문확인 메일이 대신하는지 미확인 ②Digistore24 상품 설정에서 "0일 철회권(서비스 제공 후 환불 방지)" 설정이 "권한 없음"으로 비활성 → 14일 내 환불 요청을 Digistore24가 막아주지 않을 수 있음(60일 보증이 있어 실무 영향은 작음) ③Trusted Badge가 쿠키를 심으면 LSSI art. 22.2 동의 필요(미확인, Digistore24 문의) ④GDPR art. 27 EU 대리인 ⑤조항 번호(115 bis 이하 등) 변호사 확인 필요 ⑥원어민 교정.

### Trusted Badge 스페인어 전용 교체 (2026-10-12)
- ES 판매페이지 배지 48515, 감사페이지 배지 48516 (스페인어, 소득 면책 문구 OFF)로 교체. DE 배지 48337/48338은 독일어+면책 ON 그대로(FR 페이지도 아직 사용 중).
- 정정: ES/FR 유료 리포트 메일에는 이미 철회권 소멸 확인 문장(i18n.py `withdrawal_confirmation`, `_fr_email_template`)이 들어가 있음. 이전 grep이 report_pipeline.py만 봐서 놓침. 추가 작업 불필요.
- FR 페이지 배지도 프랑스어 전용으로 교체(판매 48517, 감사 48518, 소득 면책 OFF). DE 페이지만 독일어 배지 48337/48338 유지.

### 스페인어 보고서 실물 검수 (2026-10-12)
- 정식 경로(palja.es 폼 → Digistore24 TEST PAY)로 연간/프리미엄/궁합 3종 테스트 주문 → 모두 스페인어 PDF 메일 수신 확인(연간 12쪽, 프리미엄 11쪽, 궁합 6쪽). 문법·톤·사실 일치 양호.
- 발견·수정(프롬프트 보강, i18n.py ES override): 궁합이 두 사람에게 "ustedes/Tomen/sus"(라틴아메리카식 격식체)를 씀 → 3인칭/이름으로 쓰도록 금지 / 프리미엄의 "Si tuviera que quedarse", "Agua se acompañaba" 문법 오류 → 정관사·가정문 규칙 추가. 수정 후 재생성 검증은 아직 안 함(다음 실주문 때 확인).

### IPN 자동 비활성화 재발 (2026-10-12)
- 원인: 직접 결제창으로 한 TEST PAY 테스트 주문(토큰 없음)에 서버가 400을 반복 → Digistore24가 IPN 353269를 자동 비활성화.
- 수정: api_mode=test + 토큰 없음이면 200(ignored)으로 응답(app.py, 테스트 추가). 실결제(live) 토큰 누락은 기존대로 400+운영자 알림.
- 후속: Digistore24에서 IPN 353269 ACTIVE=YES로 재활성화 필요(배포 후).

### 독일어 상품 URL 설정 오류 수정 (2026-10-12)
- 원인 추정: 독일어 상품 740708/740939/740941의 Digistore24 "판매 페이지"가 결제창 자체(checkout-ds24.com/product/…)로, "감사 페이지"가 비어 있었음(승인 7일 지연 가능 원인). FR/ES는 정상.
- 수정: 판매 페이지=https://palja.de/ , 감사 페이지=https://palja.de/danke 로 3개 모두 저장, 승인 상태는 Pending 유지 확인.

### 9개 상품 전수 점검 (2026-10-12)
- 점검 항목: 언어, 상품 유형(원격 서비스), 판매/감사 페이지 URL, 가격(9.90/24.90/4.90), 주문서 설명 언어, 환불 정책(60일). 독일어 URL 오류 3건 외 문제 없음.
- app.py: 독일어 premium/compatibility 상품 ID(740939/740941)가 환경변수 전용이라 미설정 시 결제 후 거부됨 → 기본값 추가(환경변수 우선).

## 2026-10-13 Digistore24 컴플라이언스(Danny) 회신 대응
- 10/13 00:16 KST 회신: (1) DE 리셀러 계약 선행 필요(사용자가 계정 > Account details > Reseller contracts > "Conclude B2B contract" 클릭), (2) 타깃 시장(국가/언어) 답변 필요: DE=독일/독일어, FR=프랑스/프랑스어, ES=스페인/스페인어, (3) 수정 요청: 트러스트 배지 제거, 푸터 "Privacy Policy" 링크+수신거부 안내, 모든 가격 최소 $10 상당, 구매버튼 근처 가격 표시+Digistore24 체크아웃 연결, 테스트 구매용 납품 활성화. 48영업시간 내 답변 없으면 rejected.
- 적용 완료: 6개 페이지 배지 스크립트 제거(승인 후 재삽입 가능: DE 48337/48338, ES 48515/48516, FR 48517/48518), 푸터 "… / Privacy Policy" 라벨, 개인정보처리방침 9항(Werbe-Mails·Newsletter 수신거부) DE/FR/ES 추가, 방침 7항의 배지 문구 삭제.
- 미결: 궁합 상품 4,90 € (≈$5.6)는 최소 $10 미만 → 가격 결정 필요. 테스트 구매는 팔로 폼 경유 시 납품됨; 토큰 없는 직접 체크아웃은 납품 불가(테스트 주문은 200 무시).
- Fungies: 10/8 Malvin이 한국 Stripe라 KRW만 표시, EUR 가능 여부 확인 중 → 10/12 후속 메일 발송. Digistore24 티켓 #3916303에 10/12 문의 발송(→ Danny 회신).
- 10/13 진행: DE 리셀러(Digistore24 GmbH) B2B 계약 체결 완료(사용자 위임). 궁합 상품 3개(740941/746481/746753) Digistore24 가격 4,90→9,90 EUR 변경·확인, 사이트/약관/메일 문구도 9,90으로 변경(푸시 bd39d22). 제품목록에 DS-de "Request approval" 버튼이 새로 생김(DS-us는 대기중) — DS-de 승인 요청은 Danny 답장 발송 후 진행 예정.
- 미완(사용자 전용): 2단계 인증(GmbH 약관 §9 필수), 정산 계정(payout account), 세금번호/VAT ID.
- 이 대화에서 Danny 회신 초안: 타깃 시장(DE/FR/ES), 배지 제거·푸터·가격·구매버튼·계약 완료 보고, 테스트 구매는 판매 페이지 주문 폼 경유 안내. 사용자 확인 후 발송.

## 2026-10-13 (추가) Digistore24 계약/승인 라우팅
- 계약 체결: DS-de GmbH, DS-ie MSLW Limited (UK LTD/DS-us는 미체결 유지).
- 라우팅 결정: 독일어 상품(740708, 740939, 740941) → DS-de 승인요청; 프랑스어/스페인어 상품(746476, 746480, 746481, 746748, 746751, 746753) → DS-ie 승인요청 (전부 pending 확인).
- 부수 pending: 746476/746751의 DS-de, FR/ES의 DS-us (철회는 선택).
- Danny에게 영어 답장 발송 완료(FR/ES를 GmbH 승인으로 커버되는지 질문 포함) → 답변 대기.
- Fungies 독촉 메일, Digistore24 상태 문의 발송 완료.
- 사용자 직접 필요: 2FA 활성화(GmbH 약관 필수), 지급 계좌, 세금번호/VAT ID/전화번호.
- 승인 후: Render ES_PUBLIC=1, 0일 반품권 요청, palja.es 정식 폼 흐름 재테스트, 배지 재삽입은 Danny 확인 후.

## 2026-10-14 정리
- Fungies: 한국 Stripe로는 EUR 불가, 해외 법인 필요(Malvin 최종 답) → 사실상 제외, Digistore24 단일 경로.
- FR/ES 랜딩에 PDF 미리보기 섹션 추가(실제 파이프라인으로 렌더한 샘플; static_site/images/pdf-preview-{cover,body}-{fr,es}.jpg). DE와 구조 동일 확인.
- Digistore24 승인 요청 최종: DE 상품 3개→DS-de, FR/ES 6개→DS-ie. DS-us 빨간 금지표시는 "독일어 상품은 독일 대리점에 제출" 거부 사유(정상). Danny에게 라우팅 안내 메일 발송.

## 2026-10-14 공개 전환
- Render 환경변수 ES_PUBLIC=1, FR_PUBLIC=1 설정 → palja.es/palja.fr noindex 제거·canonical·robots Allow·sitemap 확인(감사 페이지는 noindex 유지). DE는 스위치 없이 처음부터 공개(noindex 없음).
- 구매 버튼: 입력창(모달) → Digistore24 결제로 이동, 철회권 포기 체크박스 제거(Danny 요청), 서버도 withdrawal_consent 불필요(Digistore24 경로). Danny에게 수정 완료 답장 발송.
- IPN #353269는 활성(Y) 상태 확인. FR/ES 번역 재점검(ES 버튼 Pedir→Comprar만 수정).
- 대기: Danny 심사 결과/테스트 구매.

## 2026-10-14 법적 페이지 전수 점검
- FR/ES retractation·desistimiento: 고아 제목("Perte anticipée…")과 포기 잔여 문장 삭제(60일 보증 문장은 유지).
- 개인정보 페이지(DE/FR/ES) 섹션 번호 정정(뉴스레터 8, 연락처 9).
- 판매자(Merchant of Record) 표기: DE=Digistore24 GmbH, FR/ES=Digistore24 (MSLW Limited, 아일랜드). 주소는 임의로 적지 않고 digistore24.com 참조.
- FR/ES 법적 페이지의 noindex는 소스에 남아 있고 FR_PUBLIC/ES_PUBLIC=1일 때 서버가 제거(감사 페이지 제외).

## 2026-10-14 독일어 판매 개시 점검
- DS-de(Digistore24 GmbH) 승인 완료: 740708 / 740939 / 740941 (검증: 상품 목록). FR/ES 6건은 DS-ie 승인 대기.
- 구매 흐름(연간·프리미엄·궁합 → 결제 페이지, 이메일+토큰 전달) 라이브 확인. 결제 후 웹훅→PDF는 실주문으로만 확인 가능.
- 보증금 30일(300달러 이상 결제 상품), 환불 60일 유지(0일 요청 안 함).
- palja.de 홈 canonical 추가, sitemap의 TODO 주석 제거, 오래된 '승인 대기중' 주석 정리.

## 2026-10-15 FR/ES 승인 현황 (DS-ie)
- 승인: FR 746476(Rapport annuel), 746481(Test de compatibilité) / ES 746748(Informe anual), 746753(Test de compatibilidad).
- 심사 중: FR 746480(Carte de vie premium), ES 746751(Mapa de vida premium) — 승인 전까지 fr/index.html, es/index.html의 프리미엄 버튼을 비활성("Bientôt disponible"/"Próximamente")으로 둠. 승인되면 disabled 속성, 배경색(#211D1A), 문구(Commander la carte de vie — 24,90 € / Comprar el mapa de vida — 24,90 €), cursor를 원복할 것.
- 프리미엄 안전보장 기간 30일(300달러 이상 결제 상품 규정), 15개 판매 후 해제 요청 가능.

## 2026-10-16 FR/ES 프리미엄 "end product 개선" 요청 대응
- Danny(DS-ie 컴플라이언스) 회신: 746480/746751은 "end product를 개선"하라며 미승인. 승인된 4개는 FR/ES 연간·궁합.
- Render 로그 근거: Digistore 심사팀 테스트 구매가 10/15 00:47~01:13 KST에 있었고, ES 프리미엄 리포트 3건 모두 자동 검증 실패(분량 2,917~3,019단어 < 최소 3,200 / 금지어 revela·demuestra·garantiza / 희소성·긴박감 표현 / 숫자 사실 오류). 검증 실패해도 발송은 진행되는 구조라 결함 있는 PDF가 그대로 전달됨. (10/10 내 FR 테스트도 동일: 3,028단어, 성별 일치 분사, 금지어.)
- 원인 추정: FR/ES 프리미엄은 독일어 프롬프트에 언어 전환 블록을 덧씌우는 임시 방식이었음(연간 리포트는 전용 프롬프트).
- 조치: prompts/fr/premium_report_prompt.json, prompts/es/premium_report_prompt.json 신규(native_lang 지정, 연간 전용 프롬프트와 같은 구조 + 독일어 프리미엄 규칙 이식). 목표 3,400~4,400단어, 기간별 최소 230단어/현재 대운 350~420단어, 금지어·성별 일치·'primera/última vez' 등 기계검사 항목을 프롬프트에 명시, max_tokens 14,000.
- 독일어 원본의 모순(다른 시기 120~150단어 vs 시기당 최소 200단어)은 후자로 통일.
- 미검증: 로컬에 ANTHROPIC_API_KEY가 없어 실제 생성 테스트는 못 함. 배포 후 Danny 재테스트 구매 → Render 로그의 `[report_pipeline] lang=fr|es premium` 경고/단어수로 확인. 확인 전까지 FR/ES 프리미엄 버튼은 비활성 유지.

## 2026-10-17 FR/ES 프리미엄 버튼 원복
- Danny(DS-ie)가 "판매 페이지 버튼이 꺼져 있어 주문 폼에서 직접 테스트 구매 → 상품 미배달"이라고 알려옴. 직접 주문 폼 구매는 토큰/출생정보가 없어 서버가 무시하는 것이 설계(정상 흐름은 사이트 버튼 → 토큰 → 결제창).
- 조치: fr/index.html, es/index.html 프리미엄 버튼 원복(disabled 제거, #211D1A, "Commander la carte de vie — 24,90 €" / "Comprar el mapa de vida — 24,90 €").
- 미검증: 새 FR/ES premium 프롬프트의 실제 생성은 아직 한 번도 못 돌려봄. 사용자 테스트 결제 → Render 로그(`[report_pipeline] lang=fr|es premium`)로 확인 후 Danny에게 회신.

## 2026-10-17 타임아웃 정리: Claude 생성 호출을 스트리밍(SSE)으로
- 웹훅 쪽은 이미 "즉시 OK + 백그라운드 생성"(FULFILL_ASYNC, claim/recovery)이라 Digistore24 타임아웃 문제는 해결된 상태(위 571행 메모는 낡음).
- 남은 진짜 위험: 비스트리밍 호출은 읽기 타임아웃 280초가 곧 총 생성 시간 상한 → FR/ES 프리미엄(max_tokens 14,000)이 넘기면 같은 요청이 반복 실패.
- 조치: report_pipeline._post_anthropic(stream=True) 추가, call_claude / call_claude_checked 재생성 호출이 사용. 조각 사이 타임아웃 120초(STREAM_READ_TIMEOUT), 1회 총 시간 상한 480초(STREAM_TOTAL_DEADLINE). 중간 오류 이벤트는 ConnectionError로 올려 기존 재시도 경로 사용. 검증용 호출(validate_report_consistency)과 이메일은 그대로.
- 테스트: tests/test_streaming.py (SSE 조립/오류/재시도/마감, 총 216개). 실제 API로의 검증은 무료 가입(Haiku) 실행으로 확인할 것.
- 주의: recover_stalled_orders의 RECOVERY_STALE_SECONDS(12분)보다 재시도 합산 시간이 길어질 수 있음(기존에도 동일).


## 2026-10-28 무료 프로필 "웹 즉시 결과" 개편 (브랜치 feature/instant-result, 푸시 승인 대기)
- 무료 프로필을 이메일 대신 웹 화면에서 바로 보여준다: POST /profile (AI·메일 없음, 계산 + profile_view.py 고정 문구 DE/FR/ES/EN).
  결과 아래에 Jahresreport/Lebenskarte 안내, 맨 아래에 "PDF 이메일로 받기"(선택, 기존 /signup + via_result=true).
- 출생지를 못 찾아 기본 도시로 대체되고 출생 시각이 있으면 422(place_not_found)로 더 큰 도시 입력을 요청.
- 새 퍼널 이벤트(/api/ev): res_ok, res_err, res_up_view, res_up_paid, res_up_premium, res_pdf_open, res_pdf_ok (대시보드에 표시).
  무료 프로필 집계(signup_meta)는 /profile 성공 시 기록, /signup은 via_result면 기록 생략(중복 방지).
- FR/ES 페이지에도 익명 방문/이벤트 집계 스크립트를 추가(방침 문구 갱신). DE/FR/ES 방침에 웹 즉시 결과 문구 추가.
- /en/ 영어 파일럿(noindex): 무료 결과 + "영어 리포트 관심" 버튼(fake door, 이벤트 res_up_paid). 영어 상품·결제·법적 고지는 아직 없음.

## 2026-10-29 영어(글로벌) 버전 + Digistore24 USD 상품 3종 승인 요청
- 페이지: palja.de/en/ (index, privacy, legal-notice, terms, refund, thank-you), noindex. 국가 폴백(country_defaults.py), `/profile` 즉석 결과.
- DS24 상품(USD): 756320 연간 리포트 $10.00 / 756325 생활지도 프리미엄 $24.90 / 756333 궁합 $10.00. app.py 기본 ID 맵 + en/index.html 반영. 가격은 DS24 최소 ≈$10 때문에 9.90 → 10.00으로 올림.
- 테스트 구매 3종(TEST PAY) 완료, 영어 PDF 메일 3종 수신(사용자 확인 "메일 다 왔어"). PDF 내용 정독 검수는 아직.
- Trusted Badge: US Inc. 체크리스트가 배지 추가를 요구 → 영어 전용 배지 생성(판매 48991, 감사 48992, 소득 면책 OFF), en/index.html·en/thank-you.html에 삽입, 개인정보 방침에 고지. (DE/FR/ES 배지는 10/13 DS24 요청으로 제거된 상태 그대로.)
- 승인 요청: 3개 상품 모두 US Inc./MSLW(아일랜드)/GmbH에 "지금 승인 요청" 저장 확인(재로딩으로 확인). 요청 절차: 저장 클릭 → 체크리스트 모달 3개 동의 → 저장 한 번 더.
- 남은 위험: 법적 문서는 AI 초안(변호사 검토 전); 도메인 palja.one 미구매; 실제 모델 영어 리포트 품질 장기 검증 필요; 배지 재삽입이 DE 컴플라이언스 요청(10/13)과 충돌할 수 있어 문의 필요 시 티켓 #3916303.

## 2026-10-31 palja.one 개통 + 언어 전환 버튼
- palja.one: app.py 호스트 모드(루트=영어 사이트, canonical, robots/sitemap), Render 커스텀 도메인 인증·인증서 완료, DNS는 INWX(@ A 216.24.57.1, www CNAME palja-api.onrender.com). INWX 기본 주차 A 레코드(185.181.104.242, 이름 공란)는 삭제함(남기면 Render 인증 실패). `*` 와일드카드 A는 그대로.
- Search Console: https://palja.one/ URL 접두어 속성 등록(HTML 파일 자동 인증), /sitemap.xml 제출, 홈 색인 요청.
- DE 색인 요청: /wissen/, yin-und-yang-saju, saju-und-bazi-unterschied, koreanisches-tierkreiszeichen-ddi. 나머지 DE 지식글·ES/FR 홈은 이미 색인됨.
- 4개 홈에 언어 전환 드롭다운(DE/FR/ES/EN)과 hreflang(x-default=palja.one) 추가(main 푸시, 188f5ad).
- Digistore24 승인 현황: DE·FR·ES 상품 승인(FR/ES 프리미엄도 목록상 승인 표시, 사이트 버튼 복구 여부 미확인), EN 3개는 DS-de 승인/DS-us·DS-ie 보류. 승인팀(genehmigung@digistore24.com) 스레드에 국가 무관 판매 가능 범위·절차 문의 발송(10/31 03:12), 답변 대기. FR/ES를 DS-us에 요청하려면 배지 확인 항목 때문에 배지 재삽입 필요(보류).

## 2026-11-01 결정: 메인 사이트 = palja.de (DE)
- TikTok/Instagram/YouTube/Threads는 독일어 콘텐츠 → palja.de로 연결. 영어 SNS 계정은 새로 만들지 않음.
- Pinterest만 핀 언어대로 연결(de→.de, en→.one, es→.es; fr은 링크 차단으로 보류).
- 영상 캡션/설명 링크에 출처 태그 부착: TikTok `?src=tt`, YouTube `?src=yt`, Instagram `?src=ig`(프로필 링크는 기존 ig-bio/th-bio/yt-profile 유지).
- 14일 대시보드(11/1): DE PV119/무료18, EN 46/3, FR 11/1, ES 10/1, 결제 0. src=none 85%.
- 11/7 판단 시 src별 유입·언어별 전환 재검토.

## 2026-11-02 변경 기록: 공유 문구 (모니터링 기간 중 유일한 변경)
- 변경 시각: 2026-11-02 00:10 KST. static_site/index.html의 SH.share / SH.body만 수정.
- 전: "Mein Elementetyp: {n} – und deiner?" / 본문 "Schau mal… Kostenlos auf palja.de"
- 후: "Ich bin „{n}“ – welcher Elementetyp bist du?" / 본문은 한 줄 + 링크
- 11/7 판단 시 공유율(카드 표시→공유)과 src=share 유입을 이 시각 전/후로 나눠 볼 것. 되돌리기: git revert.

## 2026-11-03 변경 기록: 두 사람 궁합 관계 계산 추가 (모니터링 기간 중 두 번째 변경, 사용자 지시)
- 시각: 2026-11-03 KST 밤. 사용자: "아무도 신청한 적 없으니 모니터링과 무관, 스위치 없이 지금 적용". 궁합 구매는 이 시점까지 0건.
- 새 파일 `pair_relations.py`: 두 사람 기둥을 교차 비교해 육합·충·파·해·원진·귀문·형(부분)·반합(왕지 포함 8쌍)·같은 삼합 그룹·천간합을 기록. 일지-일지=핵심, 나머지=보조(프롬프트에는 최대 4개). 한 쌍의 모든 관계 기록, 점수 합산 없음.
- 제외: 방합, 천간충, 합화 판정, 용신 보완, 교차 자형, 삼형 완성 판정, '합이 형충을 푼다' 규칙.
- `report_pipeline.run_compatibility_signup`이 `relations_facts` 변수를 프롬프트에 전달(계산 실패 시 FALLBACK_FACTS로 해당 섹션만 생략). 독일어 `prompts/compatibility_report_prompt.json`에 사실 블록, 섹션 3-2(Tageszweig 관계, ~10%), 서술 규칙(독일어 표현 매핑, 단정·한자·합화 금지) 추가. FR/ES/EN 프롬프트는 아직 미적용(변수는 무시됨).
- 귀문관살 표 수정(1d39adc): 원진과 표를 공유하던 버그 → 귀문 子酉·寅未, 원진 子未·寅酉.
- 근거 수준: 원진 6쌍만 논문(김만태, 정신문화연구 36(3)) 확인. 귀문·부분 형·반합 범위는 현대 실무 기준. 설계 문서: Claude 문서 "Palja 두 사람 궁합 엔진 설계안 (2026-11-03)".
- 테스트: tests/test_pair_relations.py, tests/test_wonjin_gwimun_pairs.py (로컬 28개 통과). 이 환경엔 flask/reportlab/requests가 없어 기존 전체 테스트는 못 돌림(기존 baseline도 동일하게 import 오류) → 배포 환경 확인 필요.
- 되돌리기: `git revert <이 커밋>` (프롬프트와 파이프라인 연결이 함께 되돌아감). 실제 LLM 출력(독일어 리포트)은 이 환경에서 생성해 보지 못함(API 키 없음) — 첫 실제 궁합 주문/테스트 후 PDF 정독 필요.

## 2026-11-03 변경 기록 2: 궁합 리포트 v2 (장면 후보·패턴 별명·구조 조정)
- 시각: 2026-11-03 밤(KST). 범위: 독일어 궁합 프롬프트(`compatibility_report_prompt.json`)와 `pair_scenes.py`(신규), `pair_relations.relations_for_report`.
- 내용: 관계 종류별 일상 장면 후보 은행(독일어, 가능성 어조) + 패턴 별명. 코드가 지지 글자·위치로 후보를 결정적으로 선택해 프롬프트에 전달(최대 3개, 같은 family 중복 금지). 귀문관살은 장면 없음.
- 프롬프트: 3-2 섹션(지지 관계)을 가장 긴 섹션(~25%)으로, 오행 설명은 차이가 큰 2개로 축소, 분량 700~950단어, 도입부에 "Euer Muster: <별명>" 한 줄, 개인화 규칙 9개 추가(문장 첫머리 대문자 Ihr 금지 포함).
- 되돌리기: `git revert` (이전 상태 950cc71). FR/ES/EN 프롬프트는 변경 없음.
- 한계: 실제 LLM 출력은 미검증(API 키 없음). 첫 실제 주문 PDF의 3-2 섹션과 분량·장면 품질을 확인할 것. 후보 문장은 ChatGPT 초안을 가공했고 독일어 원어민 교정을 받지 않았다.
- 2026-11-03 밤 추가: 실제 생성 PDF(1984.9.27 남 / 1985.11.11 여) 검토 후 프롬프트 보강 — 'Person As' 소유격 금지, 일지 무관계 문장은 마지막 문단, 전통 읽기와 장면 분리, 섹션 2→4 반복 금지, 천간합 기둥 정확히 표기, 분량 700~900. 남은 문제: 마지막 페이지에 한 줄만 남는 PDF 레이아웃(과부 줄).
- 2026-11-03 밤 추가 2: 분량 750~1000단어로 복원(반복으로 채우지 말 것), 보조 관계 표시 한도 4→6(두 번째 육합·같은 삼합 그룹 누락 방지), PDF 본문 스타일에 allowWidows/allowOrphans=0(마지막 한 줄만 다음 페이지로 넘어가는 문제 방지; 렌더 미검증 — 다음 실제 PDF에서 확인).
- 2026-11-03 밤 추가 3: 두 번째 실제 PDF 검토 후 — 프롬프트(Hang/Neigung 등 행동 추측 동의어와 오행 의인화 금지, 일지 무관계 안내 1회) 보강. PDF: build_pdf가 마지막 페이지가 거의 비면(사용 25% 미만, 3쪽 이상) 위·아래 여백을 줄여 한 번 더 만들고 페이지가 줄 때만 교체(`_TailProbe`, `_build_pdf_once`). 실패 시 첫 PDF 유지. 이 환경에는 reportlab이 없어 렌더 미검증 — 첫 실제 PDF에서 확인하고 문제 시 `git revert`.

## 2026-11-04 궁합 v3 / 다국어 / 미리보기
- 궁합 리포트 v3(연인 전용, 구체 장면 중심) DE·EN·FR·ES 적용, 언어별 장면 오버레이(prompts/scenes/<lang>.json).
- UI: 헤더 링크·궁합 섹션 가격표 위로 이동·모바일 PDF 미리보기 스와이프·면책 통합·출생시간 노출.
- FR: 서술은 vous, 따옴표 안 연인 대사만 tu 허용(i18n.fr_mechanical_issues).
- 신규: 궁합 무료 미리보기(/compat-preview, AI·메일 없음) + 공유 PNG(/compat-card, 이름·날짜·장소 없음), 4개 언어 페이지 버튼. 이벤트 compat_preview, compat_card_share.
- TODO: Render 환경변수 ADMIN_TEST_TOKEN 삭제(테스트 끝나면).

## 2026-11-04 마케팅/운영 기록 (저녁, 소셜 작업 폴더: /home/claude/social)
- 방향 확정(사용자): 11월=띠 궁합, 12월~연초=2027 신년운세. 2027=정미년=붉은 양(Rotes Feuer-Schaf).
- 핀터레스트: 독일어 띠 궁합 핀 16개(pins/kompat, queue.json) — kg1~kg4 게시 완료, 이후 하루 4개(kp1~kp6, kc1~kc6). 신년운세 핀 12개 준비(pins/n27, queue.json; 붉은 배경, 생년 1966~2005, 띠별 2027 한줄운세) → 12/1부터 하루 4개. 생성 스크립트 pins_kompat_de.py, pins_2027_de.py.
- 핀터레스트 palja.one/.fr/.es 스팸 차단: 11/4 21:10 도움말 "사이트 차단 이의 신청" 제출(답변은 dionnie373@gmail.com). 답 오기 전 EN/FR 핀 보류. 프로필 웹사이트 palja.de로 변경 완료.
- 궁합 쇼츠 kompat_de.mp4(out/kompat) 11/4 저녁 유튜브·틱톡(검토 중)·인스타 릴스 업로드.
- Digistore24: 승인팀에 재촉 메일 발송(11/4 19:12), 답변 대기.
- TODO: 사이트에 2027 신년운세 랜딩 페이지 확인/제작, 12/1 홈 배너 교체, 아웃리치 후보 목록(사용자에게 문서 링크 요청), Threads 댓글/팔로우 일일 작업.

## 2026-11-04 밤: 결과 화면 구매 유도 + 출처 구분 (DE/EN/FR/ES)
- 무료 결과의 엘리먼트 유형 카드 바로 아래에 연간 리포트 배너+버튼 추가(이벤트 res_top_buy, app.py _EV_ALLOWED/BUY 집계에 포함).
- ?src= 가 없으면 document.referrer 호스트를 범주(ref-pinterest/google/suche/instagram/tiktok/youtube/threads/facebook/andere)로 기록(URL 저장 안 함).
- 미적용: 구매 창 출생지 필수 해제(계산·PDF 영향 확인 필요). 자동 테스트는 이 환경에서 못 돌림(pytest/flask 없음); 문법·모바일 렌더만 확인.
- 배경: 11/4 통계 — 유료 안내 표시 17, 구매 클릭 0. 1~2주 뒤 res_top_buy / res_up_paid 비교.
- 2026-11-04 밤 추가: 구매 창 출생지 선택화(DE/FR/ES). 출생 시각이 있을 때만 출생지 필수(없으면 서버 _fulfill_report_order가 언어별 기본 도시 Berlin/Paris/Madrid로 채움). EN은 유지(글로벌 대상이라 출생지 계속 필수). 자동 테스트 불가 환경 → 첫 실제/테스트 주문(출생지 비움)으로 리포트 생성·PDF 확인 필요. 되돌리기: git revert.

## 11/5 21:30 결제 후 보고서 생성 시험
- 모의(LLM/메일 mock) 주문으로 paid 보고서+PDF 생성: 출생지·시각 없음(de/en), 시각만 있고 도시 없음, 정상 입력 모두 통과. 전체 unittest 354개 통과.
- app.py: 도시 없고 경도 없으면 시각 유무와 관계없이 언어별 기본 도시로 대체(안전망).

## 11/5 21:50 결과 화면 유료 안내 개선(DE index.html)
- resUpsell: 무료 vs 유료(Jahresreport) 비교 2칸, PDF 샘플 이미지 2장(기존 pdf-preview-*.jpg), '12 Monatskapitel+Reflexionsfrage / Jahr auf einen Blick / Jahreskompass / 2.500+ Wörter' 구체 문구, 면책 문구. 프롬프트(paid_report_prompt.json)에 있는 구성만 사용. EN/FR/ES 미변경. 테스트 354 통과, 모바일 렌더 확인.
- 지표 확인: 대시보드 res_up_view 대비 res_top_buy / res_up_paid 클릭 (11/19 점검).
- 11/5 21:58 EN/FR/ES 결과 화면 유료 안내도 동일 개선(비교 2칸, 12개월 구성, FR/ES는 PDF 샘플 이미지, EN은 샘플 이미지 없음-독일어뿐이라). 모든 언어 프롬프트에 같은 구성 확인, min_words 2500 공통.

## 2026-11-05 가이드(Ratgeber) EN/FR/ES 번역판
- 생성기: tools/build_guides.py + tools/guides_{en,fr,es}.py → static_site/en/guides, fr/guides, es/guias (각 12페이지, DE /wissen/ 11편+목록의 번역). 내용 수정은 guides_*.py 에서 하고 `python3 tools/build_guides.py` 로 재생성.
- 라우트: palja.de/{en/guides,fr/guides,es/guias}, 언어 도메인에서는 palja.one/en/guides, palja.fr/guides, palja.es/guias. 비공개 상태(noindex)는 기존 규칙(palja.one/FR_PUBLIC/ES_PUBLIC)에 따라 자동 해제.
- hreflang 상호 연결(DE 포함), 헤더에 Guides 링크 추가(EN/FR/ES). DE ddi 글의 &lt;em&gt; 표시 오류 수정.
- 번역 표기: EN Sheep(Goat/Ram 병기), FR Chèvre, ES Cabra. 유료 안내: EN $10 / FR·ES 9,90 €.

## 서비스 3종 (palja.de, 코드 기준 확인: static_site/index.html)
| 서비스 | 가격 | Digistore ID | 샘플 현황 |
|---|---|---|---|
| Jahresreport | 9,90 € | 740708 | 기존 실제 미리보기 이미지 2장 (pdf-preview-cover/body.jpg) |
| Kompatibilitäts-Check | 9,90 € | 740941 | 실제 샘플 3페이지 (images/compat-sample-1..3.jpg) + 전체 PDF (images/compat-sample.pdf), 예시 Jonas & Mina(가상) |
| Premium-Lebenskarte | 24,90 € | 740939 | 실제 샘플 없음. design_qa/palja_test_report.pdf는 플레이스홀더라 고객용 사용 금지 |
- 반려동물/Tiere 서비스는 존재하지 않음(과거 오해). 무료 프로필(Gratis-Vorschau)은 별도.
- 샘플 UI 결정(2025-11-20): 호버 없이 바로 노출 + 클릭 시 확대(라이트박스, 이전/다음, Esc, 바깥 클릭 닫기). 샘플은 "비개인 예시 데이터" 문구 필수, 가짜 후기/실명 금지.
- 로컬 확인 완료, 아직 배포 전 (사용자 승인 대기).

## 2026-11-21 히어로 v2 (입력 전환 개선) — 배포됨 (commit 9465b38, 2026-11-20 23:12 UTC = 11-21 08:12 KST)
- 모바일(<=640px): 가입 폼이 히어로 바로 아래(첫 화면에 CTA), 출생연도 티저는 폼 아래 점선 박스(보조 경로)로 이동. 히어로 문장 단축(데스크톱은 기존 긴 문장 유지), 개인정보 문구 단축, 모바일에선 카드 안 궁합 링크 숨김(헤더 PAAR-CHECK 유지), 생시·출생지는 접힌 상태(데스크톱은 열림).
- 이벤트: 기존 이름·집계 유지. 추가 = hero_v2(새 버전 로드 표식), yr_start(연도 칸 첫 포커스), 모바일분 _m (hero_v2/view_form/start/taste/submit/res_ok/yr_start/yr_show). 데스크톱 = 전체 − _m(배포 이후만 유효).
- 대시보드 /admin/dashboard 맨 아래 "히어로 v2 전/후 · 모바일/데스크톱" 표(HERO_V2_DAY=2026-11-20, 그날은 혼재). 비교 기준: 시작률 = start ÷ view_form. 배포 전 14일 기준선: DE 9.7%, EN 6.3%, FR 0%, ES 17.6% (시작 12건뿐, 표본 작음).
- 가격·상품·궁합 계산은 미변경. 4개 언어(DE/EN/FR/ES) 로컬 E2E: 연도 입력 → 생년월일 입력 → 제출 → 프로필 생성 정상, JS 오류 0.
- 모바일 하단 고정 버튼은 별도(commit a2b2e80): 폼 이후~Paar-Check 직전 구간에서만 표시(DE/ES/FR; EN은 원래 없음).
- 구매 클릭×src 표 추가(commit 24cb4d6). 클릭 시각은 저장 안 함.

## 2026-11-21 v3 결과 화면 개편 (결과 화면·업셀·신뢰 문구)
- 배포 시각: 2026-11-21 08:27 KST 푸시 (= 2026-11-20 23:27 UTC). Render 반영은 푸시 후 수 분. 이 시각 이후의 "구매 클릭"(res_up_paid/res_up_premium/compat)은 v3 영향으로 해석할 것. Hero v2(08:12 KST)와 시각이 15분 차이라 시작률 지표는 v2 기준으로 봐도 무방(v3는 폼 앞 구간을 바꾸지 않음, 단 예시 카드가 히어로 아래에 추가됨).
- 변경(DE/EN/ES/FR): ① "So funktioniert's" 한 줄 3단계 띠 ② 히어로 아래 "샘플" 배지 무료 결과 예시 카드(#sampleResult, 1990-05-15 12:00 Berlin 실제 계산 결과) ③ 결과 화면 업셀 순서: 기본 = 연간 리포트 먼저, src에 compat/liebe/paar/pareja/amor/couple/amour/partner 포함 시 궁합 카드 먼저(html.src-compat) ④ Premium 카드의 "연간 리포트 전체 포함" 줄 삭제(실제 제공물과 일치; 결과 화면·가격 섹션).
- 가격·상품·궁합 계산·이벤트 코드 미변경. 공개 환불 문구의 개인 Gmail은 사용자 결정으로 그대로 둠(미해결).
- 롤백: git revert -m 1 <머지 커밋>.
- 2026-11-21 08:3x KST 수정: 모바일에서 Geburtszeit/Geburtsort 접힘 해제(항상 펼쳐 표시, 선택 입력). 사용자 피드백: 눌러야 펴지는 방식이 불편. 이로써 Hero v2의 "모바일 접힘" 항목은 철회됨(시작률 비교 시 참고).

## 2026-11-21 Digistore24 컴플라이언스 반려 대응 (IE Product Compliance, 상품 740708/740939/740941)
- 메일(02:43 KST): 심사팀 테스트 구매 후 "상품을 받지 못했다" → 48 영업시간 내 회신 필요, 아니면 rejected. 별도로 "US 리셀러에서는 독일어 상품 온보딩 불가" 안내 + 승인 체크리스트(법적 정보 링크, 출금 문구, 수령 방법 명시, 60일 보증 등).
- 원인(Render 로그 확인): 02:35~02:41 KST IPN 3건 모두 200, 거부/발송 로그 없음. 심사팀이 사이트를 거치지 않고 주문서 링크로 테스트 구매 → custom 토큰(생년월일 등) 없음 → 서버가 "토큰 없는 테스트 주문"을 조용히 무시.
- 수정: 토큰 없는 테스트 주문/토큰 조회 실패한 실결제에 구매자 이메일로 안내 메일(de/en/fr/es, 이메일 회신으로 생년월일 전달 또는 사이트 재주문). 실결제는 처리 완료로 두고 200 반환(재전송 방지), 운영자 알림은 기존대로.
- 한계: 이 경로는 리포트를 자동 생성하지 않음(수동 처리). 완전 자동 수령 페이지(/claim)는 미구현.
- 2026-11-21 08:56 KST: Digistore24 컴플라이언스(Danny)에게 영어 회신 발송 완료(원인 설명 + 사이트 경유 재테스트 4단계 + 법적 정보/출금 문구 안내). 안내 메일 수정(880107b)은 Render 라이브 확인 후 발송. 이후: 심사팀 재심사 결과 확인(48 영업시간), 필요 시 /claim 자동 수령 페이지 구현.
- 2027-01-02 규칙: Pinterest 핀 링크는 항상 palja.de 경로로(palja.de/es/, /fr/, /en/ + 앵커). palja.es/.fr는 링크 가능하나 사용자 지시는 palja.de, palja.one은 Pinterest가 스팸 차단.
2027-01-02 구글: 궁합 안내글 4개 언어(tools/add_couple_compat.py, 생성 후 add_top_cta.py 재실행). 각 가이드 페이지 하단 nav에 궁합글 링크 자동 삽입(빌드 스크립트 재실행 시 add_couple_compat.py 다시 실행). src=seo-paar / seo-es-paar / seo-fr-paar / seo-en-paar. DE 색인 현황 1/2: 색인 4·미색인 17(크롤링됨 11·발견됨 6), ES 25/7, FR 7/26(발견됨 24), ONE 17/3. 1/8 재점검.

## 운영 규칙 (2027-01-02, 운영자 지시 — 대화가 요약돼도 유지)
- Pinterest/Threads 등 계획된 소셜 게시물은 개별 승인을 받지 않고 한꺼번에 올린 뒤 결과만 보고한다. 스스로 나눠 올리지 않는다.
- 핀터레스트 이미지는 모아서 file_upload 한 번의 호출(paths 배열)로 올려 승인 창 횟수를 줄인다. 장마다 따로 호출하지 않는다.
- 운영자의 명시 지시와 내 계획이 충돌하면 지시를 따른다.
- 원인을 모르면 모른다고 말하고, 게시 후에는 프로필에서 실제 반영을 확인하고 보고한다.
- 작업 중 설명·질문으로 흐름을 끊지 않는다. 끝난 뒤 결과만 보고한다.
- 핀터레스트 도식(다이어그램)형 핀이 조회수가 가장 높다: 오행 순환 ES 270회. 사진/텍스트 카드보다 도식·일러스트 우선.
- 핀터레스트 오늘 게시: 커플 오행 수채화 12개(il1~3, 4개 언어), 오행 상극 도식 4개(pin-dg1, 4개 언어).
