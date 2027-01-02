"""
saju-api: 사주(四柱) 계산 웹 API

POST /calculate
{
  "name": "홍길동",              // optional
  "birth_datetime": "1984-09-27T20:00:00",  // 필수, 양력 기준, 시간 모름이면 12:00 사용 권장
  "birth_city": "Berlin",         // longitude 대신 도시 이름으로도 가능 (서버가 자동으로 경도를 찾음)
  "longitude": 126.9784,          // birth_city 대신 직접 경도를 줄 수도 있음
  "yaja_si_separated": true,      // 선택, 기본 true (야자시/조자시 구분)
  "target_year": 2027,            // 선택, 특정 연도 세운(년주)까지 함께 계산하고 싶을 때
  "monthly_year": 2027,           // 선택, 유료 리포트용: 이 해 1~12월 월별 흐름(월주+십성+축) 계산
  "gender": "female",             // 선택, 프리미엄 리포트용: 대운 계산에 필요 ("male"/"female" 또는 "남"/"여")
  "daewoon_count": 8              // 선택, 프리미엄 리포트용: 대운 몇 단위(10년)까지 계산할지 (기본 8 = 80년치)
}

longitude와 birth_city 중 하나만 있으면 됩니다. birth_city가 오면 서버가
자동으로 경도를 찾아서 계산합니다(자주 쓰이는 도시는 내장 표에서 즉시 찾고,
표에 없는 도시는 무료 지오코딩 서비스로 조회하며, 그마저 실패하면 독일
중앙 경도를 기본값으로 사용합니다).

응답에는 사주 4주(년/월/일/시), 오행 개수, 그리고 AI 프롬프트에 바로 넣을 수 있는
"compact" 텍스트 요약이 포함됩니다.
"""

import hashlib
import hmac
import os
import re
import secrets
import sys
import threading
import time
from datetime import datetime, date, time as dtime, timedelta, timezone as dt_timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from flask import Flask, request, jsonify, send_from_directory, redirect, Response
from werkzeug.middleware.proxy_fix import ProxyFix

import i18n
import orders_store

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from korean_saju import (  # noqa: E402
    Daewoon,
    Gender,
    IlganStrengthAnalyzer,
    Saju,
    SajuAnalysis,
    ShipsinCalculator,
    load_bundled_data,
)

app = Flask(__name__)
# Render는 요청을 앱에 전달하기 전에 자체 리버스 프록시를 거치므로, 클라이언트가
# 직접 보낸 X-Forwarded-For 헤더값을 그대로 신뢰하면 IP 기반 레이트리밋을
# "X-Forwarded-For: 1.2.3.4"처럼 헤더를 조작해서 우회할 수 있다. ProxyFix는
# 신뢰할 프록시 홉 수(x_for=1)만큼만 거슬러 올라가서 "우리 쪽 인프라가 실제로
# 관찰한" IP를 request.remote_addr로 노출해준다 — 클라이언트가 그 앞에 아무리
# 가짜 X-Forwarded-For 값을 붙여도 영향받지 않는다(표준적인 Flask/werkzeug
# 권장 방식). 레이트리밋 외 용도(로깅 등)로도 이 신뢰 가능한 값을 쓴다.
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_port=1, x_prefix=1)

_lunar, _solar_terms = load_bundled_data()

ELEMENT_HANJA = {
    "목": "木", "화": "火", "토": "土", "금": "金", "수": "水",
}

# 십성 -> 유료 리포트용 "축(재물/관계/직업/총운)" 매핑.
# 관성(정관/편관)은 전통적으로 배우자를 상징하지만, 성별을 단정하지 않기 위해
# "관계에서의 책임·구조"로 중립적으로 재해석해 관계운 축에 배정한다.
SHIPSIN_AXIS = {
    "정재": "재물운", "편재": "재물운",
    "정관": "관계운", "편관": "관계운",
    "식신": "직업운", "상관": "직업운",
    "정인": "총운", "편인": "총운",
    "비견": "총운", "겁재": "총운",
}
# 우선순위: 그 달에 여러 축이 겹치면 이 순서대로 하나를 대표 축으로 뽑는다
# (재물/관계/직업처럼 구체적인 축을 총운보다 우선한다).
AXIS_PRIORITY = ["재물운", "관계운", "직업운", "총운"]

# 자주 나올 도시는 네트워크 호출 없이 즉시 처리 (독일/오스트리아/스위스 주요 도시 + 한국 주요 도시)
KNOWN_CITY_LONGITUDE = {
    "berlin": 13.4050, "hamburg": 9.9937, "münchen": 11.5820, "munich": 11.5820,
    "köln": 6.9603, "koeln": 6.9603, "cologne": 6.9603, "frankfurt": 8.6821,
    "frankfurt am main": 8.6821, "stuttgart": 9.1829, "düsseldorf": 6.7735,
    "duesseldorf": 6.7735, "leipzig": 12.3731, "dortmund": 7.4653,
    "essen": 7.0116, "bremen": 8.8017, "dresden": 13.7373, "hannover": 9.7320,
    "hanover": 9.7320, "nürnberg": 11.0767, "nuernberg": 11.0767,
    "nuremberg": 11.0767, "duisburg": 6.7623, "bochum": 7.2160,
    "wuppertal": 7.1500, "bielefeld": 8.5325, "bonn": 7.0982,
    "münster": 7.6261, "muenster": 7.6261, "karlsruhe": 8.4037,
    "mannheim": 8.4660, "augsburg": 10.8978, "wiesbaden": 8.2412,
    "mönchengladbach": 6.4428, "gelsenkirchen": 7.1013,
    "braunschweig": 10.5268, "chemnitz": 12.9214, "kiel": 10.1228,
    "aachen": 6.0839, "wien": 16.3738, "vienna": 16.3738,
    "salzburg": 13.0550, "graz": 15.4395, "innsbruck": 11.4041,
    "zürich": 8.5417, "zuerich": 8.5417, "zurich": 8.5417,
    "bern": 7.4474, "basel": 7.5886, "genf": 6.1432, "geneva": 6.1432,
    "서울": 126.9784, "seoul": 126.9784, "부산": 129.0756, "busan": 129.0756,
    "인천": 126.7052, "incheon": 126.7052, "대구": 128.6014, "daegu": 128.6014,
}

DEFAULT_LONGITUDE = 10.4515  # 독일 중앙 부근 경도 (도시를 못 찾았을 때의 최종 대비값)

# 심각한 버그 수정(2026-09-27): 아래 "시간대" 테이블이 추가되기 전까지는, 사용자가
# 입력한 "현지 시계 시각"(예: 베를린 07:30)을 아무 변환 없이 그대로 한국표준시(KST)
# 시각으로 취급한 뒤, 거기에 "한국 내부 지역차 보정" 공식((경도-135°)×4분)을 그대로
# 적용하고 있었다. 이러면 베를린은 (13.4-135)×4 ≈ -8시간6분이라는 터무니없는
# 보정이 걸려서, 실제로는 오전인데 자시(子時, 23~01시)로 계산되는 등 시주(時柱)가
# 거의 항상 틀리고, 자정을 넘나드는 경우 일주(日柱)까지 틀어졌다(실측으로 확인,
# 예: 1991-03-14 07:30 베를린 → 잘못된 결과 시주=壬子/일주=壬午, 서울로 바꾸면
# 완전히 다른 일주=癸未가 나옴 — 도시만 바꿔도 "일간(본인 자신)" 자체가 바뀌는 건
# 명백히 버그). 아직 실제 결제 고객에게 발송된 리포트가 없어(사업 오픈 전, Paddle
# 샌드박스 테스트만 진행), 재발송 없이 지금 바로 근본 수정한다.
#
# 수정 방법: 사용자가 입력한 시각을 "출생지의 실제 시간대"(아래 표)로 정확히
# 해석해서(역사적 서머타임까지 IANA tzdata가 자동 처리) 진짜 UTC 절대시각을 구한 뒤,
# 그 절대시각의 "한국표준시(UTC+9) 환산 시각"을 계산해서 그걸 korean_saju 라이브러리에
# 넘긴다. korean_saju 내부 로직(연주/월주 절기 비교, 진태양시 보정 공식 전부)은
# "입력이 이미 정확한 KST"라는 전제로 설계돼 있으므로, 그 전제만 실제로 충족시켜주면
# 라이브러리 자체는 수정할 필요가 없다 — (경도-135)×4 보정도 KST 환산 시각과
# 결합하면 대수적으로 정확히 "UTC + 경도/15시간"(보편적 진태양시 공식)이 된다.
KNOWN_CITY_TIMEZONE = {
    # 독일
    "berlin": "Europe/Berlin", "hamburg": "Europe/Berlin", "münchen": "Europe/Berlin",
    "munich": "Europe/Berlin", "köln": "Europe/Berlin", "koeln": "Europe/Berlin",
    "cologne": "Europe/Berlin", "frankfurt": "Europe/Berlin",
    "frankfurt am main": "Europe/Berlin", "stuttgart": "Europe/Berlin",
    "düsseldorf": "Europe/Berlin", "duesseldorf": "Europe/Berlin",
    "leipzig": "Europe/Berlin", "dortmund": "Europe/Berlin", "essen": "Europe/Berlin",
    "bremen": "Europe/Berlin", "dresden": "Europe/Berlin", "hannover": "Europe/Berlin",
    "hanover": "Europe/Berlin", "nürnberg": "Europe/Berlin", "nuernberg": "Europe/Berlin",
    "nuremberg": "Europe/Berlin", "duisburg": "Europe/Berlin", "bochum": "Europe/Berlin",
    "wuppertal": "Europe/Berlin", "bielefeld": "Europe/Berlin", "bonn": "Europe/Berlin",
    "münster": "Europe/Berlin", "muenster": "Europe/Berlin", "karlsruhe": "Europe/Berlin",
    "mannheim": "Europe/Berlin", "augsburg": "Europe/Berlin", "wiesbaden": "Europe/Berlin",
    "mönchengladbach": "Europe/Berlin", "gelsenkirchen": "Europe/Berlin",
    "braunschweig": "Europe/Berlin", "chemnitz": "Europe/Berlin", "kiel": "Europe/Berlin",
    "aachen": "Europe/Berlin",
    # 오스트리아
    "wien": "Europe/Vienna", "vienna": "Europe/Vienna", "salzburg": "Europe/Vienna",
    "graz": "Europe/Vienna", "innsbruck": "Europe/Vienna",
    # 스위스
    "zürich": "Europe/Zurich", "zuerich": "Europe/Zurich", "zurich": "Europe/Zurich",
    "bern": "Europe/Zurich", "basel": "Europe/Zurich", "genf": "Europe/Zurich",
    "geneva": "Europe/Zurich",
    # 한국
    "서울": "Asia/Seoul", "seoul": "Asia/Seoul", "부산": "Asia/Seoul", "busan": "Asia/Seoul",
    "인천": "Asia/Seoul", "incheon": "Asia/Seoul", "대구": "Asia/Seoul", "daegu": "Asia/Seoul",
}

DEFAULT_TIMEZONE = "Europe/Berlin"  # 독일 타겟 서비스이므로 도시를 못 찾았을 때의 기본값

# 프랑스어권(프랑스/벨기에/스위스 프랑스어권/룩셈부르크) 주요 도시 — 프랑스어 사이트
# (lang="fr")용. 지오코딩 API가 실패해도 즉시 처리되도록 내장한다. 시간대는
# 프랑스 본토 Europe/Paris, 벨기에 Europe/Brussels, 스위스 Europe/Zurich.
_FR_CITIES = {
    "paris": (2.3522, "Europe/Paris"), "marseille": (5.3698, "Europe/Paris"),
    "lyon": (4.8357, "Europe/Paris"), "toulouse": (1.4442, "Europe/Paris"),
    "nice": (7.2620, "Europe/Paris"), "nantes": (-1.5534, "Europe/Paris"),
    "montpellier": (3.8767, "Europe/Paris"), "strasbourg": (7.7521, "Europe/Paris"),
    "bordeaux": (-0.5792, "Europe/Paris"), "lille": (3.0573, "Europe/Paris"),
    "rennes": (-1.6778, "Europe/Paris"), "reims": (4.0317, "Europe/Paris"),
    "saint-étienne": (4.3872, "Europe/Paris"), "saint-etienne": (4.3872, "Europe/Paris"),
    "le havre": (0.1079, "Europe/Paris"), "toulon": (5.9280, "Europe/Paris"),
    "grenoble": (5.7245, "Europe/Paris"), "dijon": (5.0415, "Europe/Paris"),
    "angers": (-0.5518, "Europe/Paris"), "nîmes": (4.3601, "Europe/Paris"),
    "nimes": (4.3601, "Europe/Paris"), "villeurbanne": (4.8800, "Europe/Paris"),
    "clermont-ferrand": (3.0870, "Europe/Paris"), "le mans": (0.1996, "Europe/Paris"),
    "aix-en-provence": (5.4474, "Europe/Paris"), "brest": (-4.4861, "Europe/Paris"),
    "tours": (0.6848, "Europe/Paris"), "amiens": (2.2957, "Europe/Paris"),
    "limoges": (1.2611, "Europe/Paris"), "perpignan": (2.8954, "Europe/Paris"),
    "metz": (6.1757, "Europe/Paris"), "besançon": (6.0240, "Europe/Paris"),
    "besancon": (6.0240, "Europe/Paris"), "orléans": (1.9090, "Europe/Paris"),
    "orleans": (1.9090, "Europe/Paris"), "rouen": (1.0993, "Europe/Paris"),
    "mulhouse": (7.3359, "Europe/Paris"), "caen": (-0.3707, "Europe/Paris"),
    "nancy": (6.1844, "Europe/Paris"), "avignon": (4.8055, "Europe/Paris"),
    "poitiers": (0.3404, "Europe/Paris"), "ajaccio": (8.7369, "Europe/Paris"),
    "bruxelles": (4.3517, "Europe/Brussels"), "brussels": (4.3517, "Europe/Brussels"),
    "liège": (5.5797, "Europe/Brussels"), "liege": (5.5797, "Europe/Brussels"),
    "charleroi": (4.4446, "Europe/Brussels"), "namur": (4.8719, "Europe/Brussels"),
    "lausanne": (6.6323, "Europe/Zurich"), "genève": (6.1432, "Europe/Zurich"),
    "geneve": (6.1432, "Europe/Zurich"), "neuchâtel": (6.9319, "Europe/Zurich"),
    "luxembourg": (6.1296, "Europe/Luxembourg"),
}
DEFAULT_LONGITUDE_FR = 2.3522  # 파리 (프랑스어 사이트에서 도시를 못 찾았을 때의 최종 대비값)
DEFAULT_TIMEZONE_FR = "Europe/Paris"

for _k, (_lon, _tz) in _FR_CITIES.items():
    KNOWN_CITY_LONGITUDE.setdefault(_k, _lon)
    KNOWN_CITY_TIMEZONE.setdefault(_k, _tz)

# 프랑스어권 해외 도시(캐나다·아프리카·카리브 등) — 프랑스어 사이트 고객이 유럽 밖에서
# 태어난 경우, 지오코딩 실패 시 파리 기본값으로 조용히 떨어지는 것을 막기 위해 내장(2026-10-16).
_FR_OVERSEAS_CITIES = {
    "québec": (-71.2082, "America/Toronto"), "quebec": (-71.2082, "America/Toronto"),
    "montréal": (-73.5673, "America/Toronto"), "montreal": (-73.5673, "America/Toronto"),
    "laval": (-73.7124, "America/Toronto"), "gatineau": (-75.7013, "America/Toronto"),
    "sherbrooke": (-71.8929, "America/Toronto"), "ottawa": (-75.6972, "America/Toronto"),
    "dakar": (-17.4677, "Africa/Dakar"), "abidjan": (-4.0083, "Africa/Abidjan"),
    "casablanca": (-7.5898, "Africa/Casablanca"), "rabat": (-6.8498, "Africa/Casablanca"),
    "marrakech": (-7.9811, "Africa/Casablanca"), "alger": (3.0588, "Africa/Algiers"),
    "algiers": (3.0588, "Africa/Algiers"), "oran": (-0.6417, "Africa/Algiers"),
    "tunis": (10.1815, "Africa/Tunis"), "kinshasa": (15.2663, "Africa/Kinshasa"),
    "douala": (9.7679, "Africa/Douala"), "yaoundé": (11.5021, "Africa/Douala"),
    "yaounde": (11.5021, "Africa/Douala"), "libreville": (9.4673, "Africa/Libreville"),
    "bamako": (-8.0029, "Africa/Bamako"), "conakry": (-13.6785, "Africa/Conakry"),
    "lomé": (1.2123, "Africa/Lome"), "lome": (1.2123, "Africa/Lome"),
    "cotonou": (2.3912, "Africa/Porto-Novo"), "antananarivo": (47.5079, "Indian/Antananarivo"),
    "port-au-prince": (-72.3074, "America/Port-au-Prince"),
    "fort-de-france": (-61.0588, "America/Martinique"),
    "pointe-à-pitre": (-61.5510, "America/Guadeloupe"),
    "saint-denis": (55.4551, "Indian/Reunion"), "nouméa": (166.4572, "Pacific/Noumea"),
    "papeete": (-149.5585, "Pacific/Tahiti"), "beyrouth": (35.5018, "Asia/Beirut"),
}
for _k, (_lon, _tz) in _FR_OVERSEAS_CITIES.items():
    KNOWN_CITY_LONGITUDE.setdefault(_k, _lon)
    KNOWN_CITY_TIMEZONE.setdefault(_k, _tz)

# 스페인어권(스페인 + 중남미 주요 도시) — 스페인어 사이트(lang="es")용(2026-10-11 사전 준비).
# 동명 도시(valencia, córdoba 등)는 스페인 쪽을 우선하고, 나머지는 지오코딩 API가 처리한다.
# 시간대는 IANA 이름이라 과거 서머타임/표준시 변경도 zoneinfo가 알아서 반영한다.
_ES_CITIES = {
    "madrid": (-3.7038, "Europe/Madrid"), "barcelona": (2.1734, "Europe/Madrid"),
    "valencia": (-0.3763, "Europe/Madrid"), "sevilla": (-5.9845, "Europe/Madrid"),
    "seville": (-5.9845, "Europe/Madrid"), "zaragoza": (-0.8891, "Europe/Madrid"),
    "málaga": (-4.4214, "Europe/Madrid"), "malaga": (-4.4214, "Europe/Madrid"),
    "murcia": (-1.1307, "Europe/Madrid"), "palma": (2.6502, "Europe/Madrid"),
    "bilbao": (-2.9350, "Europe/Madrid"), "alicante": (-0.4810, "Europe/Madrid"),
    "córdoba": (-4.7794, "Europe/Madrid"), "cordoba": (-4.7794, "Europe/Madrid"),
    "valladolid": (-4.7245, "Europe/Madrid"), "vigo": (-8.7207, "Europe/Madrid"),
    "gijón": (-5.6611, "Europe/Madrid"), "gijon": (-5.6611, "Europe/Madrid"),
    "granada": (-3.5986, "Europe/Madrid"), "a coruña": (-8.4115, "Europe/Madrid"),
    "vitoria": (-2.6727, "Europe/Madrid"), "pamplona": (-1.6432, "Europe/Madrid"),
    "san sebastián": (-1.9812, "Europe/Madrid"), "san sebastian": (-1.9812, "Europe/Madrid"),
    "santander": (-3.8044, "Europe/Madrid"), "toledo": (-4.0273, "Europe/Madrid"),
    "las palmas de gran canaria": (-15.4363, "Atlantic/Canary"), "las palmas": (-15.4363, "Atlantic/Canary"),
    "santa cruz de tenerife": (-16.2546, "Atlantic/Canary"),
    "ciudad de méxico": (-99.1332, "America/Mexico_City"), "ciudad de mexico": (-99.1332, "America/Mexico_City"),
    "méxico": (-99.1332, "America/Mexico_City"), "mexico city": (-99.1332, "America/Mexico_City"),
    "guadalajara": (-103.3496, "America/Mexico_City"), "monterrey": (-100.3161, "America/Monterrey"),
    "puebla": (-98.2063, "America/Mexico_City"), "tijuana": (-117.0382, "America/Tijuana"),
    "buenos aires": (-58.3816, "America/Argentina/Buenos_Aires"),
    "rosario": (-60.6505, "America/Argentina/Buenos_Aires"),
    "bogotá": (-74.0721, "America/Bogota"), "bogota": (-74.0721, "America/Bogota"),
    "medellín": (-75.5636, "America/Bogota"), "medellin": (-75.5636, "America/Bogota"),
    "cali": (-76.5320, "America/Bogota"), "lima": (-77.0428, "America/Lima"),
    "santiago": (-70.6693, "America/Santiago"), "santiago de chile": (-70.6693, "America/Santiago"),
    "caracas": (-66.9036, "America/Caracas"), "quito": (-78.4678, "America/Guayaquil"),
    "guayaquil": (-79.8891, "America/Guayaquil"), "montevideo": (-56.1645, "America/Montevideo"),
    "asunción": (-57.5759, "America/Asuncion"), "asuncion": (-57.5759, "America/Asuncion"),
    "la paz": (-68.1193, "America/La_Paz"), "san josé": (-84.0907, "America/Costa_Rica"),
    "san jose": (-84.0907, "America/Costa_Rica"), "panamá": (-79.5199, "America/Panama"),
    "ciudad de panamá": (-79.5199, "America/Panama"), "mexico": (-99.1332, "America/Mexico_City"), "la habana": (-82.3666, "America/Havana"),
    "santo domingo": (-69.9312, "America/Santo_Domingo"), "san juan": (-66.1057, "America/Puerto_Rico"),
    "guatemala": (-90.5069, "America/Guatemala"), "ciudad de guatemala": (-90.5069, "America/Guatemala"),
    "san salvador": (-89.2182, "America/El_Salvador"), "tegucigalpa": (-87.2068, "America/Tegucigalpa"),
    "managua": (-86.2362, "America/Managua"),
}
DEFAULT_LONGITUDE_ES = -3.7038  # 마드리드 (스페인어 사이트에서 도시를 못 찾았을 때의 최종 대비값)
DEFAULT_TIMEZONE_ES = "Europe/Madrid"

for _k, (_lon, _tz) in _ES_CITIES.items():
    KNOWN_CITY_LONGITUDE.setdefault(_k, _lon)
    KNOWN_CITY_TIMEZONE.setdefault(_k, _tz)

# lang → (기본 경도, 기본 시간대). de는 기존 DEFAULT_LONGITUDE/DEFAULT_TIMEZONE.
_LANG_DEFAULT_LOCATION = {
    "fr": (DEFAULT_LONGITUDE_FR, DEFAULT_TIMEZONE_FR),
    "es": (DEFAULT_LONGITUDE_ES, DEFAULT_TIMEZONE_ES),
}



_COUNTRY_ALIASES = {"usa": "united states", "us": "united states", "u.s.": "united states", "uk": "united kingdom",
                    "uae": "united arab emirates", "türkiye": "turkey", "turkiye": "turkey", "korea": "south korea",
                    "russia": "russian federation"}


