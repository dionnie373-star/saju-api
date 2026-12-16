"""판매 문구가 실제 상품(프롬프트)이 제공하지 않는 것을 약속하지 않는지 확인한다.

연간 리포트(paid)는 성찰 질문이 없는 운세 톤이다(2026-11 개편). 사이트/무료 리포트의
구매 유도 문구가 다시 '성찰 질문'을 약속하면 이 테스트가 실패한다.
일생 리포트(premium)는 구간별 짧은 질문이 실제로 있으므로 '질문' 약속은 허용된다.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = (ROOT / "static_site" / "index.html").read_text(encoding="utf-8")


def _prompt_text(name):
    d = json.loads((ROOT / "prompts" / name).read_text(encoding="utf-8"))
    c = d["messages"][0]["content"]
    return c if isinstance(c, str) else json.dumps(c, ensure_ascii=False)


def test_annual_prompt_has_no_reflection_question_section():
    paid = _prompt_text("paid_report_prompt.json")
    assert "Reflexionsfrage" not in paid.split("[출력 구조")[-1]


def test_site_does_not_promise_reflection_questions_for_annual():
    for bad in ("Monatskapitel mit Reflexionsfrage", "Monatliche Reflexionsimpulse",
                "Monatliche Reflexionen", "jeweils mit Reflexionsfrage"):
        assert bad not in SITE, bad


def test_site_does_not_call_products_reflection_guide():
    assert "Reflexionsleitfaden" not in SITE


def test_free_report_upsell_matches_annual_product():
    free = _prompt_text("free_report_prompt.json")
    for bad in ("Reflexionsfragen", "Reflexionsreport", "konkreten Fragen für deine eigenen Entscheidungen"):
        assert bad not in free, bad
    assert re.search(r"Jahresdeutung|Jahresreport", free)


def test_brand_headline_is_deutung_not_selbstreflexion():
    # 2026-12-16: 사이트 방향을 '2027 운세(미래)' 중심으로 전환. 제목은 한국 사주 + 2027.
    h1 = SITE.split("<h1", 1)[1].split("</h1>", 1)[0]
    assert "Koreanisches Saju" in h1 and "2027" in h1
    assert "Kunst der Selbstreflexion" not in SITE


def test_hero_does_not_promise_life_phases_and_product_naming_is_unified():
    h1 = SITE.split("<h1", 1)[1].split("</h1>", 1)[0]
    assert "Lebensphasen" not in h1
    assert "Premium-Lebenskarte" not in SITE
    assert "Lebensphasen-Analyse (Daewoon)" not in SITE
    assert "Saju-Lebenskarte bestellen" in SITE
    assert "Im Jahresreport (PDF) zusätzlich" in SITE
    assert "Im PDF zusätzlich" not in SITE