_REGION_ALIASES = {
    "al": "alabama", "ak": "alaska", "az": "arizona", "ar": "arkansas", "ca": "california", "co": "colorado",
    "ct": "connecticut", "de": "delaware", "fl": "florida", "ga": "georgia", "hi": "hawaii", "id": "idaho",
    "il": "illinois", "in": "indiana", "ia": "iowa", "ks": "kansas", "ky": "kentucky", "la": "louisiana",
    "me": "maine", "md": "maryland", "ma": "massachusetts", "mi": "michigan", "mn": "minnesota",
    "ms": "mississippi", "mo": "missouri", "mt": "montana", "ne": "nebraska", "nv": "nevada",
    "nh": "new hampshire", "nj": "new jersey", "nm": "new mexico", "ny": "new york", "nc": "north carolina",
    "nd": "north dakota", "oh": "ohio", "ok": "oklahoma", "or": "oregon", "pa": "pennsylvania",
    "ri": "rhode island", "sc": "south carolina", "sd": "south dakota", "tn": "tennessee", "tx": "texas",
    "ut": "utah", "vt": "vermont", "va": "virginia", "wa": "washington", "wv": "west virginia",
    "wi": "wisconsin", "wy": "wyoming", "dc": "district of columbia",
    "on": "ontario", "qc": "quebec", "bc": "british columbia", "ab": "alberta", "mb": "manitoba",
    "sk": "saskatchewan", "ns": "nova scotia", "nb": "new brunswick",
    "nsw": "new south wales", "vic": "victoria", "qld": "queensland",
}
# 모호해서 국가가 주어졌는데 지오코딩이 확인해 주지 못하면 내장 표를 믿지 않는 이름
_AMBIGUOUS_HEADS = {"cordoba", "córdoba", "valencia", "santiago", "san jose", "san josé", "la paz", "paris", "london",
                    "lima", "kingston", "george town", "georgetown", "alexandria", "rome", "athens", "dublin",
                    "hyderabad", "birmingham", "manchester", "victoria", "salvador", "cambridge"}


def _split_place(key):
    """'City, Country' / 'City, Region, Country' / 'City - Country' / 'City (Country)' / 'City Country' -> (head, country_or_region)."""
    for ch in (" - ", "/", "(", ")", ";"):
        key = key.replace(ch, ",")
    parts = [p.strip() for p in key.split(",") if p.strip()]
    if not parts:
        return key.strip(), ""
    head = parts[0]
    tail = parts[-1] if len(parts) > 1 else ""
    if not tail:
        import country_defaults
        words = head.split()
        for n in (2, 1):  # 쉼표 없이 'Lagos Nigeria' 처럼 쓴 경우: 끝 단어(들)가 알려진 나라 이름이면 분리
            if len(words) > n:
                cand = " ".join(words[-n:])
                cand = _COUNTRY_ALIASES.get(cand, cand)
                if cand in country_defaults.COUNTRIES:
                    return " ".join(words[:-n]), cand
    return head, tail


def _lookup_location(city_name, lang="de"):
    """도시 이름 -> (경도, 시간대, 출처). 1) 내장 표 2) 무료 지오코딩 API 3) 기본값 순으로 시도.

    시간대(IANA 이름, 예: "Europe/Berlin")가 있어야 사용자가 입력한 "현지 시계
    시각"을 정확한 절대시각(UTC)으로 변환할 수 있다 — 경도만으로는 이게 불가능하다
    (경도는 사주 계산 내부의 진태양시 보정에만 쓰이고, 실제 시간대 오프셋/서머타임
    여부는 별도로 알아야 한다).
    """
    city_name = str(city_name or "")
    key = city_name.strip().lower()
    head, country_part = _split_place(key)
    raw_part = country_part
    country_part = _REGION_ALIASES.get(raw_part, raw_part) if len(raw_part) <= 3 else raw_part
    country_part = _COUNTRY_ALIASES.get(country_part, country_part)
    want_set = {raw_part, country_part}  # 'DE', 'CA' 등 국가 코드와 주 약어가 겹치므로 원문도 함께 비교
    if not country_part:
        head = key if key in KNOWN_CITY_LONGITUDE else head
    import world_cities
    if not country_part:
        if key in KNOWN_CITY_LONGITUDE:
            return KNOWN_CITY_LONGITUDE[key], KNOWN_CITY_TIMEZONE.get(key, DEFAULT_TIMEZONE), "known_city"
        wc = world_cities.lookup_world_city(head)
        if wc:
            return wc[0], wc[1], "known_city"
    import country_defaults
    if not country_part and key in country_defaults.COUNTRIES and key not in KNOWN_CITY_LONGITUDE:
        lon, tz = country_defaults.COUNTRIES[key]
        return lon, tz, "country_fallback"
    # 국가가 주어지면 같은 이름의 다른 나라 도시(Paris, Texas 등)와 혼동하지 않도록 지오코딩을 먼저 본다.

    geocode_answered = False
    try:
        import urllib.parse
        import urllib.request
        import json as _json

        url = (
            "https://geocoding-api.open-meteo.com/v1/search?name="
            + urllib.parse.quote(head or city_name)
            + ("&count=10" if country_part else "&count=1")
            + "&language=" + (lang if lang in ("de", "fr", "es", "en") else "en")
            + "&format=json"
        )
        req = urllib.request.Request(url, headers={"User-Agent": "saju-api/1.0"})
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = _json.loads(resp.read().decode("utf-8"))
        results = data.get("results") or []
        geocode_answered = True
        if country_part and results:
            matched = [
                r for r in results
                if want_set & {str(r.get("country", "")).lower(), str(r.get("country_code", "")).lower(),
                               str(r.get("admin1", "")).lower()}
            ]
            results = matched[:1]
        if results:
            r = results[0]
            # Open-Meteo 지오코딩 응답에는 "timezone" 필드(IANA 이름)가 같이 온다.
            tz_name = r.get("timezone") or DEFAULT_TIMEZONE
            return float(r["longitude"]), tz_name, "geocoded"
    except Exception:
        pass

    # 지오코딩 실패(네트워크·미등록): 내장 표를 마지막으로 시도
    trust_table = not (country_part and (geocode_answered or head in _AMBIGUOUS_HEADS))
    if trust_table and head in KNOWN_CITY_LONGITUDE:
        return KNOWN_CITY_LONGITUDE[head], KNOWN_CITY_TIMEZONE.get(head, DEFAULT_TIMEZONE), "known_city"
    wc = world_cities.lookup_world_city(head) if trust_table else None
    if wc:
        return wc[0], wc[1], "known_city"

    cc = country_part if country_part in country_defaults.COUNTRIES else (raw_part if raw_part in country_defaults.COUNTRIES else "")
    if cc:
        lon, tz = country_defaults.COUNTRIES[cc]
        return lon, tz, "country_fallback"

    import logging
    logging.getLogger(__name__).warning(
        "[location] default_fallback used: lang=%s (geocoding failed or no result)", lang
    )
    if lang in _LANG_DEFAULT_LOCATION:
        lon, tz = _LANG_DEFAULT_LOCATION[lang]
        return lon, tz, "default_fallback"
    return DEFAULT_LONGITUDE, DEFAULT_TIMEZONE, "default_fallback"


def _to_kst_equivalent_moment(local_dt, timezone_name):
    """출생지 "현지 시계" naive datetime -> korean_saju가 기대하는 "KST 환산" naive datetime.

    korean_saju 내부(연주/월주 절기 비교, 진태양시 보정 공식)는 전달받은 datetime을
    "이미 정확한 한국표준시(UTC+9)"라고 전제하고 동작한다. 그래서 사용자가 입력한
    "베를린 현지시각 07:30" 같은 걸 그대로 넘기면 안 되고, 다음 과정을 거쳐야 한다:

    1. `timezone_name`(예: "Europe/Berlin")으로 이 naive datetime을 실제 시간대가
       적용된 aware datetime으로 해석 — 이 단계에서 역사적 서머타임까지 IANA tzdata가
       자동으로 반영된다(예: 1990-07 베를린은 UTC+2, 1990-01 베를린은 UTC+1).
    2. 그 절대 시각(UTC)을 구한다.
    3. UTC + 9시간 = "이 순간을 한국에서는 몇 시로 부르는가"를 계산해서, tzinfo를
       뗀 naive datetime으로 반환한다 — 이게 korean_saju가 기대하는 형태다.

    `timezone_name`을 알 수 없는 경우(잘못된 문자열 등)는 DEFAULT_TIMEZONE으로
    안전하게 대체한다(전체 계산이 예외로 죽는 것보다 낫다).
    """
    try:
        zone = ZoneInfo(timezone_name)
    except (ZoneInfoNotFoundError, ValueError, KeyError):
        zone = ZoneInfo(DEFAULT_TIMEZONE)

    aware_local = local_dt.replace(tzinfo=zone)
    utc_instant = aware_local.astimezone(dt_timezone.utc)
    kst_equivalent = utc_instant + timedelta(hours=9)
    return kst_equivalent.replace(tzinfo=None)


def _parse_flexible_date(s):
    """'1984-09-27', '1984. 9. 27', '27.09.1984' 등 다양한 형식의 날짜 문자열을 date로 변환."""
    s = s.strip()
    nums = [int(n) for n in re.findall(r"\d+", s)]
    if len(nums) < 3:
        raise ValueError(f"날짜를 해석할 수 없습니다: {s}")

    year = None
    year_idx = None
    for i, n in enumerate(nums):
        if n >= 1000:
            year = n
            year_idx = i
            break

    if year is None:
        # 4자리 연도를 못 찾은 경우, 순서를 연/월/일로 가정하고 2자리 연도는 2000년대로 취급
        year, month, day = nums[0], nums[1], nums[2]
        if year < 100:
            year += 2000
    else:
        rest = nums[:year_idx] + nums[year_idx + 1:]
        if len(rest) < 2:
            raise ValueError(f"날짜를 해석할 수 없습니다: {s}")
        if year_idx == 0:
            # YYYY-MM-DD / 1984. 9. 27 형식 (연도가 맨 앞)
            month, day = rest[0], rest[1]
        else:
            # DD.MM.YYYY 형식 (독일식, 연도가 맨 뒤)
            day, month = rest[0], rest[1]

    return date(year, month, day)


def _parse_flexible_time(s):
    """'20:00:00', '오후 8:00:00', '8:00 PM' 등을 time으로 변환. 비어있으면 정오(12:00)."""
    if not s or not s.strip():
        return dtime(12, 0, 0)

    s = s.strip()
    is_pm = ("오후" in s) or bool(re.search(r"\bPM\b", s, re.IGNORECASE))
    is_am = ("오전" in s) or bool(re.search(r"\bAM\b", s, re.IGNORECASE))

    nums = [int(n) for n in re.findall(r"\d+", s)]
    if not nums:
        raise ValueError(f"시간을 해석할 수 없습니다: {s}")

    hour = nums[0]
    minute = nums[1] if len(nums) > 1 else 0
    second = nums[2] if len(nums) > 2 else 0

    if is_pm and hour < 12:
        hour += 12
    if is_am and hour == 12:
        hour = 0

    return dtime(hour % 24, minute, second)


def _parse_flexible_datetime(date_str, time_str=None):
    d = _parse_flexible_date(date_str)
    t = _parse_flexible_time(time_str)
    return datetime.combine(d, t)


def _resolve_birth_datetime(payload):
    """birth_date(+birth_time) 또는 birth_datetime(ISO 우선, 실패 시 유연 파싱)으로부터 datetime을 얻는다."""
    birth_date_str = payload.get("birth_date")
    birth_time_str = payload.get("birth_time")
    birth_datetime_str = payload.get("birth_datetime")

    if birth_date_str:
        return _parse_flexible_datetime(birth_date_str, birth_time_str)

    if birth_datetime_str:
        try:
            return datetime.fromisoformat(birth_datetime_str)
        except ValueError:
            # 'T' 구분자로만 나눈다 (날짜 자체에 공백이 들어있는 로캘이 있어 공백 기준 분리는 쓰지 않음)
            if "T" in birth_datetime_str:
                date_part, time_part = birth_datetime_str.split("T", 1)
            else:
                date_part, time_part = birth_datetime_str, None
            return _parse_flexible_datetime(date_part, time_part)

    raise ValueError("birth_datetime 또는 birth_date 값이 필요합니다.")


def _pillar_dict(pillar):
    if pillar is None:  # 출생 시각 모름 → 시주 없음
        return None
    return {
        "hanja": pillar.hanja,
        "hangul": pillar.hangul,
        "cheon_gan_element": pillar.cheon_gan.o_haeng.hangul,
        "ji_ji_element": pillar.ji_ji.o_haeng.hangul,
    }


def _count_elements(saju):
    counts = {"목": 0, "화": 0, "토": 0, "금": 0, "수": 0}
    for pillar in [saju.year_pillar, saju.month_pillar, saju.day_pillar, saju.hour_pillar]:
        if pillar is None:  # 출생 시각 모름 → 시주 제외(3기둥, 6글자만 센다)
            continue
        counts[pillar.cheon_gan.o_haeng.hangul] += 1
        counts[pillar.ji_ji.o_haeng.hangul] += 1
    return counts


MONTH_NAMES_KO = [
    "1월", "2월", "3월", "4월", "5월", "6월",
    "7월", "8월", "9월", "10월", "11월", "12월",
]


def _compute_monthly_forecast(day_stem, target_year, solar_terms, longitude, yaja_si_separated=True):
    """target_year 1~12월의 월주(月柱)와 그 달의 십성(일간 기준)을 계산.

    월주는 태어난 사람의 사주와 무관하게 절기 기준으로 정해지므로,
    각 달의 15일 정오를 기준 시점으로 잡아 월주만 뽑아내면 된다
    (유료 리포트의 '이번 해 월별 흐름'용 데이터).
    십성은 이 사람의 일간(day_stem)을 기준으로 계산해서,
    그 달이 재물운/관계운/직업운/총운 중 어디에 해당하는지 축을 매긴다.
    """
    months = []
    for m in range(1, 13):
        probe = datetime(target_year, m, 15, 12, 0)
        probe_saju = Saju.from_birth(
            kst_moment=probe,
            solar_terms=solar_terms,
            longitude=longitude,
            yaja_si_separated=bool(yaja_si_separated),
        )
        mp = probe_saju.month_pillar
        stem_shipsin = ShipsinCalculator.for_cheon_gan(day_stem, mp.cheon_gan)
        branch_shipsin = ShipsinCalculator.for_ji_ji(day_stem, mp.ji_ji)

        axes_present = {
            SHIPSIN_AXIS[s.hangul]
            for s in (stem_shipsin, branch_shipsin)
            if s.hangul in SHIPSIN_AXIS
        }
        primary_axis = next((a for a in AXIS_PRIORITY if a in axes_present), "총운")

        months.append({
            "month": m,
            "month_name": MONTH_NAMES_KO[m - 1],
            "pillar": {
                "hanja": mp.hanja,
                "hangul": mp.hangul,
                "cheon_gan_element": mp.cheon_gan.o_haeng.hangul,
                "ji_ji_element": mp.ji_ji.o_haeng.hangul,
            },
            "shipsin": {
                "cheon_gan": stem_shipsin.hangul,
                "ji_ji": branch_shipsin.hangul,
            },
            "axis": primary_axis,
        })
    return months


def _build_monthly_compact(target_year, months):
    """월별 데이터를 AI 프롬프트에 바로 넣을 수 있는 한 줄짜리 텍스트로 압축."""
    lines = [f"{target_year}년 월별 흐름 (일간 기준 십성으로 계산):"]
    for mo in months:
        p = mo["pillar"]
        el_str = f"{p['cheon_gan_element']}{ELEMENT_HANJA[p['cheon_gan_element']]}/{p['ji_ji_element']}{ELEMENT_HANJA[p['ji_ji_element']]}"
        lines.append(
            f"{mo['month_name']}: {p['hanja']}({p['hangul']}) 오행={el_str} "
            f"십성(천간/지지)={mo['shipsin']['cheon_gan']}/{mo['shipsin']['ji_ji']} "
            f"| 이 달의 축={mo['axis']}"
        )
    return " | ".join(lines)


def _resolve_gender(gender_str):
    key = (gender_str or "").strip().lower()
    if key in ("male", "m", "남", "남성", "남자"):
        return Gender.MALE
    if key in ("female", "f", "여", "여성", "여자"):
        return Gender.FEMALE
    raise ValueError("gender 값은 'male' 또는 'female'(또는 '남'/'여')이어야 합니다.")


def _daewoon_start_dates(birth_date, first_start_age, first_months_offset, count):
    """대운 구간별 실제 시작 날짜(근사, 표시용).

    엔진이 계산한 첫 대운 시작(나이 연 + 개월)을 출생일에 더하고 이후 구간은 120개월씩 더한다.
    예전의 start_year = 출생연도 + 시작나이 는 개월·출생월을 무시해 약 절반이 1년 어긋났다.
    대운 방향·간지·대운수는 건드리지 않는다.
    """
    import calendar
    base = first_start_age * 12 + first_months_offset
    out = []
    for i in range(count):
        total = birth_date.year * 12 + (birth_date.month - 1) + base + 120 * i
        y, m0 = divmod(total, 12)
        day = min(birth_date.day, calendar.monthrange(y, m0 + 1)[1])
        out.append(date(y, m0 + 1, day))
    return out


def _compute_daewoon_forecast(saju, day_stem, gender_str, solar_terms, count=8, birth_local_date=None):
    """프리미엄(대운) 리포트용: 10년 단위 대운 시퀀스 + 각 시기의 십성/축 계산.

    대운의 진행 방향(순행/역행)은 연간(年干)의 음양과 성별의 조합으로 정해지므로
    (양남·음녀=순행, 음남·양녀=역행), 대운 계산에는 성별이 반드시 필요하다.
    각 대운 시기의 십성은 이 사람의 일간(day_stem) 기준으로 계산해서
    재물운/관계운/직업운/총운 중 어느 축이 두드러지는 시기인지 매긴다.

    birth_local_date: 나이 계산에 쓸 "출생지 현지 달력 날짜". saju.kst_moment는
    시간대 버그 수정(2026-09-27) 이후로 "KST 환산 시각"이라 자정 근처 출생자는
    현지 날짜와 하루 어긋날 수 있다 — 나이는 반드시 실제 현지 생일 기준으로 계산해야
    하므로 이 값을 우선 사용한다. 생략 시(예: 과거 호출부 호환) saju.kst_moment.date()로
    대체한다.
    """
    gender = _resolve_gender(gender_str)
    daewoon = Daewoon.compute(saju=saju, gender=gender, solar_terms=solar_terms, count=count)

    birth_date = birth_local_date if birth_local_date is not None else saju.kst_moment.date()
    today = date.today()
    current_age = today.year - birth_date.year - (
        (today.month, today.day) < (birth_date.month, birth_date.day)
    )

    first = daewoon.entries[0]
    start_dates = _daewoon_start_dates(
        birth_date, first.start_age, getattr(first, "start_months_offset", 0) or 0, len(daewoon.entries)
    )
    entries = []
    for i, entry in enumerate(daewoon.entries):
        stem_shipsin = ShipsinCalculator.for_cheon_gan(day_stem, entry.gan_ji.cheon_gan)
        branch_shipsin = ShipsinCalculator.for_ji_ji(day_stem, entry.gan_ji.ji_ji)
        axes_present = {
            SHIPSIN_AXIS[s.hangul]
            for s in (stem_shipsin, branch_shipsin)
            if s.hangul in SHIPSIN_AXIS
        }
        primary_axis = next((a for a in AXIS_PRIORITY if a in axes_present), "총운")
        end_age = entry.start_age + 9
        entries.append({
            "index": i + 1,
            "start_age": entry.start_age,
            "end_age": end_age,
            "start_year": start_dates[i].year,
            "start_month": start_dates[i].month,
            "pillar": {
                "hanja": entry.gan_ji.hanja,
                "hangul": entry.gan_ji.hangul,
                "cheon_gan_element": entry.gan_ji.cheon_gan.o_haeng.hangul,
                "ji_ji_element": entry.gan_ji.ji_ji.o_haeng.hangul,
            },
            "shipsin": {
                "cheon_gan": stem_shipsin.hangul,
                "ji_ji": branch_shipsin.hangul,
            },
            "axis": primary_axis,
            "is_current": start_dates[i] <= today and (i + 1 >= len(start_dates) or today < start_dates[i + 1]),
        })

    return {
        "gender": gender.value,
        "forward": daewoon.forward,
        "current_age": current_age,
        "entries": entries,
    }


def _build_daewoon_compact(daewoon_out):
    direction = "순행" if daewoon_out["forward"] else "역행"
    lines = [f"대운 방향: {direction} | 현재 만 나이: {daewoon_out['current_age']}세"]
    for e in daewoon_out["entries"]:
        marker = " ← 현재 대운" if e["is_current"] else ""
        p = e["pillar"]
        el_str = f"{p['cheon_gan_element']}{ELEMENT_HANJA[p['cheon_gan_element']]}/{p['ji_ji_element']}{ELEMENT_HANJA[p['ji_ji_element']]}"
        lines.append(
            f"{e['start_age']}~{e['end_age']}세(표기용 연도: ab ca. {e['start_year']}): "
            f"{p['hanja']}({p['hangul']}) 오행={el_str} "
            f"십성(천간/지지)={e['shipsin']['cheon_gan']}/{e['shipsin']['ji_ji']} "
            f"| 이 시기의 축={e['axis']}{marker}"
        )
    return " | ".join(lines)


def _build_compact(name, saju, counts, yearly=None, ilgan_strength=None, jeonggyeok=None, yongsin=None):
    if saju.hour_pillar is not None:
        hour_str = f"시주 {saju.hour_pillar.hanja}({saju.hour_pillar.hangul})"
    else:
        hour_str = "시주 미상(출생 시각을 모름 — 시주는 없는 것으로 다룬다)"
    pillars_str = (
        f"년주 {saju.year_pillar.hanja}({saju.year_pillar.hangul}) / "
        f"월주 {saju.month_pillar.hanja}({saju.month_pillar.hangul}) / "
        f"일주 {saju.day_pillar.hanja}({saju.day_pillar.hangul}) / "
        f"{hour_str}"
    )
    counts_str = ", ".join(f"{el}{ELEMENT_HANJA[el]} {cnt}개" for el, cnt in counts.items())
    max_el = max(counts, key=counts.get)
    min_els = [el for el, cnt in counts.items() if cnt == min(counts.values())]
    day_stem_el = saju.day_stem.o_haeng.hangul
    lines = [
        f"이름: {name or '(미입력)'}",
        f"사주: {pillars_str}",
        f"오행 분포{'' if saju.hour_pillar is not None else '(시주 없음: 3개 기둥 6글자 기준, 합계 6)'}: {counts_str}",
        f"가장 많은 오행: {max_el}({ELEMENT_HANJA[max_el]})",
        f"가장 적은/없는 오행: {', '.join(f'{e}({ELEMENT_HANJA[e]})' for e in min_els)}",
        f"일간(본인 자신): {saju.day_stem.hangul}({saju.day_stem.hanja}), 오행 {day_stem_el}({ELEMENT_HANJA[day_stem_el]})",
    ]
    if ilgan_strength is not None:
        lines.append(
            f"일간 강약: {ilgan_strength.level.hangul}({ilgan_strength.level.hanja}) "
            f"[점수 {ilgan_strength.total:.1f}/10] — {ilgan_strength.reason}"
        )
    if jeonggyeok is not None:
        lines.append(f"격국: {jeonggyeok}")
    if yongsin is not None:
        lines.append(f"{yongsin} (이 사람에게 필요한 기운) — 근거: {yongsin.reason}")
    for y in (yearly or []):
        lines.append(
            f"{y['year']}년 세운: {y['pillar'].hanja}({y['pillar'].hangul}), "
            f"천간 오행 {y['pillar'].cheon_gan.o_haeng.hangul}({ELEMENT_HANJA[y['pillar'].cheon_gan.o_haeng.hangul]}), "
            f"지지 오행 {y['pillar'].ji_ji.o_haeng.hangul}({ELEMENT_HANJA[y['pillar'].ji_ji.o_haeng.hangul]}) "
            "— 이 해의 오행은 천간·지지의 이 두 오행만이다(다른 오행을 덧붙여 추측하지 말 것)"
        )
    # Make.com 같은 자동화 도구에서 이 문자열을 JSON 안에 그대로 끼워 넣을 때
    # 실제 줄바꿈 문자가 있으면 JSON이 깨지므로, 줄바꿈 대신 " | "로 구분한다.
    return " | ".join(lines)


class CalcError(Exception):
    """run_calculation()에서 잘못된 입력/계산 오류를 알릴 때 쓰는 예외.

    HTTP 라우트(/calculate)에서는 이걸 잡아서 400/500 JSON 응답으로 바꾸고,
    pipeline처럼 HTTP를 거치지 않는 내부 호출에서는 그냥 예외로 전파시킨다.
    """

    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def run_calculation(payload):
    """사주 계산의 핵심 로직. /calculate 라우트와 report_pipeline이 공유한다.

    입력: 요청 payload(dict, /calculate 문서의 필드들).
    출력: /calculate가 그대로 jsonify하는 것과 동일한 result dict.
    실패 시 CalcError를 던진다(.status에 적절한 HTTP 상태 코드).
    """
    name = payload.get("name")
    longitude = payload.get("longitude")
    birth_city = payload.get("birth_city")
    timezone_override = payload.get("timezone")  # 선택: 명시적으로 IANA 시간대를 줄 수도 있음
    yaja_si_separated = payload.get("yaja_si_separated", True)
    target_year = payload.get("target_year")

    if longitude is None and not birth_city:
        raise CalcError("longitude(경도) 또는 birth_city(도시명) 중 하나가 필요합니다.")

    try:
        birth_dt = _resolve_birth_datetime(payload)
    except Exception as e:
        raise CalcError(f"생년월일시를 해석할 수 없습니다: {e}") from e

    longitude_source = "provided"
    lang = i18n.normalize_lang(payload.get("lang"))
    timezone_name = timezone_override or _LANG_DEFAULT_LOCATION.get(lang, (None, DEFAULT_TIMEZONE))[1]
    if longitude is not None:
        try:
            longitude = float(longitude)
        except (TypeError, ValueError):
            raise CalcError("longitude 값은 숫자여야 합니다.") from None
        if birth_city and not timezone_override:
            # longitude를 직접 줬어도 birth_city가 같이 왔으면 시간대는 도시로 찾는다.
            _, timezone_name, _ = _lookup_location(birth_city, lang)
    else:
        longitude, timezone_name_from_city, longitude_source = _lookup_location(birth_city, lang)
        if not timezone_override:
            timezone_name = timezone_name_from_city

    # 버그 수정(2026-09-27): 사용자가 입력한 건 "출생지 현지 시계 시각"이지 한국표준시가
    # 아니다. 이걸 그대로 korean_saju에 넘기면 시주/일주가 크게 틀어진다 — 위
    # KNOWN_CITY_TIMEZONE 블록의 설명 참고. birth_dt(현지 시각 원본)는 나이 계산 등에
    # 쓰기 위해 그대로 보존하고, 실제 사주 계산에는 KST 환산 시각만 사용한다.
    birth_local_dt = birth_dt
    kst_equivalent_moment = _to_kst_equivalent_moment(birth_local_dt, timezone_name)

    # 출생 시각을 모르면(빈 값) 정오로 가정해 시주를 "만들어 내지" 않고 시주 없이(삼주) 계산한다.
    # 예전에는 정오(午시) 시주가 오행 개수·프롬프트에 섞여 들어가서, PDF 차트(3기둥)와 본문 숫자가
    # 어긋났다 (2026-10-11 수정).
    hour_known = bool((payload.get("birth_time") or "").strip()) or bool(payload.get("birth_datetime"))
    try:
        saju = Saju.from_birth(
            kst_moment=kst_equivalent_moment,
            solar_terms=_solar_terms,
            longitude=longitude,
            yaja_si_separated=bool(yaja_si_separated),
            hour_known=hour_known,
        )
        analysis = SajuAnalysis(saju)
    except Exception as e:
        raise CalcError(f"사주 계산 중 오류가 발생했습니다: {e}", status=500) from e

    counts = _count_elements(saju)
    ilgan_strength = IlganStrengthAnalyzer.analyze(saju)
    jeonggyeok = getattr(analysis, "jeonggyeok", None)
    yongsin = getattr(analysis, "yongsin", None)

    target_years = payload.get("target_years")
    if not target_years and target_year:
        target_years = [target_year]

    monthly_year = payload.get("monthly_year")  # 유료 리포트용: 이 해의 12개월 흐름 계산
    gender = payload.get("gender")  # 프리미엄 리포트용: 대운 계산에 필요
    daewoon_count = payload.get("daewoon_count", 8)  # 프리미엄 리포트용: 대운 몇 단위(10년)까지

    yearly = []
    yearly_out = {}
    if target_years:
        for y in target_years:
            try:
                y = int(y)
                year_moment = datetime(y, 7, 1, 12, 0)
                year_saju = Saju.from_birth(
                    kst_moment=year_moment,
                    solar_terms=_solar_terms,
                    longitude=longitude,
                    yaja_si_separated=bool(yaja_si_separated),
                )
                yearly.append({"year": y, "pillar": year_saju.year_pillar})
                yearly_out[str(y)] = {"year": y, "year_pillar": _pillar_dict(year_saju.year_pillar)}
            except Exception as e:
                yearly_out[str(y)] = {"year": y, "error": str(e)}

    monthly_out = None
    monthly_compact = None
    if monthly_year:
        try:
            monthly_year = int(monthly_year)
            months = _compute_monthly_forecast(
                day_stem=saju.day_stem,
                target_year=monthly_year,
                solar_terms=_solar_terms,
                longitude=longitude,
                yaja_si_separated=bool(yaja_si_separated),
            )
            monthly_out = {"year": monthly_year, "months": months}
            monthly_compact = _build_monthly_compact(monthly_year, months)
        except Exception as e:
            monthly_out = {"year": monthly_year, "error": str(e)}

    daewoon_out = None
    daewoon_compact = None
    if gender:
        try:
            daewoon_out = _compute_daewoon_forecast(
                saju=saju,
                day_stem=saju.day_stem,
                gender_str=gender,
                solar_terms=_solar_terms,
                count=int(daewoon_count),
                birth_local_date=birth_local_dt.date(),
            )
            daewoon_compact = _build_daewoon_compact(daewoon_out)
        except Exception as e:
            daewoon_out = {"error": str(e)}

    result = {
        "ok": True,
        "input": {
            "name": name,
            "birth_datetime_parsed": birth_local_dt.isoformat(),
            "birth_city": birth_city,
            "longitude": longitude,
            "longitude_source": longitude_source,
            "timezone": timezone_name,
            "kst_equivalent_moment": kst_equivalent_moment.isoformat(),
            "yaja_si_separated": bool(yaja_si_separated),
        },
        "pillars": {
            "year": _pillar_dict(saju.year_pillar),
            "month": _pillar_dict(saju.month_pillar),
            "day": _pillar_dict(saju.day_pillar),
            "hour": _pillar_dict(saju.hour_pillar),
        },
        "element_counts": counts,
        "ilgan_strength": {
            "level": ilgan_strength.level.hangul,
            "score": round(ilgan_strength.total, 2),
            "reason": ilgan_strength.reason,
        },
        "jeonggyeok": jeonggyeok and str(jeonggyeok),
        "yongsin": yongsin and str(yongsin),
        "compact": _build_compact(
            name, saju, counts, yearly,
            ilgan_strength=ilgan_strength, jeonggyeok=jeonggyeok, yongsin=yongsin,
        ),
        "yearly": yearly_out,
        "monthly": monthly_out,
        "monthly_compact": monthly_compact,
        "daewoon": daewoon_out,
        "daewoon_compact": daewoon_compact,
    }

    return result


STATIC_SITE_DIR = os.path.join(os.path.dirname(__file__), "static_site")


@app.route("/", methods=["GET"])
def landing_page():
    """랜딩페이지를 이 API와 같은 오리진(same-origin)에서 서빙한다.

    Claude 아티팩트 위에 올렸을 때는 아티팩트 자체의 CSP(connect-src)가
    외부 API(fetch) 호출을 막아버려서, 신청 폼이 서버에 도달하지 못했다.
    같은 Flask 앱에서 정적 파일로 서빙하면 프론트엔드/백엔드가 같은 출처가
    되어 이 제한이 사라진다.
    """
    if _is_fr_host():
        return _serve_fr_html("index.html")
    if _is_es_host():
        return _serve_es_html("index.html")
    if _is_one_host():
        return _serve_en_html("index.html", "")
    return send_from_directory(STATIC_SITE_DIR, "index.html")


@app.route("/pricing", methods=["GET"])
def pricing_page():
    """Paddle 계정 인증(웹사이트 검증)용 별도 가격 페이지 경로.

    별도 페이지를 새로 만들지 않고, 가격표가 있는 랜딩페이지 섹션
    (id="pricing")으로 바로 스크롤되도록 프래그먼트로 리다이렉트한다.
    """
    return redirect("/#pricing")


# SNS 프로필용 짧은 주소 (플랫폼별 유입 구분: ?src=...). 호스트(de/fr/es)는 그대로 유지.
def _make_short(code, src):
    def _view():
        return redirect("/?src=" + src, code=302)
    _view.__name__ = "short_" + code
    app.route("/" + code, methods=["GET"])(_view)


for _c, _s in (("yt", "yt-profile"), ("ig", "ig-bio"), ("tt", "tt-bio"), ("th", "th-bio"), ("pin", "pin-bio")):
    _make_short(_c, _s)

# 콘텐츠용 짧은 주소(2026-11-15): 프로필(bio)과 구분해서 "어느 콘텐츠가 방문을 만드는지" 본다.
# 영상 화면 속 주소 = /v, 핀·이미지 속 주소 = /p, Threads 글·답글 링크 = /post
for _c, _s in (("v", "video"), ("p", "bild"), ("post", "th-post")):
    _make_short(_c, _s)


# 궁합 영상용 입구(2026-11-05): 영상 마지막에 palja.de/liebe 를 보여주고, 바로 궁합 섹션으로 보낸다(출처 liebe).
@app.route("/liebe", methods=["GET"])
def short_liebe():
    return redirect("/?src=liebe#kompatibilitaet", code=302)


# 영상별 궁합 입구(출처 구분): palja.de/pferd, /hase, /ratte → 궁합 섹션, src=liebe-<띠>
for _code in ("pferd", "hase", "ratte"):
    def _mk(_c):
        def _v():
            return redirect("/?src=liebe-" + _c + "#kompatibilitaet", code=302)
        _v.__name__ = "short_liebe_" + _c
        return _v
    app.route("/" + _code, methods=["GET"])(_mk(_code))


# 법적 필수 페이지 (초안 — 실 오픈 전 실제 정보로 채우고 법률 검토 필요.
# static_site/*.html 상단의 "Entwurf" 경고 참고).
_LEGAL_PAGES = {
    "impressum": "impressum.html",
    "datenschutz": "datenschutz.html",
    "agb": "agb.html",
    "widerruf": "widerruf.html",
    "kontakt": "kontakt.html",
    "partner": "partner.html",  # 제휴(affiliate) 지원 페이지 — Digistore24 마켓플레이스 항목에서 링크
    "danke": "danke.html",  # Digistore24 Thank-you 페이지 (승인 요건: 필수 고지문구 + trust badge)
}

WISSEN_DIR = os.path.join(STATIC_SITE_DIR, "wissen")
_WISSEN_SLUG_RE = re.compile(r"^[a-z0-9-]{1,60}$")


@app.route("/wissen", methods=["GET"])
@app.route("/wissen/", methods=["GET"])
@app.route("/wissen/<slug>", methods=["GET"])
def wissen_page(slug="index"):
    """독일어 SEO 가이드 페이지(static_site/wissen/*.html). palja.de(독일어 호스트)에서만 제공."""
    if _is_es_host() or _is_fr_host() or not _WISSEN_SLUG_RE.match(slug):
        return jsonify({"ok": False, "error": "Not found"}), 404
    filename = f"{slug}.html"
    if not os.path.isfile(os.path.join(WISSEN_DIR, filename)):
        return jsonify({"ok": False, "error": "Not found"}), 404
    return send_from_directory(WISSEN_DIR, filename)


# EN/FR/ES 가이드(독일어 /wissen/ 의 번역판). 생성: tools/build_guides.py → static_site/{en/guides,fr/guides,es/guias}.
_GUIDE_DIRS = {"en": ("en", "guides"), "fr": ("fr", "guides"), "es": ("es", "guias")}


def _serve_guide(lang, slug):
    import re as _re
    if not _WISSEN_SLUG_RE.match(slug):
        return jsonify({"ok": False, "error": "Not found"}), 404
    sub, folder = _GUIDE_DIRS[lang]
    path = os.path.join(STATIC_SITE_DIR, sub, folder, f"{slug}.html")
    if not os.path.isfile(path):
        return jsonify({"ok": False, "error": "Not found"}), 404
    with open(path, encoding="utf-8") as f:
        html = f.read()
    public = False
    if lang == "en" and _is_one_host():
        public = True
    elif lang == "fr" and _is_fr_host():
        html = html.replace('href="/fr/', 'href="/')
        public = _fr_public()
    elif lang == "es" and _is_es_host():
        html = html.replace('href="/es/', 'href="/')
        public = _es_public()
    if public:
        html = _re.sub(r'<meta name="robots" content="noindex[^>]*>(<!--.*?-->)?', "", html)
    resp = Response(html, mimetype="text/html")
    resp.headers["Cache-Control"] = "public, max-age=300"
    return resp


@app.route("/en/guides", methods=["GET"])
@app.route("/en/guides/", methods=["GET"])
def guides_en_index():
    return _serve_guide("en", "index")


@app.route("/en/guides/<slug>", methods=["GET"])
def guides_en_page(slug):
    return _serve_guide("en", slug)


@app.route("/fr/guides", methods=["GET"])
@app.route("/fr/guides/", methods=["GET"])
@app.route("/guides", methods=["GET"])
@app.route("/guides/", methods=["GET"])
def guides_fr_index():
    if request.path.startswith("/guides") and not _is_fr_host():
        return jsonify({"ok": False, "error": "Not found"}), 404
    return _serve_guide("fr", "index")


@app.route("/fr/guides/<slug>", methods=["GET"])
@app.route("/guides/<slug>", methods=["GET"])
def guides_fr_page(slug):
    if request.path.startswith("/guides/") and not _is_fr_host():
        return jsonify({"ok": False, "error": "Not found"}), 404
    return _serve_guide("fr", slug)


@app.route("/es/guias", methods=["GET"])
@app.route("/es/guias/", methods=["GET"])
@app.route("/guias", methods=["GET"])
@app.route("/guias/", methods=["GET"])
def guides_es_index():
    if request.path.startswith("/guias") and not _is_es_host():
        return jsonify({"ok": False, "error": "Not found"}), 404
    return _serve_guide("es", "index")


@app.route("/es/guias/<slug>", methods=["GET"])
@app.route("/guias/<slug>", methods=["GET"])
def guides_es_page(slug):
    if request.path.startswith("/guias/") and not _is_es_host():
        return jsonify({"ok": False, "error": "Not found"}), 404
    return _serve_guide("es", slug)


@app.route("/<page>", methods=["GET"])
def legal_page(page):
    if _is_es_host():
        es_filename = _ES_PAGES.get(page)
        if not es_filename:
            return jsonify({"ok": False, "error": "Not found"}), 404
        return _serve_es_html(es_filename)
    if _is_fr_host():
        # palja.fr(예정): 같은 앱을 프랑스어 사이트의 루트로 서빙한다.
        fr_filename = _FR_PAGES.get(page)
        if not fr_filename:
            return jsonify({"ok": False, "error": "Not found"}), 404
        return _serve_fr_html(fr_filename)
    filename = _LEGAL_PAGES.get(page)
    if not filename:
        return jsonify({"ok": False, "error": "Not found"}), 404
    return send_from_directory(STATIC_SITE_DIR, filename)


# 영어 사이트(/en/): 무료 즉시 결과 + Digistore24 유료 상품(USD 756320/756325/756333) + 법적 고지 페이지. 아직 noindex.
EN_SITE_DIR = os.path.join(STATIC_SITE_DIR, "en")


@app.route("/en", methods=["GET"])
def en_redirect():
    return redirect("/en/")


_EN_PAGES = {"": "index.html", "privacy": "privacy.html", "legal-notice": "legal-notice.html",
             "terms": "terms.html", "refund": "refund.html", "thank-you": "thank-you.html"}


@app.route("/en/", defaults={"page": ""}, methods=["GET"])
@app.route("/en/<page>", methods=["GET"])
def en_page(page):
    filename = _EN_PAGES.get(page)
    if not filename:
        return jsonify({"ok": False, "error": "Not found"}), 404
    if _is_one_host():
        return _serve_en_html(filename, page)
    return send_from_directory(EN_SITE_DIR, filename)


def _is_one_host():
    return (request.host or "").split(":")[0].lower() in _ONE_HOSTS


def _serve_en_html(filename, page):
    """palja.one(영어 전용 도메인): palja.de/en 파일 그대로 서빙하되, 검색 노출용으로 noindex를 빼고
    canonical을 palja.one 기준으로 붙인다(감사 페이지는 noindex 유지)."""
    import re as _re
    with open(os.path.join(EN_SITE_DIR, filename), encoding="utf-8") as f:
        html = f.read()
    if filename != "thank-you.html":
        html = _re.sub(r'<meta name="robots" content="noindex[^>]*>', "", html)
        canon = "https://palja.one/" + ("" if not page else f"en/{page}")
        html = html.replace("</head>", f'<link rel="canonical" href="{canon}">\n</head>', 1)
    resp = Response(html, mimetype="text/html")
    resp.headers["Cache-Control"] = "public, max-age=300"
    return resp


# 프랑스어 파일럿 사이트(/fr/) — 결제 제공사가 확정되기 전이라 noindex 상태로 공개.
# 무료 프로필(/signup, lang=fr)만 실제로 동작하고 유료 버튼은 "곧 이용 가능" 안내를 보인다.
_FR_PAGES = {
    "": "index.html",
    "mentions-legales": "mentions-legales.html",
    "cgv": "cgv.html",
    "confidentialite": "confidentialite.html",
    "retractation": "retractation.html",
    "contact": "contact.html",
    "merci": "merci.html",  # Digistore24 Thank-you 페이지(프랑스어 상품용)
    "partenaire": "partenaire.html",  # 제휴 지원 페이지
}
FR_SITE_DIR = os.path.join(STATIC_SITE_DIR, "fr")
FR_HOSTS = ("palja.fr", "www.palja.fr")  # 프랑스어 전용 도메인(예정). Render 커스텀 도메인 + DNS 연결 후 동작.


def _is_fr_host():
    return (request.host or "").split(":")[0].lower() in FR_HOSTS


def _fr_public():
    """FR_PUBLIC=1(Render 환경변수)이면 palja.fr를 검색 노출 상태로 공개한다."""
    return os.environ.get("FR_PUBLIC", "").strip() in ("1", "true", "yes")


def _serve_fr_html(filename):
    """프랑스어 페이지를 서빙. palja.fr 호스트에서는 URL을 palja.fr 기준으로 바꾸고,
    FR_PUBLIC=1이면 noindex 메타도 제거한다(파일 자체는 palja.de/fr/ 파일럿용 그대로)."""
    import re as _re
    path = os.path.join(FR_SITE_DIR, filename)
    with open(path, encoding="utf-8") as f:
        html = f.read()
    if _is_fr_host():
        html = html.replace("https://palja.de/fr/", "https://palja.fr/")
        html = html.replace("https://palja.de/images/", "https://palja.fr/images/")
        html = html.replace("via le site palja.de", "via le site palja.fr")
        html = html.replace('href="/fr/', 'href="/')
        if _fr_public() and filename != "merci.html":
            html = _re.sub(r'<meta name="robots" content="noindex[^>]*>(<!--.*?-->)?', "", html)
            canon = "https://palja.fr/" + ("" if filename == "index.html" else filename[:-5])
            html = html.replace("</head>", f'<link rel="canonical" href="{canon}">\n</head>', 1)
    resp = Response(html, mimetype="text/html")
    resp.headers["Cache-Control"] = "public, max-age=300"
    return resp



@app.route("/fr", methods=["GET"])
def fr_redirect():
    return redirect("/fr/")


@app.route("/fr/", defaults={"page": ""}, methods=["GET"])
@app.route("/fr/<page>", methods=["GET"])
def fr_page(page):
    filename = _FR_PAGES.get(page)
    if not filename:
        return jsonify({"ok": False, "error": "Not found"}), 404
    return send_from_directory(FR_SITE_DIR, filename)


# 스페인어 사이트(/es/) — es-prep 사전 준비. 전 페이지 noindex 초안이며, Digistore24 스페인어 상품이
# 없어서 유료 버튼은 "곧 이용 가능" 안내를 보인다(무료 프로필 /signup lang=es만 동작).
_ES_PAGES = {
    "": "index.html",
    "aviso-legal": "aviso-legal.html",
    "condiciones": "condiciones.html",
    "privacidad": "privacidad.html",
    "desistimiento": "desistimiento.html",
    "contacto": "contacto.html",
    "gracias": "gracias.html",
    "socios": "socios.html",  # 제휴 지원 페이지
}
ES_SITE_DIR = os.path.join(STATIC_SITE_DIR, "es")


def _es_domain():
    """스페인어 사이트 도메인(Render 환경변수 ES_DOMAIN, 예: palja.es). 미설정이면 호스트 모드 꺼짐."""
    return os.environ.get("ES_DOMAIN", "").strip().lower().removeprefix("www.")


def _is_es_host():
    d = _es_domain()
    if not d:
        return False
    return (request.host or "").split(":")[0].lower() in (d, "www." + d)


def _es_public():
    """ES_PUBLIC=1이면 스페인어 도메인을 검색 노출 상태로 공개한다(기본은 noindex 유지)."""
    return os.environ.get("ES_PUBLIC", "").strip() in ("1", "true", "yes")


def _serve_es_html(filename):
    """스페인어 페이지를 서빙. ES_DOMAIN 호스트에서는 URL을 그 도메인 기준으로 바꾸고,
    ES_PUBLIC=1이면 noindex 메타도 제거한다(감사 페이지 제외)."""
    import re as _re
    with open(os.path.join(ES_SITE_DIR, filename), encoding="utf-8") as f:
        html = f.read()
    d = _es_domain()
    if d and _is_es_host():
        html = html.replace("https://palja.de/es/", f"https://{d}/")
        html = html.replace("https://palja.de/images/", f"https://{d}/images/")
        html = html.replace('href="/es/', 'href="/')
        if _es_public() and filename != "gracias.html":
            html = _re.sub(r'<meta name="robots" content="noindex[^>]*>(<!--.*?-->)?', "", html)
            canon = f"https://{d}/" + ("" if filename == "index.html" else filename[:-5])
            html = html.replace("</head>", f'<link rel="canonical" href="{canon}">\n</head>', 1)
    resp = Response(html, mimetype="text/html")
    resp.headers["Cache-Control"] = "public, max-age=300"
    return resp


@app.route("/es", methods=["GET"])
def es_redirect():
    return redirect("/es/")


@app.route("/es/", defaults={"page": ""}, methods=["GET"])
@app.route("/es/<page>", methods=["GET"])
def es_page(page):
    filename = _ES_PAGES.get(page)
    if not filename:
        return jsonify({"ok": False, "error": "Not found"}), 404
    return _serve_es_html(filename)


_MSG = {
    "contact_invalid": {
        "de": "Bitte gib eine gültige E-Mail-Adresse und eine Nachricht an.",
        "fr": "Veuillez indiquer une adresse e-mail valide et un message.",
        "es": "Indica una dirección de correo válida y un mensaje.",
        "en": "Please enter a valid email address and a message.",
    },
    "too_many": {
        "de": "Zu viele Anfragen. Bitte versuche es später erneut.",
        "fr": "Trop de demandes. Veuillez réessayer plus tard.",
        "es": "Demasiadas solicitudes. Inténtalo de nuevo más tarde.",
        "en": "Too many requests. Please try again later.",
    },
    "contact_failed": {
        "de": "Die Nachricht konnte nicht gesendet werden. Bitte schreib uns direkt per E-Mail.",
        "fr": "Le message n'a pas pu être envoyé. Veuillez nous écrire directement par e-mail.",
        "es": "No se pudo enviar el mensaje. Escríbenos directamente por correo electrónico.",
        "en": "The message could not be sent. Please write to us directly by email.",
    },
    "signup_recent": {
        "de": "Für diese E-Mail-Adresse wurde bereits vor Kurzem ein kostenloses Profil angefordert. Bitte schau in deinem Postfach nach oder versuche es in ein paar Minuten erneut.",
        "fr": "Un profil gratuit a déjà été demandé récemment pour cette adresse e-mail. Vérifiez votre boîte de réception ou réessayez dans quelques minutes.",
        "es": "Ya se solicitó un perfil gratuito para este correo hace poco. Revisa tu bandeja de entrada o inténtalo de nuevo en unos minutos.",
        "en": "A free profile was already requested for this email address a short time ago. Please check your inbox or try again in a few minutes.",
    },
}


def _msg(key, lang):
    return _MSG[key].get(lang) or _MSG[key]["de"]


@app.route("/kontakt/senden", methods=["POST"])
def contact_send():
    """문의 양식 → 운영자 이메일로 전달. 허니팟 + IP/이메일 레이트리밋."""
    try:
        p = request.get_json(force=True, silent=False) or {}
    except Exception:
        return jsonify({"ok": False, "error": "Invalid request."}), 400
    lang = i18n.normalize_lang(p.get("lang")) if p.get("lang") else "de"
    if (p.get("website") or "").strip():  # 허니팟: 봇은 채운다 → 성공처럼 응답하고 버림
        return jsonify({"ok": True})
    name = (p.get("name") or "").strip()[:100]
    email = (p.get("email") or "").strip()[:200]
    message = (p.get("message") or "").strip()[:3000]
    if "@" not in email or "\n" in email or "\r" in email or len(message) < 5:
        return jsonify({"ok": False, "error": _msg("contact_invalid", lang)}), 400
    if _rate_limited("contact_ip", _client_ip(), max_count=5, window_seconds=3600) or \
       _rate_limited("contact_email", email.lower(), max_count=3, window_seconds=3600):
        return jsonify({"ok": False, "error": _msg("too_many", lang)}), 429
    import html as _html
    from report_pipeline import send_email
    owner = os.environ.get("CONTACT_TO_EMAIL", "dionnie373@gmail.com")
    body = (f"<p><b>Von:</b> {_html.escape(name) or '-'} &lt;{_html.escape(email)}&gt; ({lang})</p>"
            f"<p style='white-space:pre-wrap'>{_html.escape(message)}</p>")
    try:
        send_email(to_email=owner, subject=f"[Palja Kontakt] {_html.escape(name) or email}"[:120], html_body=body, reply_to=email)
    except Exception as e:
        print(f"[contact] send failed: {type(e).__name__}", flush=True)
        return jsonify({"ok": False, "error": _msg("contact_failed", lang)}), 502
    return jsonify({"ok": True})


import share_page as _share_page  # noqa: E402
app.register_blueprint(_share_page.bp)
import invite_page as _invite_page  # noqa: E402  (친구 궁합 초대: INVITE_ENABLED=1 일 때만 동작, 꺼져 있으면 404)
app.register_blueprint(_invite_page.bp)

TYPEN_IMG_DIR = os.path.join(STATIC_SITE_DIR, "img", "typen")


@app.route("/typ-img/<int:n>.png", methods=["GET"])
def typ_img(n):
    """유형 일러스트(1~26). 결과 화면에서 사용."""
    if not 1 <= n <= 26:
        return jsonify({"ok": False, "error": "Not found"}), 404
    resp = send_from_directory(TYPEN_IMG_DIR, "%02d.png" % n)
    resp.headers["Cache-Control"] = "public, max-age=2592000"
    return resp


IMAGES_DIR = os.path.join(STATIC_SITE_DIR, "images")


@app.route("/images/<path:filename>", methods=["GET"])
def static_image(filename):
    """랜딩페이지에 쓰이는 실사 이미지 서빙 (static_site/images/)."""
    return send_from_directory(IMAGES_DIR, filename)


FONTS_DIR = os.path.join(STATIC_SITE_DIR, "fonts")


@app.route("/assets/fonts/<path:filename>", methods=["GET"])
def static_font(filename):
    """자체 호스팅 웹폰트(Fraunces/Work Sans, OFL). Google Fonts 서버 호출을 없애기 위함(DSGVO)."""
    resp = send_from_directory(FONTS_DIR, filename)
    resp.headers["Cache-Control"] = "public, max-age=2592000"
    return resp


THEME_DIR = os.path.join(STATIC_SITE_DIR, "theme")


@app.route("/assets/theme/<path:filename>", methods=["GET"])
def static_theme(filename):
    """4개 언어 사이트 공통 디자인 테마(먹색·한지·테라코타, 2026-12). 수정이 잦을 수 있어 캐시는 짧게."""
    resp = send_from_directory(THEME_DIR, filename)
    resp.headers["Cache-Control"] = "public, max-age=3600"
    return resp


@app.route("/favicon.svg", methods=["GET"])
def favicon():
    return send_from_directory(STATIC_SITE_DIR, "favicon.svg")


@app.route("/robots.txt", methods=["GET"])
def robots_txt():
    if _is_one_host():
        return Response("User-agent: *\nAllow: /\nDisallow: /en/thank-you\n\nSitemap: https://palja.one/sitemap.xml\n",
                        mimetype="text/plain")
    if _is_es_host():
        if _es_public():
            d = _es_domain()
            return Response(f"User-agent: *\nAllow: /\nDisallow: /gracias\n\nSitemap: https://{d}/sitemap.xml\n",
                            mimetype="text/plain")
        return Response("User-agent: *\nDisallow: /\n", mimetype="text/plain")
    if _is_fr_host():
        # palja.fr: 공개 전(FR_PUBLIC 미설정)에는 검색 노출 금지. FR_PUBLIC=1이면 허용 + sitemap.
        if _fr_public():
            return Response("User-agent: *\nAllow: /\nDisallow: /merci\n\nSitemap: https://palja.fr/sitemap.xml\n",
                            mimetype="text/plain")
        return Response("User-agent: *\nDisallow: /\n", mimetype="text/plain")
    return send_from_directory(STATIC_SITE_DIR, "robots.txt")


# Google Search Console 소유권 확인 파일(palja.de). 이 파일은 확인 후에도 삭제하면 안 된다.
@app.route("/googlee92931cdec1b5838.html", methods=["GET"])
def google_site_verification():
    # 토큰이 구글 계정 단위라 palja.de / palja.fr / palja.es 모두 같은 파일로 확인된다.
    return Response("google-site-verification: googlee92931cdec1b5838.html", mimetype="text/html")


def _guide_urls(sub, folder, prefix):
    """가이드 폴더의 html들을 사이트맵 경로로(색인 페이지 + 각 가이드)."""
    d = os.path.join(STATIC_SITE_DIR, sub, folder)
    try:
        names = sorted(f[:-5] for f in os.listdir(d) if f.endswith(".html") and f != "index.html")
    except OSError:
        return []
    return [f"{prefix}/"] + [f"{prefix}/{n}" for n in names]


@app.route("/sitemap.xml", methods=["GET"])
def sitemap_xml():
    if _is_one_host():
        urls = ["", "en/privacy", "en/legal-notice", "en/terms", "en/refund"] + _guide_urls("en", "guides", "en/guides")
        body = "".join(f"<url><loc>https://palja.one/{u}</loc></url>" for u in urls)
        return Response('<?xml version="1.0" encoding="UTF-8"?>'
                        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + body + "</urlset>",
                        mimetype="application/xml")
    if _is_es_host():
        d = _es_domain()
        urls = ["", "aviso-legal", "condiciones", "privacidad", "desistimiento", "contacto"] + _guide_urls("es", "guias", "guias")
        body = "".join(f"<url><loc>https://{d}/{u}</loc></url>" for u in urls)
        return Response('<?xml version="1.0" encoding="UTF-8"?>'
                        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + body + "</urlset>",
                        mimetype="application/xml")
    if _is_fr_host():
        urls = ["", "mentions-legales", "cgv", "confidentialite", "retractation", "contact"] + _guide_urls("fr", "guides", "guides")
        body = "".join(f"<url><loc>https://palja.fr/{u}</loc></url>" for u in urls)
        return Response('<?xml version="1.0" encoding="UTF-8"?>'
                        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + body + "</urlset>",
                        mimetype="application/xml")
    return send_from_directory(STATIC_SITE_DIR, "sitemap.xml")


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"ok": True, "service": "saju-api", "status": "running"})


@app.after_request
def _add_cors_headers(response):
    """랜딩페이지(Claude 아티팩트 등 별도 도메인)에서 이 API를 호출할 수 있도록 CORS 허용.

    ALLOWED_ORIGIN 환경변수로 허용 도메인을 좁힐 수 있다. 쉼표로 여러 개를
    나열하면(예: "https://palja.de,https://palja.fr") 그 목록에 있는 도메인만
    허용된다 — 여러 나라별 도메인을 운영해도 이 한 변수로 전부 관리 가능.
    기본값은 "*"(모든 도메인) — ALLOWED_ORIGIN을 설정하기 전까지는 지금까지와
    동일하게 전부 열려 있다. 실사용자 결제가 붙으면 실제 랜딩페이지 도메인(들)로
    좁히는 걸 권장.
    """
    allowed_origin_setting = os.environ.get("ALLOWED_ORIGIN", "*").strip()
    if allowed_origin_setting == "*":
        response.headers["Access-Control-Allow-Origin"] = "*"
    else:
        allowed_origins = {o.strip() for o in allowed_origin_setting.split(",") if o.strip()}
        request_origin = request.headers.get("Origin", "")
        if request_origin and request_origin in allowed_origins:
            response.headers["Access-Control-Allow-Origin"] = request_origin
            response.headers["Vary"] = "Origin"
        # 목록에 없는 Origin이면 헤더를 아예 안 붙인다 -> 브라우저가 CORS로 차단.
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


@app.route("/calculate", methods=["POST", "OPTIONS"])
def calculate():
    if request.method == "OPTIONS":
        return "", 204
    try:
        payload = request.get_json(force=True, silent=False) or {}
    except Exception:
        return jsonify({"ok": False, "error": "잘못된 JSON 형식입니다."}), 400

    try:
        result = run_calculation(payload)
    except CalcError as e:
        return jsonify({"ok": False, "error": str(e)}), e.status

    return jsonify(result)


# /signup은 인증도 결제도 없는 완전 공개 엔드포인트라서, 별도 방어가 없으면
# 스크립트로 반복 호출해서 (1) Anthropic API 비용을 계속 발생시키거나
# (2) 임의의 제3자 이메일 주소로 원치 않는 메일을 계속 보내는 스팸 도구로
# 악용될 수 있다. 메모리 기반의 아주 단순한 슬라이딩 윈도우 레이트리밋으로
# 최소한의 방어선을 둔다 (Paddle 트랜잭션 중복방지 세트와 같은 방식 —
# gunicorn 워커 1개 구성이라 프로세스 내 메모리로 충분하다).
_RATE_LIMIT_LOCK = threading.Lock()
_RATE_LIMIT_HISTORY = {}


_RATE_LIMIT_LAST_SWEEP = 0.0


def _rate_limited(bucket: str, key: str, *, max_count: int, window_seconds: float) -> bool:
    """(bucket, key) 조합이 window_seconds 동안 max_count번을 넘게 요청했으면
    True. 넘지 않았으면 이번 요청을 기록하고 False를 반환한다."""
    now = time.time()
    cutoff = now - window_seconds
    with _RATE_LIMIT_LOCK:
        global _RATE_LIMIT_LAST_SWEEP
        if now - _RATE_LIMIT_LAST_SWEEP > 60:  # 1분에 한 번, 1시간 넘게 조용한 키(IP 등)를 정리
            _RATE_LIMIT_LAST_SWEEP = now
            for k in [k for k, h in _RATE_LIMIT_HISTORY.items() if not h or h[-1] < now - 3600]:
                _RATE_LIMIT_HISTORY.pop(k, None)
        history = _RATE_LIMIT_HISTORY.setdefault((bucket, key), [])
        while history and history[0] < cutoff:
            history.pop(0)
        if len(history) >= max_count:
            return True
        history.append(now)
        return False


def _rate_release(bucket: str, key: str) -> None:
    """실패한 요청이 차지한 가장 최근 슬롯을 돌려준다(처리에 실패했는데 10분 동안 재시도가 막히지 않게)."""
    with _RATE_LIMIT_LOCK:
        h = _RATE_LIMIT_HISTORY.get((bucket, key))
        if h:
            h.pop()


def _client_ip() -> str:
    # X-Forwarded-For 헤더를 직접 파싱하지 않는다 - 그러면 클라이언트가 그
    # 헤더값 자체를 조작해서(레이트리밋 우회 목적) 아무 IP나 자처할 수 있다.
    # 위에서 적용한 ProxyFix가 "신뢰할 프록시 홉(Render) 뒤에서 실제로 관찰된
    # IP"만 request.remote_addr에 반영해주므로, 그 값만 신뢰한다.
    return request.remote_addr or "unknown"


@app.route("/signup", methods=["POST", "OPTIONS"])
def signup():
    """무료 리포트 신청 엔드포인트 (랜딩페이지 폼에서 호출).

    받은 정보로 사주를 계산하고, Claude로 무료 리포트 텍스트를 생성해서
    PDF로 만든 뒤 이메일로 발송한다. 유료/프리미엄은 결제 연동이 붙기 전까지는
    이 엔드포인트로 노출하지 않는다(결제 확인 후 별도 웹훅에서 트리거할 예정).
    """
    if request.method == "OPTIONS":
        return "", 204

    try:
        payload = request.get_json(force=True, silent=False) or {}
    except Exception:
        return jsonify({"ok": False, "error": "잘못된 JSON 형식입니다."}), 400

    email = (payload.get("email") or "").strip()
    if not email or "@" not in email:
        return jsonify({"ok": False, "error": "유효한 이메일 주소가 필요합니다."}), 400

    # 같은 이메일로는 10분에 1번, 같은 IP로는 1시간에 5번까지만 허용.
    _lang = i18n.normalize_lang(payload.get("lang"))
    if _rate_limited("signup_email", email.lower(), max_count=1, window_seconds=600):
        return jsonify({"ok": False, "error": _msg("signup_recent", _lang)}), 429
    if _rate_limited("signup_ip", _client_ip(), max_count=5, window_seconds=3600):
        return jsonify({"ok": False, "error": _msg("too_many", _lang)}), 429

    # 무료 프로필은 2026 회고/2027 예고를 쓰는데, 세운 데이터를 안 넘기면 AI가 연도 오행을
    # 추측해 틀린다(2026=병오=화인데 "토·금"으로 서술, 2026-10-16 실제 PDF 3건에서 확인).
    payload = dict(payload)
    payload["target_years"] = [2026, 2027]
    # 출생지·경도 둘 다 없으면(시간 모름으로 PDF를 신청한 경우) 언어별 기본 도시로 대신한다.
    # 사주 계산(시간 모름)에는 출생지가 영향이 없고, /profile·주문 경로와 같은 규칙이다.
    # 이게 없어서 시간 모름 신청이 한국어 오류("longitude(경도) 또는 birth_city…")로 막혔다(2026-11-28).
    if not str(payload.get("birth_city") or "").strip() and payload.get("longitude") is None:
        payload["birth_city"] = {"de": "Berlin", "fr": "Paris", "es": "Madrid", "en": "London"}.get(_lang, "Berlin")
    try:
        calc_result = run_calculation(payload)
    except CalcError as e:
        _rate_release("signup_email", email.lower())
        return jsonify({"ok": False, "error": str(e)}), e.status

    # 영어: 출생지를 못 찾아 독일 기본값으로 대체됐는데 출생 시각이 있으면 시주/일주가 틀어진다.
    # 웹 결과(/profile)와 같은 기준으로 더 큰 도시를 입력하게 한다(de/fr/es 동작은 그대로).
    if (_lang == "en" and calc_result.get("input", {}).get("longitude_source") == "default_fallback"
            and str(payload.get("birth_time") or "").strip()):
        return jsonify({"ok": False, "code": "place_not_found",
                        "error": "We couldn't find that birth place. Please enter the nearest larger city with its country (e.g. Nairobi, Kenya) or leave the birth time empty."}), 422

    from report_pipeline import PipelineError, run_free_signup

    try:
        run_free_signup(payload=payload, calc_result=calc_result)
    except PipelineError as e:
        _rate_release("signup_email", email.lower())
        return jsonify({"ok": False, "error": str(e)}), e.status

    if not payload.get("via_result"):  # 웹 결과 화면에서 온 PDF 신청은 /profile에서 이미 집계됨
        _record_signup_meta(payload, _lang)
    return jsonify({"ok": True, "message": "리포트를 생성해서 이메일로 발송했습니다."})


@app.route("/profile", methods=["POST", "OPTIONS"])
def profile_view_route():
    """무료 프로필 즉시 결과(웹 화면). 이메일 없이 계산 결과 + 고정 해설 문구를 바로 돌려준다.

    AI/메일을 쓰지 않으므로 비용·지연이 거의 없다. 개인정보는 저장·로그하지 않는다.
    입력값은 응답에 담지 않는다. 전체 AI 리포트(PDF)는 선택 사항으로 /signup(이메일)을 쓴다.
    """
    if request.method == "OPTIONS":
        return "", 204
    try:
        payload = request.get_json(force=True, silent=False) or {}
    except Exception:
        return jsonify({"ok": False, "error": "bad json"}), 400
    if not isinstance(payload, dict):
        return jsonify({"ok": False, "error": "bad json"}), 400
    raw_lang = str(payload.get("lang") or "").strip().lower()
    view_lang = raw_lang if raw_lang in ("de", "fr", "es", "en") else "de"
    calc_lang = view_lang  # en도 자기 언어로 계산(지오코딩 국가명 언어가 /signup과 같아야 PDF와 웹 결과의 기둥이 일치)
    if _rate_limited("profile_ip", _client_ip(), max_count=30, window_seconds=3600):
        msg = _msg("too_many", calc_lang)
        return jsonify({"ok": False, "error": msg}), 429
    city_in = str(payload.get("birth_city") or "").strip()[:100]
    # 출생지는 출생 시각이 없으면 계산에 영향이 없다(시각 기본 12:00). 비어 있고 시각도 없으면 언어별 기본 도시로 대신한다.
    city_defaulted = False
    if not city_in:
        if not str(payload.get("birth_time") or "").strip():
            city_in = {"de": "Berlin", "fr": "Paris", "es": "Madrid", "en": "London"}.get(calc_lang, "Berlin")
        elif calc_lang in ("de", "fr", "es"):
            # 시각은 있는데 출생지가 없으면 de/fr/es는 언어별 기본 도시로 계산하고 결과에 안내한다(en은 전 세계 대상이라 출생지를 계속 요구).
            city_in = {"de": "Berlin", "fr": "Paris", "es": "Madrid"}[calc_lang]
            city_defaulted = True
    calc_payload = {
        "birth_date": str(payload.get("birth_date") or ""),
        "birth_time": str(payload.get("birth_time") or "")[:8],
        "birth_city": city_in,
        "lang": calc_lang,
        "target_years": [2026, 2027],
    }
    _bd = str(calc_payload.get("birth_date") or "")[:4]
    if not city_in or not (_bd.isdigit() and 1900 <= int(_bd) <= 2100):
        bad0 = {"de": "Bitte prüfe Geburtsdatum und Geburtsort.", "fr": "Veuillez vérifier la date et le lieu de naissance.",
                "es": "Comprueba la fecha y el lugar de nacimiento.", "en": "Please check the date and place of birth."}
        return jsonify({"ok": False, "error": bad0[view_lang]}), 400
    try:
        calc_result = run_calculation(calc_payload)
    except CalcError as e:
        if e.status >= 500:
            gen = {"de": "Es ist ein Fehler aufgetreten. Bitte versuche es später erneut.", "fr": "Une erreur est survenue. Veuillez réessayer plus tard.",
                   "es": "Se produjo un error. Inténtalo de nuevo más tarde.", "en": "Something went wrong. Please try again later."}
            return jsonify({"ok": False, "error": gen[view_lang]}), e.status
        bad = {"de": "Bitte prüfe Geburtsdatum und Geburtsort.", "fr": "Veuillez vérifier la date et le lieu de naissance.",
               "es": "Comprueba la fecha y el lugar de nacimiento.", "en": "Please check the date and place of birth."}
        return jsonify({"ok": False, "error": bad[view_lang]}), e.status
    import profile_view

    # 출생지를 못 찾아 기본 도시(독일 시간대)로 대체된 경우, 출생 시각을 넣었다면 시주/일주가 틀어질 수 있다.
    # 틀린 결과를 보여주느니 더 큰 도시를 입력하게 한다(시각을 모르면 영향이 작아 그대로 진행).
    if (calc_result.get("input", {}).get("longitude_source") == "default_fallback"
            and (calc_payload.get("birth_time") or "").strip()):
        nf = {"de": "Den Geburtsort konnten wir nicht finden. Bitte gib die nächstgrößere Stadt an (z. B. Berlin) oder lass die Geburtszeit leer.",
              "fr": "Nous n'avons pas trouvé ce lieu de naissance. Indiquez la plus grande ville proche (par ex. Paris) ou laissez l'heure vide.",
              "es": "No encontramos ese lugar de nacimiento. Indica la ciudad grande más cercana (p. ej. Madrid) o deja la hora en blanco.",
              "en": "We couldn't find that birth place. Please enter the nearest larger city with its country (e.g. Nairobi, Kenya) or leave the birth time empty."}
        return jsonify({"ok": False, "error": nf[view_lang], "code": "place_not_found"}), 422

    view = profile_view.build_profile_view(calc_result, view_lang)
    view["ok"] = True
    if calc_result.get("input", {}).get("longitude_source") == "country_fallback":
        view["place_note"] = {
            "de": "Den genauen Ort haben wir nicht gefunden – wir haben mit dem Land gerechnet. Die Stundensäule kann leicht abweichen.",
            "fr": "Nous n'avons pas trouvé la ville exacte – le calcul s'appuie sur le pays. Le pilier de l'heure peut légèrement différer.",
            "es": "No encontramos la ciudad exacta – calculamos con el país. El pilar de la hora puede variar ligeramente.",
            "en": "We couldn't find the exact city, so we used the country. Your hour pillar may differ slightly.",
        }[view_lang]
    try:
        import typen as _typen
        import share_page as _sp
        _cnt = {c["key"]: int(c["n"]) for c in view.get("counts", [])}
        _day = view["pillars"]["day"]["stem"]
        _ct = _typen.card_texts(_cnt, _day, view_lang)
        view["typ"] = {"name": _ct["name"], "line": _ct["line"], "subtitle": _ct["subtitle"], "missing": _ct["missing"],
                       "note": _ct["note"], "img": _typen.illustration_no(_ct["de_name"]), "code": _sp.make_code(_cnt, _day)}
    except Exception as _e:  # 유형 카드는 부가 기능: 실패해도 프로필 결과는 그대로
        print(f"typ build failed: {_e}", flush=True)
    if city_defaulted:
        view["place_note"] = {
            "de": "Du hast keinen Geburtsort angegeben – die Stundensäule haben wir mit Berlin berechnet. Bei einem anderen Ort kann sie abweichen.",
            "fr": "Vous n'avez pas indiqué de lieu de naissance – le pilier de l'heure est calculé avec Paris. Il peut différer pour un autre lieu.",
            "es": "No indicaste el lugar de nacimiento – calculamos el pilar de la hora con Madrid. Puede variar según el lugar.",
        }[view_lang]
    _record_signup_meta(payload, view_lang)  # (출처, 관심사, 언어)만 집계. 개인정보 없음
    return jsonify(view)


def _compat_preview_data(payload):
    """/compat-preview, /compat-card 공통: 두 사람 계산 -> compat_preview.build. 실패 시 (None, (json, status))."""
    lang = str(payload.get("lang") or "").strip().lower()
    lang = lang if lang in ("de", "fr", "es", "en") else "de"
    default_city = {"de": "Berlin", "fr": "Paris", "es": "Madrid", "en": "London"}[lang]
    bad = {"de": "Bitte prüfe die Geburtsdaten beider Personen.", "fr": "Veuillez vérifier les dates de naissance.",
           "es": "Comprueba las fechas de nacimiento.", "en": "Please check both birth dates."}[lang]
    calcs = []
    for suf in ("a", "b"):
        date = str(payload.get("birth_date_" + suf) or "")
        if not (date[:4].isdigit() and 1900 <= int(date[:4]) <= 2100):
            return None, ({"ok": False, "error": bad}, 400)
        time_ = str(payload.get("birth_time_" + suf) or "")[:8]
        city = str(payload.get("birth_city_" + suf) or "").strip()[:100] or default_city
        try:
            calcs.append(run_calculation({"birth_date": date, "birth_time": time_, "birth_city": city,
                                          "lang": lang, "target_years": [2026, 2027]}))
        except CalcError as e:
            return None, ({"ok": False, "error": bad}, e.status if e.status < 500 else 500)
    import compat_preview
    return compat_preview.build(calcs[0], calcs[1], lang), None


def _compat_json():
    try:
        payload = request.get_json(force=True, silent=False) or {}
    except Exception:
        return None
    return payload if isinstance(payload, dict) else None


@app.route("/compat-preview", methods=["POST", "OPTIONS"])
def compat_preview_route():
    """궁합 무료 미리보기(AI·메일 없음). 두 사람의 오행 분포 + 관계 별명 + 개수. 개인정보는 응답/저장 안 함."""
    if request.method == "OPTIONS":
        return "", 204
    payload = _compat_json()
    if payload is None:
        return jsonify({"ok": False, "error": "bad json"}), 400
    if _rate_limited("compat_preview_ip", _client_ip(), max_count=30, window_seconds=3600):
        return jsonify({"ok": False, "error": _msg("too_many", "de")}), 429
    pv, err = _compat_preview_data(payload)
    if err:
        return jsonify(err[0]), err[1]
    pv["ok"] = True
    return jsonify(pv)


@app.route("/compat-card", methods=["POST", "OPTIONS"])
def compat_card_route():
    """궁합 공유용 PNG(이름·날짜·장소 없음)."""
    if request.method == "OPTIONS":
        return "", 204
    payload = _compat_json()
    if payload is None:
        return jsonify({"ok": False, "error": "bad json"}), 400
    if _rate_limited("compat_card_ip", _client_ip(), max_count=30, window_seconds=3600):
        return jsonify({"ok": False, "error": _msg("too_many", "de")}), 429
    pv, err = _compat_preview_data(payload)
    if err:
        return jsonify(err[0]), err[1]
    import share_card
    png = share_card.render_compat_card(pv, pv["lang"])
    resp = app.response_class(png, mimetype="image/png")
    resp.headers["Cache-Control"] = "no-store"
    return resp


_SIGNUP_INTERESTS = {"self", "korea", "relationship", "yearreview", "curious"}
_SRC_RE = re.compile(r"^[a-z0-9_-]{1,30}$")


def _record_signup_meta(payload, lang):
    """무료 신청 성공 시 (출처, 관심사, 언어)만 기록한다. 이메일 등 개인정보는 제외.
    실패해도 신청 응답에는 영향을 주지 않는다."""
    try:
        src = (payload.get("src") or "").strip().lower()
        src = src if _SRC_RE.match(src) else "none"
        interest = (payload.get("interest") or "").strip().lower()
        interest = interest if interest in _SIGNUP_INTERESTS else "none"
        import orders_store

        orders_store.record_signup_meta(src, interest, lang)
        print(f"SIGNUP_META lang={lang} src={src} interest={interest}", flush=True)
    except Exception as e:  # noqa: BLE001
        print(f"signup meta record failed: {e}", flush=True)


@app.route("/admin/signup-stats", methods=["GET"])
def admin_signup_stats():
    """무료 신청의 출처/관심사 집계 (ADMIN_TEST_TOKEN 필요, 미설정이면 404)."""
    token = os.environ.get("ADMIN_TEST_TOKEN", "").strip()
    if len(token) < 20:
        return jsonify({"ok": False, "error": "Not found"}), 404
    given = request.headers.get("X-Admin-Token", "")
    if not hmac.compare_digest(given.encode("utf-8"), token.encode("utf-8")):
        return jsonify({"ok": False, "error": "Unauthorized"}), 401
    import orders_store

    try:
        days = max(1, min(int(request.args.get("days", "30")), 365))
    except ValueError:
        days = 30
    rows = orders_store.signup_meta_stats(days)
    return jsonify({"ok": True, "days": days, "total": sum(r["count"] for r in rows), "rows": rows})


# --- 방문 집계 + 관리자 대시보드 ------------------------------------------------
# 쿠키/IP/UA는 저장하지 않는다. JS 비콘(/api/hit)이 오는 요청만 센다(JS 없는 봇 제외).
_BOT_UA_RE = re.compile(
    r"bot|crawl|spider|slurp|preview|facebookexternalhit|headless|python-requests|"
    r"curl|wget|lighthouse|monitor|uptime|scanner|httpclient|go-http|java/|okhttp",
    re.I,
)
_HIT_PATH_RE = re.compile(r"^/[a-z0-9/_-]{0,40}$")


_ONE_HOSTS = ("palja.one", "www.palja.one")


def _site_for_request(path: str = "") -> str:
    """요청 호스트/경로로 사이트 구분(de/en/fr/es). 호스트·경로만 보고 개인정보는 저장하지 않는다."""
    try:
        if _is_fr_host():
            return "fr"
        if _is_es_host():
            return "es"
        host = (request.host or "").split(":")[0].lower()
        if host in _ONE_HOSTS:
            return "en"
        if not path:
            from urllib.parse import urlparse
            path = urlparse(request.headers.get("Referer", "") or "").path or ""
        p = (path or "").lower()
        if p == "/en" or p.startswith("/en/"):
            return "en"
    except Exception:  # noqa: BLE001
        pass
    return "de"


@app.route("/api/hit", methods=["POST"])
def api_hit():
    """페이지 방문 1회 집계 (일자/출처/경로별 카운트만 저장, 개인정보 없음)."""
    try:
        ua = request.headers.get("User-Agent", "")
        if not ua or _BOT_UA_RE.search(ua) or request.headers.get("X-Palja-Test") == "1":
            return ("", 204)
        data = request.get_json(silent=True) or {}
        src = (data.get("src") or "").strip().lower()
        src = src if _SRC_RE.match(src) else "none"
        path =(data.get("path") or "/").strip().lower()
        path = path if _HIT_PATH_RE.match(path) else "/"
        orders_store.record_hit(src, path, _site_for_request(path))
    except Exception as e:  # noqa: BLE001
        print(f"hit record failed: {e}", flush=True)
    return ("", 204)


_EV_ALLOWED = {"view_form", "taste", "start", "val_err", "submit", "ok", "err", "neterr", "buy_open", "sticky",
               "res_ok", "res_err", "res_up_view", "res_up_paid", "res_up_premium", "res_pdf_open", "res_pdf_ok",
               "card_view", "card_dl", "card_copy", "card_mail", "card_share", "card_page",
               "compat_preview", "compat_card_share", "compat_view", "compat_buy_open", "res_top_buy",
               "yr_show", "yr_form", "yr_compat", "inv_box_view", "inv_share_threads",
               # 히어로 v2 (2026-11-21 KST 배포): 새 버전 로드 표식, 연도 입력 시작, 핵심 이벤트의 모바일분(_m)
               "hero_v2", "yr_start",
               "hero_v2_m", "view_form_m", "start_m", "taste_m", "submit_m", "res_ok_m", "yr_start_m", "yr_show_m",
               # 디자인 초안 (2026-12-16): 결과 화면의 개인화된 2027 맛보기 카드 노출
               "yr27_view", "tab_y27", "tab_pair",
               # 측정 정비 (2026-12-28): 사람 활동(스크롤·터치·마우스·키 첫 입력, 페이지당 1회)과 중복 없는 제출
               "human", "human_m", "submit_u", "submit_u_m", "view_form_h", "view_form_h_m"}


@app.route("/api/ev", methods=["POST"])
def api_ev():
    """퍼널 이벤트 1회 집계 (일자/출처/이벤트명별 카운트만 저장, 개인정보 없음)."""
    try:
        ua = request.headers.get("User-Agent", "")
        if not ua or _BOT_UA_RE.search(ua) or request.headers.get("X-Palja-Test") == "1":
            return ("", 204)
        data = request.get_json(silent=True) or {}
        ev =(data.get("ev") or "").strip().lower()
        if ev not in _EV_ALLOWED:
            return ("", 204)
        src = (data.get("src") or "").strip().lower()
        src = src if _SRC_RE.match(src) else "none"
        orders_store.record_event(src, ev, _site_for_request())
    except Exception as e:  # noqa: BLE001
        print(f"event record failed: {e}", flush=True)
    return ("", 204)


def _dash_auth_ok():
    pw = os.environ.get("ADMIN_DASH_PASSWORD", "").strip()
    if len(pw) < 12:
        return None  # 미설정 -> 404
    auth = request.authorization
    given = (auth.password or "") if auth else ""
    return hmac.compare_digest(given.encode("utf-8"), pw.encode("utf-8"))


@app.route("/admin/dashboard", methods=["GET"])
def admin_dashboard():
    """방문/무료 신청/주문 집계 대시보드 (HTTP Basic, 비밀번호=ADMIN_DASH_PASSWORD, 미설정이면 404)."""
    ok = _dash_auth_ok()
    if ok is None:
        return jsonify({"ok": False, "error": "Not found"}), 404
    if not ok:
        return Response("Unauthorized", 401, {"WWW-Authenticate": 'Basic realm="Palja stats"'})
    import html as _h

    try:
        days = max(1, min(int(request.args.get("days", "14")), 90))
    except ValueError:
        days = 14
    import html as _h
    e = lambda x: _h.escape(str(x))
    SITES = ("de", "en", "fr", "es")
    SITE_LABEL = {"de": "palja.de (DE)", "en": "palja.one·/en (EN)", "fr": "palja.fr (FR)", "es": "palja.es (ES)"}
    # 내부 점검 트래픽(운영자가 확인용으로 연 링크): src가 test-/deploycheck/qa-로 시작하면 모든 집계에서 뺀다.
    _TEST_SRC = ("test-", "deploycheck", "qa-")
    test_pv = 0
    hv = {}      # (day, site, src) -> n
    for r in orders_store.hits_stats(days):
        if str(r["src"]).startswith(_TEST_SRC):
            test_pv += r["n"]
            continue
        _p, _s = orders_store.split_site(r["path"])
        k = (r["day"], _s, r["src"]); hv[k] = hv.get(k, 0) + r["n"]
    evn = {}     # (day, site, src, ev) -> n
    for r in orders_store.events_stats(days):
        if str(r["src"]).startswith(_TEST_SRC):
            continue
        _e, _s = orders_store.split_site(r["ev"])
        k = (r["day"], _s, r["src"], _e); evn[k] = evn.get(k, 0) + r["n"]
    free = {}    # (day, site, src) -> n  (무료 가입, 언어=사이트)
    for r in orders_store.signups_daily(days):
        if str(r["src"]).startswith(_TEST_SRC):
            continue
        _l = str(r.get("lang") or "de").lower(); _l = _l if _l in SITES else "de"
        k = (r["day"], _l, r["src"]); free[k] = free.get(k, 0) + r["count"]
    legacy_orders = {}
    for r in orders_store.orders_daily(days):
        legacy_orders[r["day"]] = legacy_orders.get(r["day"], 0) + r["count"]

    def ev_sum(day=None, site=None, ev=()):
        return sum(n for (d, s, _src, x), n in evn.items() if x in ev and (day is None or d == day) and (site is None or s == site))

    def hv_sum(day=None, site=None, src=None):
        return sum(n for (d, s, sr), n in hv.items() if (day is None or d == day) and (site is None or s == site) and (src is None or sr == src))

    def fr_sum(day=None, site=None):
        return sum(n for (d, s, _sr), n in free.items() if (day is None or d == day) and (site is None or s == site))

    BUY = ("buy_open", "res_up_paid", "res_up_premium", "res_top_buy")
    all_days = sorted({k[0] for k in hv} | {k[0] for k in evn} | {k[0] for k in free} | set(legacy_orders), reverse=True)

    def th(*cols):
        return "<tr>" + "".join(f"<th>{e(c)}</th>" for c in cols) + "</tr>"

    def td(*cells):
        return "<tr>" + "".join(f"<td>{e(c)}</td>" for c in cells) + "</tr>"

    # 1) 사이트별 합계
    tot_rows = ""
    for s in SITES:
        tot_rows += td(SITE_LABEL[s], hv_sum(site=s), fr_sum(site=s), ev_sum(site=s, ev=BUY), ev_sum(site=s, ev=("order_paid",)))
    tot_rows += td("합계", hv_sum(), fr_sum(), ev_sum(ev=BUY), ev_sum(ev=("order_paid",)))
    # 2) 일별 × 사이트 접속자(페이지뷰)
    day_rows = ""
    for d in all_days:
        per = [hv_sum(day=d, site=s) for s in SITES]
        day_rows += td(d, *per, sum(per), fr_sum(day=d), ev_sum(day=d, ev=BUY), ev_sum(day=d, ev=("order_paid",)), legacy_orders.get(d, 0))
    # 3) 접속 루트(src) × 사이트
    srcs = sorted({k[2] for k in hv} | {k[2] for k in free}, key=lambda s: -hv_sum(src=s))
    src_rows = "".join(
        td(sr, *[hv_sum(site=s, src=sr) for s in SITES], hv_sum(src=sr)) for sr in srcs
    )
    # 4) 구매 단계(사이트별 누적)
    steps = [
        ("페이지뷰", lambda s: hv_sum(site=s)),
        ("가입 폼이 보임", lambda s: ev_sum(site=s, ev=("view_form",))),
        ("입력 시작", lambda s: ev_sum(site=s, ev=("start",))),
        ("맛보기 카드", lambda s: ev_sum(site=s, ev=("taste",))),
        ("제출 클릭", lambda s: ev_sum(site=s, ev=("submit",))),
        ("무료 프로필 신청 성공", lambda s: fr_sum(site=s)),
        ("웹 결과 화면 표시", lambda s: ev_sum(site=s, ev=("res_ok",))),
        ("유료 안내가 보임", lambda s: ev_sum(site=s, ev=("res_up_view",))),
        ("연간 리포트 클릭", lambda s: ev_sum(site=s, ev=("res_up_paid",))),
        ("프리미엄 클릭", lambda s: ev_sum(site=s, ev=("res_up_premium",))),
        ("주문서 이동 직전(이메일 검증 후, 상품 구분 없음)", lambda s: ev_sum(site=s, ev=("buy_open",))),
        ("결제 완료 전체(실주문, 테스트 제외)", lambda s: ev_sum(site=s, ev=("order_paid",))),
        ("└ 연간 리포트", lambda s: ev_sum(site=s, ev=("order_paid_annual",))),
        ("└ 일생(프리미엄)", lambda s: ev_sum(site=s, ev=("order_paid_lifetime",))),
        ("└ 궁합", lambda s: ev_sum(site=s, ev=("order_paid_compat",))),
        ("└ 상품 구분 도입 전 결제", lambda s: ev_sum(site=s, ev=("order_paid",)) - sum(
            ev_sum(site=s, ev=(x,)) for x in ("order_paid_annual", "order_paid_lifetime", "order_paid_compat"))),
    ]
    step_rows = "".join(td(lbl, *[fn(s) for s in SITES], sum(fn(s) for s in SITES)) for lbl, fn in steps)
    # 5) 일별 구매 단계(사이트별, 활동 있는 날만)
    dfun_rows = ""
    for d in all_days:
        for s in SITES:
            v = [hv_sum(day=d, site=s), ev_sum(day=d, site=s, ev=("view_form",)), fr_sum(day=d, site=s),
                 ev_sum(day=d, site=s, ev=("res_up_view",)), ev_sum(day=d, site=s, ev=BUY), ev_sum(day=d, site=s, ev=("order_paid",))]
            if any(v):
                dfun_rows += td(d, SITE_LABEL[s], *v)
    # 5-a) 구매 클릭 × src(날짜·사이트·src·이벤트별). 내부 점검 태그(deploycheck 등)와 실제 유입을 구분하려는 표.
    BUY_ALL = BUY + ("compat_buy_open",)
    buy_src_rows = "".join(
        td(d, SITE_LABEL.get(s, s), sr, x, n)
        for (d, s, sr, x), n in sorted(evn.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2], kv[0][3]), reverse=True)
        if x in BUY_ALL
    )
    # 5-c) 히어로 v2 전/후 비교(일별) + 모바일/데스크톱. 배포 = 2026-11-21 KST 오전 (= UTC 11-20 밤, 이 날은 전/후 혼재).
    #      hero_v2 = 새 버전 페이지 로드 수(정확한 노출). _m 이벤트는 모바일(<=640px)분이고 데스크톱 = 전체 - 모바일(배포 이후만 유효).
    HERO_V2_DAY = "2026-11-20"

    def _pct(a, b):
        return f"{100 * a / b:.0f}%" if b else "–"

    h2_rows = ""
    for d in all_days:
        vf, st, sb = (ev_sum(day=d, ev=(x,)) for x in ("view_form", "start", "submit"))
        hv2 = ev_sum(day=d, ev=("hero_v2",))
        if not any((vf, st, sb, hv2)):
            continue
        ys, yh = ev_sum(day=d, ev=("yr_start",)), ev_sum(day=d, ev=("yr_show",))
        phase = "전" if d < HERO_V2_DAY else ("배포일(혼재)" if d == HERO_V2_DAY else "후")
        if d < HERO_V2_DAY:
            mob = ["–"] * 6
        else:
            vfm, stm = ev_sum(day=d, ev=("view_form_m",)), ev_sum(day=d, ev=("start_m",))
            mob = [vfm, stm, _pct(stm, vfm), vf - vfm, st - stm, _pct(st - stm, vf - vfm)]
        hu, hum, su = (ev_sum(day=d, ev=(x,)) for x in ("human", "human_m", "submit_u"))
        vfh, vfhm = ev_sum(day=d, ev=("view_form_h",)), ev_sum(day=d, ev=("view_form_h_m",))
        h2_rows += td(d, phase, hv2, vf, st, _pct(st, vf), sb, *mob, ys, yh, hu, hum, su,
                      vfh, vfhm, vfh - vfhm, _pct(st, vfh))
    # 5-b) 궁합 전용 흐름(사이트별 누적). 일반 사주 흐름과 같은 방문자에서 시작하므로 따로 페이지를 나누지 않고 한 블록으로 보여 준다.
    cp_steps = [
        ("연도 띠 입구: 결과 표시", lambda s: ev_sum(site=s, ev=("yr_show",))),
        ("연도 띠 입구 → 전체 프로필 클릭", lambda s: ev_sum(site=s, ev=("yr_form",))),
        ("연도 띠 입구 → 궁합 클릭", lambda s: ev_sum(site=s, ev=("yr_compat",))),
        ("궁합 칸이 보임", lambda s: ev_sum(site=s, ev=("compat_view",))),
        ("무료 미리보기 클릭", lambda s: ev_sum(site=s, ev=("compat_preview",))),
        ("미리보기 카드 공유/저장", lambda s: ev_sum(site=s, ev=("compat_card_share",))),
        ("구매 시도(궁합 버튼)", lambda s: ev_sum(site=s, ev=("compat_buy_open",))),
        ("결제 완료(궁합)", lambda s: ev_sum(site=s, ev=("order_paid_compat",))),
        ("결제 완료(일반 사주)", lambda s: ev_sum(site=s, ev=("order_paid",)) - ev_sum(site=s, ev=("order_paid_compat",))),
    ]
    cp_rows = "".join(td(lbl, *[fn(s) for s in SITES], sum(fn(s) for s in SITES)) for lbl, fn in cp_steps)
    # 6) 공유 카드(원소 유형) 현황
    SH_ACT = ("card_dl", "card_copy", "card_mail", "card_share")
    sh_steps = [
        ("유형 카드 표시", lambda s: ev_sum(site=s, ev=("card_view",))),
        ("카드 저장", lambda s: ev_sum(site=s, ev=("card_dl",))),
        ("링크 복사", lambda s: ev_sum(site=s, ev=("card_copy",))),
        ("이메일로 보내기", lambda s: ev_sum(site=s, ev=("card_mail",))),
        ("공유 버튼(휴대폰)", lambda s: ev_sum(site=s, ev=("card_share",))),
        ("공유 행동 합계", lambda s: ev_sum(site=s, ev=SH_ACT)),
        ("공유 링크 열람(받은 사람)", lambda s: ev_sum(site=s, ev=("card_page",))),
        ("공유 링크로 메인 방문(src=share)", lambda s: hv_sum(site=s, src="share")),
    ]
    sh_rows = "".join(td(lbl, *[fn(s) for s in SITES], sum(fn(s) for s in SITES)) for lbl, fn in sh_steps)
    _cv = ev_sum(ev=("card_view",))
    sh_rate = (f"{100 * ev_sum(ev=SH_ACT) / _cv:.0f}%" if _cv else "–")
    sh_day_rows = ""
    for d in all_days:
        v = [ev_sum(day=d, ev=("card_view",)), ev_sum(day=d, ev=SH_ACT), ev_sum(day=d, ev=("card_page",)), hv_sum(day=d, src="share")]
        if any(v):
            sh_day_rows += td(d, *v)
    # 0) 전환 깔때기(전체 사이트 합산): 앞 단계 대비 비율과 이탈, 가장 많이 빠지는 단계를 강조.
    fun_steps = [
        ("페이지뷰", hv_sum()),
        ("가입 폼이 보임", ev_sum(ev=("view_form",))),
        ("입력 시작", ev_sum(ev=("start",))),
        ("제출 클릭", ev_sum(ev=("submit",))),
        ("유료 안내가 보임", ev_sum(ev=("res_up_view",))),
        ("연간·프리미엄 클릭", ev_sum(ev=("res_up_paid", "res_up_premium"))),
        ("결제 완료", ev_sum(ev=("order_paid",))),
    ]
    _worst, _worst_i = 101.0, -1
    for _i in range(1, len(fun_steps)):
        _prev = fun_steps[_i - 1][1]
        if _prev >= 5:  # 표본이 너무 작은 단계는 병목 판정에서 제외
            _r = 100.0 * fun_steps[_i][1] / _prev
            if _r < _worst:
                _worst, _worst_i = _r, _i
    _top = max(fun_steps[0][1], 1)
    fun_rows = ""
    for _i, (_lbl, _n) in enumerate(fun_steps):
        _prev = fun_steps[_i - 1][1] if _i else None
        _rate = "" if _prev is None else (f"{100 * _n / _prev:.0f}%" if _prev and _n <= _prev else "–")
        _lost = "" if _prev is None else max(_prev - _n, 0)
        _w = min(100, 100 * _n / _top)
        _hot = ' style="background:#fde8e2"' if _i == _worst_i else ""
        _tag = " ← 병목" if _i == _worst_i else ""
        fun_rows += (f"<tr{_hot}><td>{e(_lbl)}{e(_tag)}</td><td>{_n}</td><td>{e(_rate)}</td><td>{e(_lost)}</td>"
                     f'<td style="width:38%"><div style="background:#c1442e;height:12px;width:{_w:.1f}%;min-width:2px;border-radius:6px"></div></td></tr>')
    # 0-b) 비정상 세션 의심 표시(집계는 바꾸지 않음): 하루·한 사이트에서 서로 다른 seo-/cta- src가 각 1건씩 6개 이상이면
    #      한 세션이 가이드를 연달아 따라간(크롤러·자동 도구) 패턴일 수 있다. 쿠키·IP를 저장하지 않으므로 추정치다.
    sus_rows = ""
    sus_total = 0
    for d in all_days:
        for s_ in SITES:
            ones = [k[2] for k, n in hv.items() if k[0] == d and k[1] == s_ and n == 1 and k[2].startswith(("seo-", "cta-"))]
            if len(ones) >= 6:
                sus_total += len(ones)
                sus_rows += td(d, SITE_LABEL[s_], hv_sum(day=d, site=s_), len(ones), hv_sum(day=d, site=s_) - len(ones))
    ts = fr_sum(); tv = hv_sum(); to = ev_sum(ev=("order_paid",)) + sum(legacy_orders.values())
    # 0-c) 핵심 3지표(주간 보고 기준): 방문(봇 제외) · 무료 프로필 · 유료 안내를 본 사람. 최근 7일 vs 그 앞 7일(UTC).
    import datetime as _dt
    _today = _dt.datetime.utcnow().date()
    _d7 = (_today - _dt.timedelta(days=6)).isoformat()      # 최근 7일 = 오늘 포함 7일
    _d14 = (_today - _dt.timedelta(days=13)).isoformat()

    def _win(fn, lo, hi):
        return sum(fn(d) for d in all_days if lo <= d <= hi)

    _hi = _today.isoformat()
    _prev_hi = (_today - _dt.timedelta(days=7)).isoformat()
    core = [
        ("방문(페이지뷰, 봇 제외)", lambda d: hv_sum(day=d)),
        ("무료 프로필", lambda d: fr_sum(day=d)),
        ("유료 안내를 본 사람", lambda d: ev_sum(day=d, ev=("res_up_view",))),
    ]
    core_rows = ""
    for _lbl, _fn in core:
        _a, _b = _win(_fn, _d7, _hi), _win(_fn, _d14, _prev_hi)
        core_rows += td(_lbl, _a, _b, f"{_a - _b:+d}", sum(_fn(d) for d in all_days))
    _pv_seen = ev_sum(ev=("res_up_view",))
    _paid_note = (f"가격·구매 판단은 유료 안내를 본 사람이 30명 이상일 때 합니다. 지금 {_pv_seen}/30명"
                  + (" (기준 충족)" if _pv_seen >= 30 else " → 판단 보류"))

    # 0-d) 친구 초대 퍼널(사이트별 누적). 초대 이벤트는 src='inv'로 기록되고, 초대 경유 방문은 src가 -inv로 끝나거나 inv-로 시작.
    def _is_inv(sr):
        return sr == "inv" or sr.endswith("-inv") or sr.startswith("inv-")

    def inv_visits(site=None):
        return sum(n for (d, s, sr), n in hv.items() if _is_inv(sr) and (site is None or s == site))

    # 집계 시작일: 2027-01-01 이전·당일은 운영자 기능 점검(테스트 헤더 도입 전)이 섞여 있어 제외한다. 이벤트는 날짜(UTC) 단위로만 저장된다.
    INV_FROM = "2027-01-02"

    def inv_ev(site=None, ev=()):
        return sum(n for (d, s, _src, x), n in evn.items() if x in ev and d >= INV_FROM and (site is None or s == site))

    def inv_visits_from(site=None):
        return sum(n for (d, s, sr), n in hv.items() if _is_inv(sr) and d >= INV_FROM and (site is None or s == site))

    inv_steps = [
        ("초대 경유 방문(src=…-inv / inv-…)", lambda s: inv_visits_from(s)),
        ("초대 박스가 결과 화면에서 보임(노출)", lambda s: inv_ev(site=s, ev=("inv_box_view",))),
        ("초대 링크 생성", lambda s: inv_ev(site=s, ev=("invite_create",))),
        ("'Threads에 공유' 버튼 클릭", lambda s: inv_ev(site=s, ev=("inv_share_threads",))),
        ("친구가 초대 링크를 열었음(브라우저에서 열림)", lambda s: inv_ev(site=s, ev=("invite_open",))),
        ("친구가 결과 제출", lambda s: inv_ev(site=s, ev=("invite_match",))),
        ("친구 화면의 '무료 프로필' 버튼으로 도착(src=inv-profile)", lambda s: sum(
            n for (d, s2, sr), n in hv.items() if sr == "inv-profile" and d >= INV_FROM and s2 == s)),
        ("친구가 다시 초대(체인)", lambda s: inv_ev(site=s, ev=("invite_chain",))),
    ]
    inv_rows = "".join(td(lbl, *[fn(s) for s in SITES], sum(fn(s) for s in SITES)) for lbl, fn in inv_steps)
    _ic, _im = inv_ev(ev=("invite_create",)), inv_ev(ev=("invite_match",))
    _inv_note = (f"{INV_FROM}부터 집계(그 전은 운영자 점검이 섞여 제외). 성공 기준(4주): 초대 생성 5건 이상, 친구 제출 3건 이상. "
                 f"지금 생성 {_ic}/5, 제출 {_im}/3. 초대 생성이 5건 미만이면 제출 수로 기능을 판정하지 않습니다. "
                 "제출이 0건이면 전달·문구를 점검하고, 2/14 평가에서 정리합니다.")

    # --- 정리된 대시보드용 표들 (판단에 쓰는 것만) ---
    def _chan(sr):
        s = str(sr)
        if s.startswith("th-"): return "Threads (th-)"
        if s.startswith("yt-"): return "YouTube (yt-)"
        if s.startswith(("tt-", "iab-tiktok")): return "TikTok"
        if s.startswith(("ig-", "iab-instagram")): return "Instagram"
        if s.startswith("pin-"): return "Pinterest (pin-)"
        if s.startswith("seo-"): return "검색 가이드 (seo-)"
        if s.startswith(("cta-", "ctatop-")): return "가이드 안 CTA (cta-)"
        if s.startswith("ref-"): return "다른 사이트 (ref-)"
        if s == "share": return "공유 카드 (share)"
        if s == "inv" or s.startswith("inv-"): return "친구 초대 링크 (inv)"
        if s in ("none", ""): return "출처 없음 (직접·검색 등)"
        return "기타"

    chan_pv, chan_free = {}, {}
    for (_d, _s, _sr), _n in hv.items():
        _c = _chan(_sr); chan_pv[(_c, _s)] = chan_pv.get((_c, _s), 0) + _n
    for (_d, _l, _sr), _n in free.items():
        _c = _chan(_sr); chan_free[_c] = chan_free.get(_c, 0) + _n
    _chans = sorted({k[0] for k in chan_pv} | set(chan_free),
                    key=lambda c: -sum(chan_pv.get((c, s), 0) for s in SITES))
    chan_rows = "".join(
        td(c, *[chan_pv.get((c, s), 0) for s in SITES], sum(chan_pv.get((c, s), 0) for s in SITES), chan_free.get(c, 0))
        for c in _chans)
    top_src_rows = "".join(td(sr, hv_sum(src=sr), sum(n for (d, l, s2), n in free.items() if s2 == sr)) for sr in srcs[:12])

    day_rows2 = ""
    for d in all_days:
        per = [hv_sum(day=d, site=s) for s in SITES]
        day_rows2 += td(d, *per, sum(per), fr_sum(day=d), ev_sum(day=d, ev=("order_paid",)) + legacy_orders.get(d, 0))
    day_tot = td("합계", *[hv_sum(site=s) for s in SITES], hv_sum(), fr_sum(), ev_sum(ev=("order_paid",)) + sum(legacy_orders.values()))

    dev_rows = ""
    _dv = [0, 0, 0, 0, 0]
    for d in all_days:
        if d < HERO_V2_DAY:
            continue
        vf, st, sb = (ev_sum(day=d, ev=(x,)) for x in ("view_form", "start", "submit"))
        vfm, stm = ev_sum(day=d, ev=("view_form_m",)), ev_sum(day=d, ev=("start_m",))
        if not (vf or st or sb):
            continue
        _dv = [_dv[0] + vfm, _dv[1] + stm, _dv[2] + vf - vfm, _dv[3] + st - stm, _dv[4] + sb]
        dev_rows += td(d, vfm, stm, _pct(stm, vfm), vf - vfm, st - stm, _pct(st - stm, vf - vfm), sb)
    dev_tot = td("합계", _dv[0], _dv[1], _pct(_dv[1], _dv[0]), _dv[2], _dv[3], _pct(_dv[3], _dv[2]), _dv[4])

    _keep_steps = {"페이지뷰", "가입 폼이 보임", "입력 시작", "제출 클릭", "무료 프로필 신청 성공", "웹 결과 화면 표시",
                   "유료 안내가 보임", "연간 리포트 클릭", "프리미엄 클릭", "결제 완료 전체(실주문, 테스트 제외)"}
    if ev_sum(ev=("order_paid",)) > 0:   # 첫 결제가 생기면 상품별 내역을 같이 보여 준다(그 전에는 전부 0이라 숨김)
        _keep_steps |= {"└ 연간 리포트", "└ 일생(프리미엄)", "└ 궁합", "└ 상품 구분 도입 전 결제"}
    step_rows2 = "".join(td(lbl, *[fn(s) for s in SITES], sum(fn(s) for s in SITES)) for lbl, fn in steps if lbl in _keep_steps)
    page = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>Palja Stats</title><style>
body{{font:15px/1.5 system-ui,sans-serif;max-width:900px;margin:24px auto;padding:0 16px;color:#2a2420;background:#f6efe2}}
h1{{font-size:20px}} h2{{font-size:16px;margin-top:28px}} table{{border-collapse:collapse;width:100%}}
th,td{{text-align:right;padding:6px 8px;border-bottom:1px solid #d9cfbd}} th:first-child,td:first-child{{text-align:left}}
.k{{display:flex;gap:12px;flex-wrap:wrap}} .k div{{background:#fff8ea;border:1px solid #d9cfbd;border-radius:10px;padding:10px 14px;min-width:120px}}
.k b{{font-size:24px;display:block}} small{{color:#7a6f60}} .w{{overflow-x:auto}}</style></head><body>
<h1>Palja 통계 · 최근 {days}일 (UTC)</h1>
<h2 style="margin-top:8px">핵심 3지표 <small>(주간 보고 기준 · 최근 7일 vs 그 앞 7일)</small></h2><div class="w"><table>{th("지표","최근 7일","그 앞 7일","변화",f"표시 기간 {days}일 합계")}{core_rows}</table></div>
<p><small>{e(_paid_note)}</small></p>
<h2>친구 초대 퍼널 · 사이트별(누적)</h2><div class="w"><table>{th("단계","DE","EN","FR","ES","합계")}{inv_rows}</table></div>
<p><small>{e(_inv_note)}</small></p>
<div class="k"><div><b>{tv}</b>페이지뷰</div><div><b>{ts}</b>무료 프로필</div><div><b>{to}</b>주문(전체, 기존 포함)</div><div><b>{_cv}</b>유형 카드 표시</div><div><b>{sh_rate}</b>카드 공유율</div></div>
<h2>전환 깔때기 · 전체 사이트 합산 <small>(앞 단계 대비 %, 이탈 = 앞 단계에서 빠진 수, 표본 5 미만 단계는 병목 판정 제외. 모두 같은 이벤트 기록 기준)</small></h2><div class="w"><table>{th("단계","수","앞 단계 대비","이탈","")}{fun_rows}</table></div>
<p><small>참고: 무료 프로필 신청 {ts}건은 신청 DB 기준이라 위 이벤트 집계와 기간·기준이 달라 깔때기에 넣지 않았어요(이벤트 기록이 시작되기 전의 신청이 포함될 수 있음).</small></p>
<h2>기기별 입력 시작률 <small>(모바일 = 화면 폭 640px 이하. 시작률 = 입력 시작 ÷ 폼 보임. 데스크톱 폼 노출에는 사람이 아닌 접속이 섞여 있을 수 있음)</small></h2><div class="w"><table>{th("날짜","모바일 폼","모바일 시작","모바일 시작률","데스크톱 폼","데스크톱 시작","데스크톱 시작률","제출")}{dev_rows or '<tr><td colspan=8>–</td></tr>'}{dev_tot if dev_rows else ''}</table></div>
<h2>어디서 왔나 · 유입 채널 × 사이트 <small>(페이지뷰, 마지막 칸은 그 채널에서 온 무료 프로필)</small></h2><div class="w"><table>{th("채널","DE","EN","FR","ES","합계","무료 프로필")}{chan_rows or '<tr><td colspan=7>–</td></tr>'}</table></div>
<details><summary><small>상위 유입 src 12개</small></summary><div class="w"><table>{th("src","페이지뷰","무료 프로필")}{top_src_rows or '<tr><td colspan=3>–</td></tr>'}</table></div></details>
<h2>일별 · 사이트별 페이지뷰 <small>(결제 = 실결제 + 기존 처리 건수)</small></h2><div class="w"><table>{th("날짜","DE","EN","FR","ES","합계","무료 프로필","결제")}{day_rows2 or '<tr><td colspan=8>–</td></tr>'}{day_tot}</table></div>
<h2>사이트별 단계 진행 (누적)</h2><div class="w"><table>{th("단계","DE","EN","FR","ES","합계")}{step_rows2}</table></div>
<h2>궁합 흐름 (누적)</h2><div class="w"><table>{th("단계","DE","EN","FR","ES","합계")}{cp_rows}</table></div>
<h2>공유 카드 (누적)</h2><div class="w"><table>{th("단계","DE","EN","FR","ES","합계")}{sh_rows}</table></div>
<p><small>페이지뷰 = JS 비콘 집계(봇 제외). 쿠키·IP를 저장하지 않아 순방문자 수는 없습니다. 날짜는 UTC(한국 시간보다 9시간 늦음).
사이트 구분은 도메인(palja.fr/palja.es/palja.one)과 /en 경로 기준이고, 배포 이전 기록은 DE로 표시될 수 있습니다. EN은 palja.de/en과 palja.one 합산. 무료 프로필은 신청 언어 기준.
내부 점검 제외: src가 test-/deploycheck/qa-로 시작하는 방문·이벤트·가입은 모두 뺐습니다(방문 {test_pv}건). 운영자는 확인용 링크에 ?src=test-… 를 붙이고, 초대 이벤트는 X-Palja-Test 헤더가 있으면 기록하지 않습니다. 이미 섞인 과거 점검분은 분리할 수 없습니다.
비정상 세션 의심(서로 다른 seo-/cta- 경로를 하루에 한 사이트에서 6개 이상 연달아 연 경우, 추정): {sus_total}건. 집계 숫자는 바꾸지 않았습니다.
카드 공유율 = (저장+링크 복사+이메일+공유 버튼) ÷ 유형 카드 표시이고, 한 사람이 여러 번 누르면 중복 집계됩니다.</small></p></body></html>"""
    return Response(page, 200, {"Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store", "X-Robots-Tag": "noindex, nofollow"})


# Paddle 상품 가격(price) ID -> 우리 시스템의 리포트 등급(tier) 매핑.
# 샌드박스/라이브 가격 ID가 서로 다르므로(같은 상품이라도 환경마다 pri_...
# ID가 별개로 발급됨), 하드코딩 대신 전부 환경변수로 주입한다. 이렇게 하면
# 샌드박스<->라이브 전환이 코드 수정/재배포 없이 Render 환경변수만 바꾸면
# 끝난다 (2026-09-28: 라이브 카탈로그 3개 생성 완료, 아래 기본값은 지금까지
# 써온 샌드박스 ID — 아직 Paddle 라이브 계정 KYC/도메인 승인 전이라 Render는
# 계속 샌드박스 값으로 두고, 승인 나면 이 세 환경변수를 라이브 ID로 교체할 것).
#   PADDLE_PRICE_ID_PAID          -> Palja Jahresreport (Paid), EUR 9.90
#   PADDLE_PRICE_ID_PREMIUM       -> Palja Lebenskarte (Premium), EUR 24.90
#   COMPATIBILITY_PADDLE_PRICE_ID -> Palja Kompatibilitäts-Check, EUR 9.90
PADDLE_PRICE_TIER_MAP = {}

_paid_price_id = os.environ.get("PADDLE_PRICE_ID_PAID", "pri_01m3f98f0s27hjx0xy4bc9em4d")
if _paid_price_id:
    PADDLE_PRICE_TIER_MAP[_paid_price_id] = "paid"

_premium_price_id = os.environ.get("PADDLE_PRICE_ID_PREMIUM", "pri_01m3f9bjxx7sgpr1wvm5g8k61r")
if _premium_price_id:
    PADDLE_PRICE_TIER_MAP[_premium_price_id] = "premium"

# 궁합(Kompatibilität) 상품은 처음부터 환경변수로만 주입해왔다 (값이 없으면
# 이 티어는 그냥 비활성 상태로 남는다).
_compatibility_price_id = os.environ.get("COMPATIBILITY_PADDLE_PRICE_ID")
if _compatibility_price_id:
    PADDLE_PRICE_TIER_MAP[_compatibility_price_id] = "compatibility"

# Paddle은 우리 서버의 응답이 늦으면(리포트 생성에 수십 초가 걸림) 같은
# transaction.completed 이벤트를 여러 번 재전송한다. 트랜잭션 ID(data.id)
# 기준으로 "이미 처리 완료된" 결제를 기록해두고, 재전송이 들어오면 리포트를
# 다시 생성/발송하지 않고 조용히 200으로 응답한다.
# (참고: 처리 도중 실패하면 목록에서 제거해서 다음 재시도가 정상적으로
#  다시 시도될 수 있게 한다. orders_store가 DATABASE_URL 설정 여부에 따라
#  메모리 또는 영구 DB에 저장한다 — 자세한 내용은 orders_store.py 참고.)
_PADDLE_PROVIDER = "paddle"


def _fulfill_report_order(tier, custom_data, email):
    """결제 완료 후 리포트 생성+발송 공통 로직 (Paddle/Digistore24 웹훅이 공유).

    성공하면 (response_dict, 200)을 돌려준다. 실패하면 CalcError 또는
    report_pipeline.PipelineError를 그대로 던진다 — 호출부(각 웹훅)가 이걸
    잡아서 멱등성 마킹을 롤백하고 (.status에 맞는 코드로) 응답을 만든다.
    """
    from report_pipeline import (
        PipelineError,
        run_compatibility_signup,
        run_paid_signup,
        run_premium_signup,
    )

    if tier == "compatibility":
        # 궁합 리포트는 사람 두 명의 생년월일시가 필요하다 (본인 + 상대방).
        # customData 필드명은 랜딩페이지 폼과 맞춰서 _a/_b 접미사로 구분한다.
        # 출생지는 선택(2026-11-18): 비어 있으면 언어별 기본 도시로 대신한다(무료 프로필/미리보기와 동일 규칙).
        # 출생 시각이 있는데 도시가 없는 경우는 프런트가 막지만, 결제 후 실패하지 않도록 같은 기본 도시를 쓴다.
        required = ("birth_date_a", "birth_date_b")
        missing = [k for k in required if not custom_data.get(k)]
        if missing:
            raise PipelineError(
                f"Kompatibilität benötigt Geburtsdaten für beide Personen (fehlt: {', '.join(missing)})",
                400,
            )
        _compat_default_city = {"de": "Berlin", "fr": "Paris", "es": "Madrid", "en": "London"}.get(
            str(custom_data.get("lang") or "de").lower(), "Berlin")
        custom_data = dict(custom_data)
        for _suf in ("a", "b"):
            if not str(custom_data.get("birth_city_" + _suf) or "").strip():
                custom_data["birth_city_" + _suf] = _compat_default_city

        payload_a = {
            "name": custom_data.get("name_a"),
            "birth_date": custom_data.get("birth_date_a"),
            "birth_time": custom_data.get("birth_time_a"),
            "birth_city": custom_data.get("birth_city_a"),
            "lang": custom_data.get("lang"),
        }
        payload_b = {
            "name": custom_data.get("name_b"),
            "birth_date": custom_data.get("birth_date_b"),
            "birth_time": custom_data.get("birth_time_b"),
            "birth_city": custom_data.get("birth_city_b"),
            "lang": custom_data.get("lang"),
        }

        calc_result_a = run_calculation(payload_a)
        calc_result_b = run_calculation(payload_b)

        compat_payload = dict(custom_data)
        compat_payload["email"] = email

        run_compatibility_signup(
            payload=compat_payload, calc_result_a=calc_result_a, calc_result_b=calc_result_b
        )
        return {"ok": True, "message": "Kompatibilitätsreport를 생성해서 이메일로 발송했습니다."}, 200

    payload = dict(custom_data)
    payload["email"] = email
    payload["tier"] = tier
    # 출생지 없이 주문된 경우(출생 시각도 없을 때만 구매 창이 허용): 출생지는 사주 계산에 영향이 없으므로
    # 언어별 기본 도시로 대신한다(/profile과 동일 규칙, 2026-11-04). 시각이 있으면 기존대로 도시가 필요하다.
    # 안전망: 출생 시각이 있는데 도시가 비어 있어도(프런트가 막지만) 결제 후 생성이 실패하지 않게 기본 도시로 대신한다.
    if not str(payload.get("birth_city") or "").strip() and payload.get("longitude") is None:
        payload["birth_city"] = {"de": "Berlin", "fr": "Paris", "es": "Madrid", "en": "London"}.get(
            str(payload.get("lang") or "de").lower(), "Berlin")
    if tier == "paid":
        # Jahresreport 대상 연도 결정 규칙(2026-10-03 확정):
        # 7월~12월에 신청 -> 다음 해 운세 (예: 2026-07~2026-12 신청 -> 2027년)
        # 1월~6월에 신청 -> 같은 해 운세 (예: 2027-01~2027-06 신청 -> 2027년)
        # 이전에는 무조건 "올해+1"이어서, 예를 들어 2027년 1~12월 내내 아무도
        # 2027년 리포트를 받을 수 없고 전부 2028년으로 건너뛰는 문제가 있었음.
        _today = date.today()
        _default_monthly_year = _today.year + 1 if _today.month >= 7 else _today.year
        payload.setdefault("monthly_year", _default_monthly_year)
    elif tier == "premium" and not payload.get("gender"):
        raise PipelineError("premium 리포트에는 gender가 필요합니다.", 400)

    calc_result = run_calculation(payload)

    if tier == "paid":
        run_paid_signup(payload=payload, calc_result=calc_result)
    else:
        run_premium_signup(payload=payload, calc_result=calc_result)

    return {"ok": True, "message": f"{tier} 리포트를 생성해서 이메일로 발송했습니다."}, 200


# --- 비동기 리포트 생성 (2026-10-09) -------------------------------------
# Sonnet 리포트는 생성에 200~250초가 걸려 gunicorn 타임아웃(300초)과 결제사의
# IPN 응답 대기 시간을 넘길 위험이 있다. 그래서 검증/중복 체크까지만 요청 안에서
# 처리하고, 즉시 "OK"를 돌려준 뒤 리포트 생성·발송은 백그라운드 스레드에서 한다.
# 실패하면 주문 표시를 되돌리고(unmark) 운영자에게 알림 메일을 보낸다.
# 알려진 한계: 생성 도중 서버가 재시작되면 해당 주문은 유실될 수 있다(스레드 소멸).
FULFILL_ASYNC = os.environ.get("FULFILL_ASYNC", "1") != "0"
FULFILL_MAX_ATTEMPTS = 2
FULFILL_RETRY_DELAY_SECONDS = 20
OWNER_ALERT_EMAIL = os.environ.get("CONTACT_TO_EMAIL", "dionnie373@gmail.com")


def _alert_owner(subject, body_text):
    try:
        import html as _h
        from report_pipeline import send_email
        send_email(to_email=OWNER_ALERT_EMAIL, subject=subject[:150],
                   html_body=f"<pre style='white-space:pre-wrap'>{_h.escape(body_text)}</pre>")
    except Exception as e:  # 알림 실패가 처리 흐름을 깨면 안 된다
        app.logger.error("[alert] owner alert failed: %s", type(e).__name__)


def _fulfill_with_retry(provider, order_id, token, tier, custom_data, email):
    """_fulfill_report_order를 재시도와 함께 실행. 성공 시 True.

    SystemExit(gunicorn 워커 타임아웃) 같은 BaseException이 나도 finally에서 반드시
    주문 표시를 되돌린다(고객은 못 받았는데 "처리 완료"로 남는 사고 방지).
    """
    from report_pipeline import PipelineError
    last_err = None
    success = False
    try:
        for attempt in range(1, FULFILL_MAX_ATTEMPTS + 1):
            try:
                _fulfill_report_order(tier, custom_data, email)
                success = True
                break
            except CalcError as e:  # 입력 문제는 재시도해도 같다
                last_err = e
                break
            except PipelineError as e:
                last_err = e
                if e.status < 500 or attempt == FULFILL_MAX_ATTEMPTS:
                    break
            except Exception as e:
                last_err = e
                if attempt == FULFILL_MAX_ATTEMPTS:
                    break
            time.sleep(FULFILL_RETRY_DELAY_SECONDS)
    finally:
        if success:
            if token:
                orders_store.delete_pending_order(token)
        else:
            if order_id:
                orders_store.unmark_processed(provider, order_id)
            app.logger.error("[fulfill 실패] provider=%s order=%s tier=%s err=%r", provider, order_id, tier, last_err)
            _alert_owner(
                f"[Palja] 리포트 생성 실패 - {provider} {order_id}",
                f"provider: {provider}\norder_id: {order_id}\ntier: {tier}\n고객 이메일: {email}\n"
                f"오류: {type(last_err).__name__}: {last_err}\n\n"
                "결제는 완료됐지만 리포트가 발송되지 않았습니다. 고객에게 직접 안내하거나 재생성이 필요합니다. "
                "(주문 데이터는 pending 토큰으로 남아 있습니다.)",
            )
    return success


def _start_fulfillment(provider, order_id, token, tier, custom_data, email):
    """비동기면 스레드로 시작하고 (OK응답용 dict, 200), 동기 모드면 기존 방식대로 실행."""
    if token:
        # 서버가 생성 도중 재시작돼도 recover_stalled_orders가 이 주문을 찾을 수 있게 접수 기록을 남긴다.
        try:
            prev = (orders_store.get_pending_order(token) or {}).get("claim") or {}
            orders_store.claim_pending_order(token, {
                "provider": provider, "order_id": order_id, "tier": tier, "email": email,
                "started_at": time.time(), "recoveries": int(prev.get("recoveries", 0)),
            })
        except Exception as e:
            app.logger.error("[claim] 접수 기록 실패: %s", type(e).__name__)
    if not FULFILL_ASYNC:
        ok = _fulfill_with_retry(provider, order_id, token, tier, custom_data, email)
        if ok:
            return {"ok": True, "message": f"{tier} 리포트를 생성해서 이메일로 발송했습니다."}, 200
        return {"ok": False, "error": "report generation failed"}, 502
    t = threading.Thread(
        target=_fulfill_with_retry,
        args=(provider, order_id, token, tier, custom_data, email),
        daemon=True,
        name=f"fulfill-{provider}-{order_id}",
    )
    t.start()
    return {"ok": True, "accepted": True, "message": "주문을 접수했습니다. 리포트는 곧 이메일로 발송됩니다."}, 200


RECOVERY_STALE_SECONDS = 12 * 60   # 생성 최대 소요(재시도 포함 약 10분)보다 길게
RECOVERY_INTERVAL_SECONDS = 5 * 60
RECOVERY_MAX_RECOVERIES = 2


def recover_stalled_orders():
    """접수 후 RECOVERY_STALE_SECONDS가 지나도 끝나지 않은(보류 주문이 아직 남은) 주문을 다시 시작한다.

    배포/재시작으로 생성 스레드가 죽은 경우를 복구한다. 최대 RECOVERY_MAX_RECOVERIES번만 재시도하고,
    그 뒤에는 운영자에게 알리고 멈춘다. 반환값: 이번에 다시 시작한 주문 수."""
    started = 0
    for item in orders_store.list_stalled_claims(RECOVERY_STALE_SECONDS):
        claim, token = item["claim"], item["token"]
        provider, order_id = claim.get("provider"), claim.get("order_id")
        tier, email = claim.get("tier"), claim.get("email")
        n = int(claim.get("recoveries", 0))
        if n >= RECOVERY_MAX_RECOVERIES:
            if orders_store.cas_claim(token, claim["started_at"], {**claim, "started_at": time.time() + 10**9}):
                _alert_owner(
                    f"[Palja] 자동 복구 포기 - {provider} {order_id}",
                    f"order_id: {order_id}\ntier: {tier}\n고객 이메일: {email}\n"
                    f"자동 복구를 {n}번 시도했지만 리포트가 발송되지 않았습니다. 수동 확인이 필요합니다.",
                )
            continue
        new_claim = {**claim, "started_at": time.time(), "recoveries": n + 1}
        if not orders_store.cas_claim(token, claim["started_at"], new_claim):
            continue  # 다른 워커가 먼저 가져감
        if order_id:
            orders_store.try_mark_processed(provider, order_id)
        _alert_owner(
            f"[Palja] 중단된 주문 자동 복구 시작 - {provider} {order_id}",
            f"order_id: {order_id}\ntier: {tier}\n고객 이메일: {email}\n복구 시도 {n + 1}/{RECOVERY_MAX_RECOVERIES}\n"
            "접수 후 12분이 지나도 완료되지 않아(서버 재시작 추정) 리포트 생성을 다시 시작합니다.",
        )
        t = threading.Thread(
            target=_fulfill_with_retry,
            args=(provider, order_id, token, tier, item["data"], email),
            daemon=True, name=f"recover-{provider}-{order_id}",
        )
        t.start()
        started += 1
    return started


_RECOVERY_THREAD_STARTED = False


def start_recovery_worker():
    """DB가 설정된 환경에서만 주기적 복구 스레드를 시작한다(메모리 모드는 재시작 시 어차피 초기화)."""
    global _RECOVERY_THREAD_STARTED
    if _RECOVERY_THREAD_STARTED or not orders_store._use_db():
        return False
    _RECOVERY_THREAD_STARTED = True

    def _loop():
        time.sleep(90)
        while True:
            try:
                recover_stalled_orders()
            except Exception as e:
                app.logger.error("[recovery] 실패: %s", type(e).__name__)
            time.sleep(RECOVERY_INTERVAL_SECONDS)

    threading.Thread(target=_loop, daemon=True, name="order-recovery").start()
    return True


start_recovery_worker()


PADDLE_SIGNATURE_MAX_AGE_SECONDS = 300  # 5분 — 이보다 오래된 서명은 재전송 공격으로 간주해 거부


def _verify_paddle_signature(raw_body: bytes, signature_header: str, secret: str, max_age_seconds: int = PADDLE_SIGNATURE_MAX_AGE_SECONDS) -> bool:
    """Paddle 웹훅 서명(Paddle-Signature 헤더)을 검증한다.

    헤더 형식: "ts=<유닉스시간>;h1=<HMAC-SHA256 hex>"
    서명 대상 문자열은 "{ts}:{raw_request_body}" 이고, 키는 Paddle이 발급한
    notification destination의 시크릿 키(pdl_ntfset_...)다.
    (참고: https://developer.paddle.com/webhooks/signature-verification)

    재생공격(replay attack) 방지(2026-10-04, 외부 코드 리뷰 지적 반영): 서명
    자체가 유효해도, ts가 현재 시각보다 max_age_seconds 넘게 오래됐으면
    거부한다. HMAC 서명은 ts까지 포함해서 계산되므로, 과거에 누군가 가로챈
    (raw_body, signature_header) 조합을 그대로 재전송해도 본문/서명이 똑같이
    유효하게 검증돼버리는 문제가 있었다 — ts 신선도 체크가 없으면 그 재전송도
    통과해서 똑같은 리포트가 다시 생성/발송될 수 있다(물론 order_id 멱등성
    체크가 또 막아주긴 하지만, 방어는 여러 겹일수록 좋다).
    """
    if not secret or not signature_header:
        return False

    parts = {}
    for chunk in signature_header.split(";"):
        if "=" in chunk:
            k, v = chunk.split("=", 1)
            parts[k.strip()] = v.strip()

    ts = parts.get("ts")
    h1 = parts.get("h1")
    if not ts or not h1:
        return False

    try:
        ts_int = int(ts)
    except ValueError:
        return False
    # 미래 시각으로 조작된 ts(시계 오차 여유는 60초만 허용)도, 너무 오래된
    # ts도 거부한다 — 둘 다 이 범위를 벗어나면 신선한 요청이 아니다.
    age = time.time() - ts_int
    if age > max_age_seconds or age < -60:
        return False

    signed_payload = f"{ts}:{raw_body.decode('utf-8')}"
    computed = hmac.new(
        secret.encode("utf-8"), signed_payload.encode("utf-8"), hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(computed, h1)


@app.route("/webhooks/paddle", methods=["POST"])
def paddle_webhook():
    """Paddle 결제 완료(transaction.completed) 웹훅.

    Paddle Checkout을 열 때 프론트엔드가 customData로 birth_date/birth_time/
    birth_city/email/name/(premium이면 gender)을 함께 보내면, 결제가 끝난 뒤
    Paddle이 이 엔드포인트를 호출한다. 여기서는:
      1) Paddle-Signature 헤더로 진짜 Paddle이 보낸 요청인지 검증
      2) 어떤 가격(price)이 결제됐는지로 paid/premium 등급을 판별
      3) customData에 담아온 생년월일시 정보로 사주를 계산해서 리포트 발송
    """
    raw_body = request.get_data()
    secret = os.environ.get("PADDLE_WEBHOOK_SECRET")
    signature = request.headers.get("Paddle-Signature", "")

    if not _verify_paddle_signature(raw_body, signature, secret):
        return jsonify({"ok": False, "error": "서명 검증 실패"}), 401

    try:
        event = request.get_json(force=True, silent=False) or {}
    except Exception:
        return jsonify({"ok": False, "error": "잘못된 JSON 형식입니다."}), 400

    event_type = event.get("event_type")
    if event_type != "transaction.completed":
        # 우리가 구독하지 않은 이벤트가 오더라도 200으로 조용히 무시한다
        # (Paddle은 2xx가 아니면 재시도하므로, 관심 없는 이벤트도 200을 줘야 한다).
        return jsonify({"ok": True, "ignored": event_type})

    data = event.get("data") or {}
    custom_data = data.get("custom_data") or {}

    transaction_id = data.get("id")
    if transaction_id:
        if not orders_store.try_mark_processed(_PADDLE_PROVIDER, transaction_id):
            return jsonify({"ok": True, "duplicate": True, "message": "이미 처리된 트랜잭션입니다."})

    items = data.get("items") or []
    price_id = None
    if items:
        price_id = ((items[0] or {}).get("price") or {}).get("id")

    tier = PADDLE_PRICE_TIER_MAP.get(price_id)
    if not tier:
        if transaction_id:
            orders_store.unmark_processed(_PADDLE_PROVIDER, transaction_id)
        return jsonify({"ok": False, "error": f"등록되지 않은 price_id: {price_id}"}), 400

    def _unmark_transaction():
        # 처리에 실패하면 목록에서 빼서, Paddle이 재시도할 때 다시 시도할 수 있게 한다.
        if transaction_id:
            orders_store.unmark_processed(_PADDLE_PROVIDER, transaction_id)

    email = (
        custom_data.get("email")
        or (data.get("customer") or {}).get("email")
        or ""
    ).strip()
    if not email or "@" not in email:
        _unmark_transaction()
        return jsonify({"ok": False, "error": "customData에 유효한 email이 없습니다."}), 400

    # 디지털 콘텐츠 청약철회권 조기 소멸(§ 356 Abs. 5 BGB)에 필요한 동의는
    # 프론트엔드 체크박스에서 이미 강제하지만, 체크아웃을 우회해서 직접 호출하는
    # 경우를 막기 위해 서버에서도 다시 한번 확인한다.
    if not custom_data.get("withdrawal_consent"):
        _unmark_transaction()
        return jsonify({"ok": False, "error": "Zustimmung zum Widerrufsverzicht (withdrawal_consent) fehlt."}), 400

    from report_pipeline import PipelineError

    try:
        response_dict, status = _fulfill_report_order(tier, custom_data, email)
    except (CalcError, PipelineError) as e:
        _unmark_transaction()
        return jsonify({"ok": False, "error": str(e)}), e.status
    except Exception:
        _unmark_transaction()
        raise

    return jsonify(response_dict), status


# --- Digistore24 연동 (2026-10-03 시작, 테스트 중) ---------------------------
# Paddle이 "업종 승인 거부"로 라이브 전환이 막혀서, 대안으로 Digistore24를
# 검토 중이다 (독일 코칭/에소테릭 셀러들이 전통적으로 많이 쓰는 플랫폼이고,
# 금지 상품 목록에 점성술/운세 관련 조항이 없음을 확인함). Paddle과 달리
# Digistore24는 자체 호스팅 주문서(checkout-ds24.com)로 리다이렉트하는
# 방식이라 프론트엔드 체크아웃 흐름이 근본적으로 다르다 — 생년월일시 등은
# "custom" GET 파라미터 하나에 JSON으로 인코딩해서 주문서 링크에 실어 보내고,
# 결제가 끝나면 그 custom 값이 IPN(웹훅) POST에 그대로 되돌아온다.
#
# 세 상품 모두 2026-10-03에 Digistore24 승인 요청을 제출했고(승인 대기중),
# 승인이 날 때까지는 테스트 결제(Test Pay)만 가능하다 — 값이 없는 tier는
# 그냥 비활성 상태로 남는다 (Paddle의 궁합 애드온과 같은 패턴).
#   DIGISTORE24_PRODUCT_ID_PAID          -> Palja Jahresreport, EUR 9.90 (상품ID 740708, 승인됨)
#   DIGISTORE24_PRODUCT_ID_PREMIUM       -> Palja Lebenskarte, EUR 24.90 (상품ID 740939, 승인됨)
#   DIGISTORE24_PRODUCT_ID_COMPATIBILITY -> Kompatibilitäts-Check, EUR 9.90 (상품ID 740941, 승인됨)
DIGISTORE24_PRODUCT_TIER_MAP = {}

_ds24_paid_id = os.environ.get("DIGISTORE24_PRODUCT_ID_PAID", "740708")
if _ds24_paid_id:
    DIGISTORE24_PRODUCT_TIER_MAP[_ds24_paid_id] = "paid"

_ds24_premium_id = os.environ.get("DIGISTORE24_PRODUCT_ID_PREMIUM", "740939")
if _ds24_premium_id:
    DIGISTORE24_PRODUCT_TIER_MAP[_ds24_premium_id] = "premium"

_ds24_compat_id = os.environ.get("DIGISTORE24_PRODUCT_ID_COMPATIBILITY", "740941")
if _ds24_compat_id:
    DIGISTORE24_PRODUCT_TIER_MAP[_ds24_compat_id] = "compatibility"

# 프랑스어 사이트(palja.fr)용 Digistore24 상품 (2026-10-10 생성, 아직 승인 요청 전).
# 독일어 상품을 복제해 언어/판매·감사 페이지만 바꾼 것 — 가격은 동일(EUR, 부가세 포함).
#   746476 -> Palja FR Rapport annuel (9,90 EUR)
#   746480 -> Palja FR Carte de vie Saju (24,90 EUR)
#   746481 -> Palja FR Test de compatibilite (9,90 EUR)
for _fr_id, _fr_tier in (
    (os.environ.get("DIGISTORE24_PRODUCT_ID_PAID_FR", "746476"), "paid"),
    (os.environ.get("DIGISTORE24_PRODUCT_ID_PREMIUM_FR", "746480"), "premium"),
    (os.environ.get("DIGISTORE24_PRODUCT_ID_COMPATIBILITY_FR", "746481"), "compatibility"),
):
    if _fr_id:
        DIGISTORE24_PRODUCT_TIER_MAP[_fr_id] = _fr_tier

# 스페인어 사이트용 Digistore24 상품(2026-10-12 생성, 승인 요청 전 상태):
#   746748 -> Palja ES Informe anual (9,90 EUR)
#   746751 -> Palja ES Mapa de vida Saju (24,90 EUR)
#   746753 -> Palja ES Test de compatibilidad (9,90 EUR)
# 환경변수로 덮어쓸 수 있다(언어는 주문 payload의 lang=es가 결정하므로 티어만 매핑).
#   DIGISTORE24_PRODUCT_ID_PAID_ES / _PREMIUM_ES / _COMPATIBILITY_ES
for _es_env, _es_default, _es_tier in (
    ("DIGISTORE24_PRODUCT_ID_PAID_ES", "746748", "paid"),
    ("DIGISTORE24_PRODUCT_ID_PREMIUM_ES", "746751", "premium"),
    ("DIGISTORE24_PRODUCT_ID_COMPATIBILITY_ES", "746753", "compatibility"),
):
    _es_id = os.environ.get(_es_env, _es_default).strip()
    if _es_id:
        DIGISTORE24_PRODUCT_TIER_MAP[_es_id] = _es_tier

# 영어 사이트용 Digistore24 상품(2026-10-29 생성, USD, 승인 요청 전):
#   756320 -> Palja EN Annual Report (USD 10.00)
#   756325 -> Palja EN Saju Life Map (USD 24.90)
#   756333 -> Palja EN Compatibility Check (USD 10.00)
for _en_env, _en_default, _en_tier in (
    ("DIGISTORE24_PRODUCT_ID_PAID_EN", "756320", "paid"),
    ("DIGISTORE24_PRODUCT_ID_PREMIUM_EN", "756325", "premium"),
    ("DIGISTORE24_PRODUCT_ID_COMPATIBILITY_EN", "756333", "compatibility"),
):
    _en_id = os.environ.get(_en_env, _en_default).strip()
    if _en_id:
        DIGISTORE24_PRODUCT_TIER_MAP[_en_id] = _en_tier

_DIGISTORE24_PROVIDER = "digistore24"

# 개인정보 노출 버그 수정(2026-10-03, 외부 코드 리뷰로 지적됨): 예전에는
# 생년월일/출생시간/출생지/이메일을 base64url로 "인코딩"만 해서 Digistore24
# 체크아웃 URL의 "custom" GET 파라미터에 그대로 실어 보냈다. base64는 암호화가
# 아니라서 그 값은 디코딩하면 그대로 읽히고, URL 파라미터라서 브라우저 히스토리/
# 리퍼러/서버 접근로그/Digistore24 쪽 로그 등에 남을 수 있었다 — 생년월일시+
# 출생지+이메일 조합은 민감한 개인정보라 이렇게 평문으로 떠돌면 안 된다.
#
# 수정: 이제 프론트엔드는 /orders/pending으로 주문 데이터를 먼저 POST하고,
# 서버가 무작위 토큰만 발급한다. Digistore24 URL에는 그 토큰만 실리고,
# 실제 개인정보는 orders_store에 결제 완료 전까지만 보관된다(DATABASE_URL
# 설정 여부에 따라 메모리 또는 영구 DB) — IPN이 토큰을 들고 돌아오면 그걸로
# 조회해서 쓴다.
#
# 한계(DATABASE_URL 미설정 시의 알고 하는 트레이드오프): 메모리 기반이면
# "주문 클릭 직후 ~ Digistore24 결제 완료 사이"에 서버가 재시작되면(배포/
# 크래시) 그 특정 주문 하나의 토큰만 사라져서 자동 처리가 실패한다 — 이
# 경우 Digistore24 쪽 구매 내역에는 이메일/상품 정보가 남아있으니 수동으로
# 처리 가능하다. DATABASE_URL을 설정하면 이 위험이 사라진다.
_PENDING_ORDER_TTL_SECONDS = 24 * 3600  # 24시간 넘게 결제 안 하면 장바구니 이탈로 보고 버림


@app.route("/orders/pending", methods=["POST", "OPTIONS"])
def create_pending_order():
    """Digistore24 체크아웃으로 넘어가기 직전, 생년월일 등 개인정보를 URL에 직접
    싣지 않기 위한 중간 단계.

    프론트엔드(static_site/index.html)가 주문 폼 데이터를 여기로 먼저 POST하면,
    서버가 그 데이터를 orders_store에 잠깐 보관해두고 무작위 토큰만 돌려준다.
    프론트엔드는 그 토큰만 Digistore24 체크아웃 URL의 "custom" 파라미터에
    실어 보낸다 (위 orders_store 설명 참고).
    """
    if request.method == "OPTIONS":
        return "", 204

    try:
        payload = request.get_json(force=True, silent=False) or {}
    except Exception:
        return jsonify({"ok": False, "error": "잘못된 JSON 형식입니다."}), 400

    email = (payload.get("email") or "").strip()
    if not email or "@" not in email:
        return jsonify({"ok": False, "error": "유효한 이메일 주소가 필요합니다."}), 400

    # 실제 결제는 아니지만, 서버 메모리를 무한정 채우는 악용(봇이 계속 POST만
    # 반복)은 막아야 한다 — /signup보다는 느슨하게(아직 Claude 호출/메일 발송
    # 비용이 발생하는 단계가 아니므로) 설정.
    if _rate_limited("pending_order_ip", _client_ip(), max_count=60, window_seconds=3600):
        _pl = "en" if str(payload.get("lang") or "").strip().lower() == "en" else "de"
        return jsonify({"ok": False, "error": _msg("too_many", _pl)}), 429

    orders_store.sweep_expired_pending_orders(_PENDING_ORDER_TTL_SECONDS)
    token = secrets.token_urlsafe(24)
    while orders_store.pending_token_exists(token):  # 극히 드문 충돌 대비
        token = secrets.token_urlsafe(24)
    orders_store.store_pending_order(token, payload)

    return jsonify({"ok": True, "token": token})


def _verify_digistore24_signature(form, passphrase: str) -> bool:
    """Digistore24 IPN의 sha_sign을 검증한다.

    알고리즘 (공식 레퍼런스 구현, digistore24.com/download/ipn/examples/ipn/sha_sign.php의
    digistore_signature() 함수를 그대로 이식 — 처음에 참고했던 digistore_ipn.pdf 기반 알고리즘은
    실제 IPN 요청과 서명이 맞지 않아, 실제 테스트 IPN 호출을 캡처해서 역산/검증 후 수정함):
    sha_sign(대소문자 무관)과 빈 값(""/False)인 파라미터는 제외하고,
    남은 키를 대소문자 구분한 문자열 정렬로 정렬한 뒤, 각 "key=value" 바로 뒤에
    매번 sha_passphrase를 이어붙인다(구분자 없음 — 즉 key1=value1PASSPHRASEkey2=value2PASSPHRASE...).
    이 문자열 전체의 SHA512 hex digest(대문자)가 sha_sign과 일치해야 한다.
    """
    if not passphrase:
        return False

    received = (form.get("sha_sign") or form.get("SHASIGN") or "").strip()
    if not received:
        return False

    items = [
        (k, v)
        for k, v in form.items(multi=False)
        if k.lower() not in ("sha_sign", "shasign") and v not in (None, "", False)
    ]
    items.sort(key=lambda kv: kv[0])  # 대소문자 구분하는 문자열 정렬 (PHP SORT_STRING과 동일)

    sha_string = "".join(f"{k}={v}{passphrase}" for k, v in items)

    computed = hashlib.sha512(sha_string.encode("utf-8")).hexdigest()
    return hmac.compare_digest(computed.lower(), received.lower())


@app.route("/admin/test-report", methods=["POST"])
def admin_test_report():
    """결제 없이 유료 리포트를 생성/발송해 보는 내부 테스트용 엔드포인트.

    Render 환경변수 ADMIN_TEST_TOKEN이 설정돼 있을 때만 동작한다(미설정이면 404).
    헤더 X-Admin-Token이 일치해야 하며, Claude API 비용이 드는 만큼 토큰은 길고
    무작위여야 한다. 테스트가 끝나면 환경변수를 지우면 바로 꺼진다.
    body(JSON): {"tier": "paid|premium|compatibility", "email": "...", ...주문 폼 필드(custom_data)}
    """
    token = os.environ.get("ADMIN_TEST_TOKEN", "").strip()
    if len(token) < 20:
        return jsonify({"ok": False, "error": "Not found"}), 404
    given = request.headers.get("X-Admin-Token", "")
    if not hmac.compare_digest(given.encode("utf-8"), token.encode("utf-8")):
        return jsonify({"ok": False, "error": "Unauthorized"}), 401
    from report_pipeline import PipelineError

    data = request.get_json(silent=True) or {}
    tier = data.pop("tier", "")
    email = (data.pop("email", "") or "").strip()
    if tier not in ("paid", "premium", "compatibility") or "@" not in email:
        return jsonify({"ok": False, "error": "tier/email 확인"}), 400
    data.setdefault("withdrawal_consent", True)
    return_text = bool(data.pop("return_text", False))
    model_override = (data.pop("model", "") or "").strip() or None
    import report_pipeline
    if bool(data.pop("background", False)):
        # 긴 리포트(재생성 포함)는 프록시/워커 제한시간(502)에 걸릴 수 있어 백그라운드로 돌리고 즉시 202를 준다.
        # 완료되면 메일로 발송되고, 실패는 서버 로그에 남는다.
        def _bg():
            report_pipeline.MODEL_OVERRIDE = model_override
            try:
                _fulfill_report_order(tier, dict(data), email)
                app.logger.warning("[test-report background] 완료 tier=%s lang=%s", tier, data.get("lang"))
            except Exception as e:  # noqa: BLE001
                app.logger.error("[test-report background] 실패 tier=%s lang=%s: %s", tier, data.get("lang"), e)
            finally:
                report_pipeline.MODEL_OVERRIDE = None
        import threading
        threading.Thread(target=_bg, daemon=True).start()
        return jsonify({"ok": True, "accepted": True, "note": "백그라운드 생성 시작, 완료되면 메일 발송"}), 202
    report_pipeline.MODEL_OVERRIDE = model_override
    try:
        resp, status = _fulfill_report_order(tier, data, email)
    except (CalcError, PipelineError) as e:
        return jsonify({"ok": False, "error": str(e)}), e.status
    finally:
        report_pipeline.MODEL_OVERRIDE = None
    if return_text:
        import report_pipeline
        resp = dict(resp)
        resp["report_text"] = report_pipeline.LAST_REPORT_TEXT
    return jsonify(resp), status


@app.route("/webhooks/digistore24", methods=["POST"])
def digistore24_webhook():
    """Digistore24 IPN 엔드포인트 래퍼.

    Digistore24는 응답 본문이 "OK"로 시작해야 성공으로 본다(JSON 200은 "에러"로
    집계되어, 연결 353269가 "에러만 낸다"며 자동 비활성화된 원인). 그래서 2xx는
    "OK" 텍스트로, 에러는 기존 상태코드를 유지하되 "ERROR: ..." 텍스트로 돌려준다.
    """
    result = _digistore24_webhook_impl()
    resp, status = result if isinstance(result, tuple) else (result, 200)
    if 200 <= status < 300:
        return Response("OK", status=status, mimetype="text/plain")
    try:
        msg = (resp.get_json() or {}).get("error", "error")
    except Exception:
        msg = "error"
    return Response(f"ERROR: {msg}", status=status, mimetype="text/plain")


_IPN_LOG_SAFE_KEYS = (
    "event", "api_mode", "order_id", "product_id", "product_name", "pay_method", "order_date_time",
    "amount", "currency", "language", "buyer_language", "billing_status", "transaction_id",
    "custom_key", "function_call",
)


def _ipn_safe_log_form(form):
    """거부된 IPN을 로그에 남길 때 개인정보(이름/주소/이메일)는 빼고 진단에 필요한 필드만 남긴다."""
    out = {k: form.get(k) for k in _IPN_LOG_SAFE_KEYS if form.get(k) not in (None, "")}
    out["custom_present"] = bool((form.get("custom") or "").strip())
    em = (form.get("email") or "")
    out["email_domain"] = em.split("@")[-1] if "@" in em else ""
    return out


_LAST_SIG_ALERT_AT = 0.0


_UNLINKED_ORDER_MAIL = {
    "de": ("Dein Palja-Zugang – so erhältst du deinen Report",
           "Danke für deine Bestellung! Dein Report ist ein digitales Produkt (PDF) und wird ausschließlich per E-Mail zugestellt.",
           "Damit wir ihn für dich berechnen können, brauchen wir deine Geburtsdaten. Bitte antworte auf diese E-Mail (oder schreibe an {contact}) mit: Geburtsdatum, Uhrzeit (falls bekannt), Geburtsort"
           " und – bei der Lebenskarte – dein Geschlecht; für den Kompatibilitäts-Check die Daten beider Personen. Du erhältst deinen Report innerhalb von 24 Stunden.",
           "Alternativ bestellst du direkt über https://palja.de/ – dort werden die Daten beim Kauf abgefragt und der Report kommt automatisch in wenigen Minuten."),
    "en": ("Your Palja access – how to get your report",
           "Thank you for your order! Your report is a digital product (PDF) and is delivered by email only.",
           "To calculate it for you we need your birth details. Please reply to this email (or write to {contact}) with: date of birth, time (if known), place of birth"
           " and – for the Life Map – your gender; for the Compatibility Check, the details of both people. You will receive your report within 24 hours.",
           "Alternatively, order through https://palja.de/en/ – the details are collected at purchase and the report arrives automatically within a few minutes."),
    "fr": ("Votre accès Palja – comment recevoir votre rapport",
           "Merci pour votre commande ! Votre rapport est un produit numérique (PDF), livré uniquement par e-mail.",
           "Pour le calculer, nous avons besoin de vos données de naissance. Répondez à cet e-mail (ou écrivez à {contact}) avec : date de naissance, heure (si connue), lieu de naissance"
           " et – pour la Carte de vie – votre sexe ; pour le Check de compatibilité, les données des deux personnes. Vous recevrez votre rapport sous 24 heures.",
           "Vous pouvez aussi commander directement via https://palja.fr/ – les données sont saisies à l'achat et le rapport arrive automatiquement en quelques minutes."),
    "es": ("Tu acceso a Palja – cómo recibir tu informe",
           "¡Gracias por tu pedido! Tu informe es un producto digital (PDF) y se entrega únicamente por correo electrónico.",
           "Para calcularlo necesitamos tus datos de nacimiento. Responde a este correo (o escribe a {contact}) con: fecha de nacimiento, hora (si la conoces), lugar de nacimiento"
           " y – para el Mapa de vida – tu género; para el Chequeo de compatibilidad, los datos de ambas personas. Recibirás tu informe en un plazo de 24 horas.",
           "También puedes pedirlo directamente en https://palja.es/ – los datos se piden al comprar y el informe llega automáticamente en pocos minutos."),
}


def _send_unlinked_order_email(email, language, order_id):
    """토큰(생년월일 등 주문 데이터) 없이 들어온 결제용 안내 메일. 리포트는 만들지 않고,
    구매자에게 수령 방법(이메일 회신으로 생년월일 전달 또는 사이트에서 재주문)을 알린다.
    실패해도 IPN 처리를 깨지 않는다."""
    try:
        email = (email or "").strip()
        if not email or "@" not in email:
            return False
        import html as _h
        from report_pipeline import send_email
        lang = (language or "de").lower()[:2]
        subj, p1, p2, p3 = _UNLINKED_ORDER_MAIL.get(lang, _UNLINKED_ORDER_MAIL["de"])
        contact = OWNER_ALERT_EMAIL
        body = "<p>{}</p><p>{}</p><p>{}</p><p style='color:#8A8074;font-size:12px'>Order {}</p>".format(
            _h.escape(p1), _h.escape(p2.format(contact=contact)), _h.escape(p3), _h.escape(str(order_id or "")))
        send_email(to_email=email, subject=subj, html_body=body, reply_to=contact)
        return True
    except Exception as e:  # noqa: BLE001
        app.logger.error("[unlinked-mail] 실패: %s", type(e).__name__)
        return False


def _digistore24_webhook_impl():
    """Digistore24 IPN(Instant Payment Notification) 웹훅.

    palja.de의 주문 버튼이 Digistore24 주문서 링크로 이동할 때, 생년월일시/
    이메일/동의 여부 등은 먼저 /orders/pending으로 서버에 저장되고, "custom"
    GET 파라미터에는 그 주문을 가리키는 무작위 토큰만 실린다(개인정보 노출
    방지 — orders_store 설명 참고). 결제가 끝나면 Digistore24가
    그 토큰을 그대로 담아 이 엔드포인트를 호출한다. 처리 흐름은 Paddle 웹훅과
    동일 — 서명 검증 → 상품ID로 등급(tier) 판별 → 토큰으로 조회한 생년월일시로
    리포트 생성/발송.
    """
    passphrase = os.environ.get("DIGISTORE24_SHA_PASSPHRASE")

    if not _verify_digistore24_signature(request.form, passphrase):
        # 임시 진단용 로깅(2026-10-04, orders_store 교체 시점에 Digistore24가
        # "이 연결은 에러만 낸다"며 자동 비활성화한 원인을 찾기 위해 추가) —
        # sha_sign 자체는 빼고 나머지 필드만 남긴다.
        safe_form = _ipn_safe_log_form(request.form)
        app.logger.warning("[digistore24 거부] reason=signature_mismatch form=%r", safe_form)
        # 비밀번호(DIGISTORE24_SHA_PASSPHRASE)가 바뀌었거나 틀리면 모든 실결제가 조용히 거부된다.
        # 스팸 방지를 위해 10분에 한 번만 알린다.
        global _LAST_SIG_ALERT_AT
        if time.time() - _LAST_SIG_ALERT_AT > 600:
            _LAST_SIG_ALERT_AT = time.time()
            _alert_owner(
                "[Palja] Digistore24 결제 알림 서명 검증 실패",
                f"order_id: {request.form.get('order_id', '')}\nproduct_id: {request.form.get('product_id', '')}\n"
                f"api_mode: {request.form.get('api_mode', '')}\n\n"
                "서명이 맞지 않습니다. Render의 DIGISTORE24_SHA_PASSPHRASE가 Digistore24 연동(IPN)의 "
                "비밀번호와 같은지 확인하세요. 외부의 위조 요청일 수도 있습니다.",
            )
        return jsonify({"ok": False, "error": "서명 검증 실패"}), 401

    event = request.form.get("event", "")
    if event != "on_payment":
        # 환불/차지백 등 우리가 아직 처리하지 않는 이벤트는 조용히 무시한다
        # (Digistore24는 200을 못 받으면 같은 IPN을 재전송하므로, 관심 없는
        # 이벤트도 200을 줘야 재전송 스팸을 피할 수 있다).
        return jsonify({"ok": True, "ignored": event})

    order_id = request.form.get("order_id", "")
    if order_id:
        if not orders_store.try_mark_processed(_DIGISTORE24_PROVIDER, order_id):
            return jsonify({"ok": True, "duplicate": True, "message": "이미 처리된 주문입니다."})

    def _unmark_order():
        if order_id:
            orders_store.unmark_processed(_DIGISTORE24_PROVIDER, order_id)

    def _log_rejected_request(reason: str):
        # 임시 진단용 로깅(2026-10-04) — Digistore24가 "이 연결은 에러만 낸다"며
        # 자동 비활성화한 원인을 찾기 위해 추가함. sha_sign만 제외하고 나머지
        # 폼 필드를 전부 남긴다 — 이 reject 경로는 정상적인 결제라면 절대
        # 타지 않아야 하는 경로라 평소엔 로그가 거의 안 쌓인다. 원인 파악 후
        # (또는 실사용자 데이터가 여기 섞이기 시작하면) 이 로깅은 제거할 것.
        safe_form = _ipn_safe_log_form(request.form)
        app.logger.warning("[digistore24 거부] reason=%s form=%r", reason, safe_form)
        # 실제(비테스트) 결제가 거부되면 고객은 돈을 냈는데 PDF를 못 받는다 — 로그만 남기면
        # 아무도 모르므로 운영자에게 메일로 알린다. Digistore24 자체 테스트 IPN(api_mode=test)은
        # 토큰이 없어서 항상 여기로 오므로 제외한다.
        if request.form.get("api_mode", "") != "test":
            _alert_owner(
                f"[Palja] 결제 알림 거부({reason}) - {request.form.get('order_id', '?')}",
                f"reason: {reason}\norder_id: {request.form.get('order_id', '')}\n"
                f"product_id: {request.form.get('product_id', '')}\n"
                f"고객 이메일: {request.form.get('email', '')}\n\n"
                "결제는 됐을 수 있지만 자동 처리가 거부되었습니다. Digistore24 주문 내역을 확인하고 "
                "필요하면 고객에게 직접 안내하거나 /admin/test-report로 수동 발송하세요.",
            )

    product_id = request.form.get("product_id", "")
    tier = DIGISTORE24_PRODUCT_TIER_MAP.get(product_id)
    if not tier:
        _log_rejected_request("unknown_product_id")
        _unmark_order()
        return jsonify({"ok": False, "error": f"등록되지 않은 product_id: {product_id}"}), 400

    # custom은 이제 JSON이 아니라 /orders/pending이 발급한 무작위 토큰이다.
    # 아직 "pop"하지 않고 조회만 한다 — 이 요청이 처리 도중 실패해서
    # Digistore24가 IPN을 재전송하면(위 order_id unmark 로직), 그 재시도도
    # 같은 토큰으로 다시 조회할 수 있어야 하기 때문이다. 실제로 제거하는
    # 시점은 맨 아래 success=True가 확정된 후다.
    pending_token = (request.form.get("custom") or "").strip()
    pending_entry = orders_store.get_pending_order(pending_token)
    if not pending_entry or not isinstance(pending_entry.get("data"), dict):
        if request.form.get("api_mode", "") == "test" and not pending_token:
            # Digistore24 테스트 결제(TEST PAY)/테스트 IPN은 토큰 없이 직접 결제창으로 들어오면
            # 항상 토큰이 없다. 여기서 400을 주면 "연결이 에러만 낸다"며 IPN이 자동 비활성화되어
            # (2026-10-12 재발) 실결제까지 막히므로, 테스트 주문은 200으로 처리한다.
            # 2026-11-21: Digistore24 심사팀이 주문서 링크로 직접 테스트 구매를 했는데 "상품을 받지 못했다"고
            # 반려했다. 그래서 발송 대신 "접근·이용 안내 메일"을 구매자 이메일로 보낸다(실제 리포트는 생성하지 않음).
            _send_unlinked_order_email(request.form.get("email", ""), request.form.get("language", ""), order_id)
            app.logger.warning("[digistore24 안내메일] test 주문, 토큰 없음 order=%s", order_id)
            return jsonify({"ok": True, "ignored": "test_order_without_token", "guide_mail": True})
        _log_rejected_request("pending_token_not_found")
        # 2026-11-21: 실결제인데 주문 데이터가 없으면(링크로 직접 구매 등) 구매자가 아무것도 못 받는다.
        # 안내 메일(이메일 회신으로 생년월일 전달)을 보내고, 같은 IPN 재전송으로 메일이 반복되지 않도록
        # 처리 완료로 두고 200을 돌려준다. 운영자 알림은 위 _log_rejected_request가 이미 보냈다.
        if _send_unlinked_order_email(request.form.get("email", ""), request.form.get("language", ""), order_id):
            return jsonify({"ok": True, "guide_mail": True, "note": "no pending order data"})
        _unmark_order()
        return jsonify({
            "ok": False,
            "error": "주문 데이터를 찾을 수 없습니다(토큰이 유효하지 않거나 만료됨).",
        }), 400
    custom_data = pending_entry["data"]

    email = (request.form.get("email") or custom_data.get("email") or "").strip()
    if not email or "@" not in email:
        _log_rejected_request("missing_email")
        _unmark_order()
        return jsonify({"ok": False, "error": "유효한 email이 없습니다."}), 400

    # 2026-10-14: 철회권 포기 체크박스는 Digistore24 컴플라이언스(60일 환불 필수) 요청으로 제거됨.
    # 판매자는 Digistore24(Merchant of Record)이고 환불은 60일 보장으로 처리되므로 동의 값을 요구하지 않는다.

    # 리포트 생성은 200~250초가 걸리므로 백그라운드에서 처리하고 즉시 OK를 돌려준다
    # (_start_fulfillment 참고). 실패 시에는 order 표시가 되돌려지고 운영자에게 알림이 간다.
    response_dict, status = _start_fulfillment(
        _DIGISTORE24_PROVIDER, order_id, pending_token, tier, custom_data, email
    )
    if status == 200 and request.form.get("api_mode", "") != "test":
        try:  # 사이트별 결제 완료 집계(개인정보 없음)
            _l = str(custom_data.get("lang") or "de").lower()
            orders_store.record_event("none", "order_paid", _l if _l in ("en", "fr", "es") else "de")
            # 기존 order_paid(전체)는 유지하고, 상품별 보조 카운터만 추가한다(대시보드에서 tier별로 나눠 보기 위함).
            _tier_ev = {"compatibility": "order_paid_compat", "paid": "order_paid_annual",
                        "premium": "order_paid_lifetime"}.get(tier)
            if _tier_ev:
                orders_store.record_event("none", _tier_ev, _l if _l in ("en", "fr", "es") else "de")
        except Exception as e:  # noqa: BLE001
            print(f"order_paid event failed: {e}", flush=True)
    return jsonify(response_dict), status


# --- Fungies 연동 (2026-10-08, Digistore24 승인이 막힐 때를 대비한 예비 결제) ---
# 환경변수:
#   FUNGIES_WEBHOOK_SECRET        -> Fungies 대시보드 Developers > Webhooks에서 만든 시크릿
#   FUNGIES_OFFER_PAID / _PREMIUM / _COMPATIBILITY
#                                 -> 각 상품 offer의 id 또는 internalId
# 주문 데이터(생년월일 등)는 Digistore24와 같은 방식으로 /orders/pending이 발급한
# 무작위 토큰만 체크아웃에 싣고(customFields의 "order_token"), 웹훅에서 토큰으로 조회한다.
FUNGIES_OFFER_TIER_MAP = {}
for _env_name, _tier_name in (
    ("FUNGIES_OFFER_PAID", "paid"),
    ("FUNGIES_OFFER_PREMIUM", "premium"),
    ("FUNGIES_OFFER_COMPATIBILITY", "compatibility"),
):
    _offer_val = os.environ.get(_env_name)
    if _offer_val:
        FUNGIES_OFFER_TIER_MAP[_offer_val] = _tier_name

_FUNGIES_PROVIDER = "fungies"


def _verify_fungies_signature(raw_body: bytes, signature_header: str, secret: str) -> bool:
    """x-fngs-signature: "sha256_" + HMAC-SHA256(secret, raw body) hex."""
    if not secret or not signature_header:
        return False
    computed = "sha256_" + hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(computed, signature_header.strip())


@app.route("/webhooks/fungies", methods=["POST"])
def fungies_webhook():
    """Fungies payment_success 웹훅 -> 리포트 생성/발송 (Digistore24 웹훅과 동일한 흐름)."""
    raw_body = request.get_data()
    secret = os.environ.get("FUNGIES_WEBHOOK_SECRET")
    if not _verify_fungies_signature(raw_body, request.headers.get("x-fngs-signature", ""), secret):
        return jsonify({"ok": False, "error": "signature mismatch"}), 403

    try:
        event = request.get_json(force=True, silent=False) or {}
    except Exception:
        return jsonify({"ok": False, "error": "invalid json"}), 400

    if event.get("type") != "payment_success":
        return jsonify({"ok": True, "ignored": event.get("type")})

    data = event.get("data") or {}
    order = data.get("order") or {}
    if order.get("status") and order.get("status") != "PAID":
        return jsonify({"ok": True, "ignored": f"order_status_{order.get('status')}"})

    items = data.get("items") or []
    first = (items[0] if items else {}) or {}
    offer = first.get("offer") or {}
    tier = FUNGIES_OFFER_TIER_MAP.get(offer.get("id")) or FUNGIES_OFFER_TIER_MAP.get(offer.get("internalId"))
    if not tier:
        app.logger.warning("[fungies 거부] reason=unknown_offer offer=%r", offer)
        return jsonify({"ok": False, "error": "unknown offer"}), 400

    order_id = order.get("id") or event.get("id") or ""
    if order_id and not orders_store.try_mark_processed(_FUNGIES_PROVIDER, order_id):
        return jsonify({"ok": True, "duplicate": True})

    def _unmark():
        if order_id:
            orders_store.unmark_processed(_FUNGIES_PROVIDER, order_id)

    token = ((first.get("customFields") or {}).get("order_token") or "").strip()
    pending = orders_store.get_pending_order(token)
    if not pending or not isinstance(pending.get("data"), dict):
        app.logger.warning("[fungies 거부] reason=pending_token_not_found order=%s", order_id)
        _unmark()
        return jsonify({"ok": False, "error": "pending order not found"}), 400
    custom_data = pending["data"]

    user = data.get("user") or data.get("customer") or {}
    email = (user.get("email") or custom_data.get("email") or "").strip()
    if not email or "@" not in email:
        _unmark()
        return jsonify({"ok": False, "error": "no valid email"}), 400

    if not custom_data.get("withdrawal_consent"):
        _unmark()
        return jsonify({"ok": False, "error": "withdrawal_consent missing"}), 400

    response_dict, status = _start_fulfillment(
        _FUNGIES_PROVIDER, order_id, token, tier, custom_data, email
    )
    return jsonify(response_dict), status


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
