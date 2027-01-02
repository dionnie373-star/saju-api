import os
import re
import unittest

import app as appmod
import invite_store
import invite_page


class InviteTest(unittest.TestCase):
    def setUp(self):
        invite_store.reset_for_tests()
        appmod._RATE_LIMIT_HISTORY.clear()
        os.environ["INVITE_ENABLED"] = "1"
        self.c = appmod.app.test_client()

    def tearDown(self):
        os.environ.pop("INVITE_ENABLED", None)

    def _create(self, date="1990-05-14", lang="es"):
        r = self.c.post("/invite/create", json={"birth_date": date, "lang": lang})
        self.assertEqual(r.status_code, 200, r.get_data(as_text=True))
        return r.get_json()

    def test_switch_off_returns_404_everywhere(self):
        os.environ.pop("INVITE_ENABLED", None)
        self.assertFalse(self.c.get("/invite/config").get_json()["enabled"])
        self.assertEqual(self.c.post("/invite/create", json={"birth_date": "1990-05-14"}).status_code, 404)
        self.assertEqual(self.c.get("/i/" + "a" * 32).status_code, 404)
        self.assertEqual(self.c.get("/r/" + "a" * 32).status_code, 404)

    def test_switch_can_be_limited_to_one_site(self):
        os.environ["INVITE_ENABLED"] = "es"
        self.assertFalse(self.c.get("/invite/config").get_json()["enabled"])  # 테스트 클라이언트는 DE 호스트
        self.assertEqual(self.c.post("/invite/create", json={"birth_date": "1990-05-14"}).status_code, 404)
        os.environ["INVITE_ENABLED"] = "de,es"
        self.assertTrue(self.c.get("/invite/config").get_json()["enabled"])

    def test_create_links_have_no_personal_data(self):
        j = self._create()
        txt = str(j)
        for s in ("1990", "05-14", "0514"):
            self.assertNotIn(s, txt)
        self.assertRegex(j["invite_url"], r"/i/[A-Za-z0-9_-]{20,}$")
        self.assertRegex(j["result_url"], r"/r/[A-Za-z0-9_-]{20,}$")
        self.assertNotEqual(j["invite_url"].rsplit("/", 1)[1], j["result_url"].rsplit("/", 1)[1])

    def test_friend_page_shows_animal_and_element_only(self):
        j = self._create("1990-05-14", "de")
        token = j["invite_url"].rsplit("/", 1)[1]
        r = self.c.get("/i/" + token)
        self.assertEqual(r.status_code, 200)
        page = r.get_data(as_text=True)
        self.assertIn("Pferd", page)  # 1990 = Metall-Pferd
        for s in ("1990", "庚午", "05-14"):
            self.assertNotIn(s, page)
        self.assertIn("noindex", r.headers.get("X-Robots-Tag", ""))
        # 링크를 열기만 한 것은 결과에 쌓이지 않는다
        got = invite_store.get_by_owner(j["result_url"].rsplit("/", 1)[1])
        self.assertEqual(got[1], [])

    def test_match_flow_and_owner_page(self):
        j = self._create("1990-05-14", "de")
        token = j["invite_url"].rsplit("/", 1)[1]
        owner = j["result_url"].rsplit("/", 1)[1]
        r = self.c.post("/i/%s/match" % token, json={"birth_date": "1992-11-03", "lang": "de"})
        self.assertEqual(r.status_code, 200, r.get_data(as_text=True))
        m = r.get_json()
        self.assertTrue(m["ok"])
        self.assertIn("Affe", m["you"])  # 1992 = Wasser-Affe
        self.assertIn("Pferd", m["inviter"])
        self.assertTrue(m["pattern"])
        body = r.get_data(as_text=True)
        for s in ("1992", "1990", "11-03"):
            self.assertNotIn(s, body)
        page = self.c.get("/r/" + owner).get_data(as_text=True)
        self.assertIn("Affe", page)
        for s in ("1992", "1990", "11-03", "壬", "庚"):
            self.assertNotIn(s, page)

    def test_friend_data_not_stored(self):
        j = self._create()
        token = j["invite_url"].rsplit("/", 1)[1]
        self.c.post("/i/%s/match" % token, json={"birth_date": "1992-11-03", "lang": "es"})
        got = invite_store.get_by_owner(j["result_url"].rsplit("/", 1)[1])
        stored = str(got[1])
        self.assertNotIn("1992", stored)
        self.assertNotIn("birth", stored)
        self.assertEqual(set(got[1][0].keys()), {"animal", "element", "rel", "pattern", "c", "f", "lang"})

    def test_match_limit(self):
        j = self._create()
        token = j["invite_url"].rsplit("/", 1)[1]
        for i in range(invite_store.MAX_MATCHES):
            self.assertTrue(invite_store.add_match(token, {"animal": 0, "element": "wood", "rel": "same", "pattern": "x", "c": 0, "f": 0, "lang": "es"}))
        r = self.c.post("/i/%s/match" % token, json={"birth_date": "1992-11-03", "lang": "es"})
        self.assertEqual(r.status_code, 429)

    def test_delete(self):
        j = self._create()
        owner = j["result_url"].rsplit("/", 1)[1]
        token = j["invite_url"].rsplit("/", 1)[1]
        self.assertEqual(self.c.post("/r/%s/delete" % owner).status_code, 200)
        self.assertEqual(self.c.get("/r/" + owner).status_code, 404)
        self.assertEqual(self.c.get("/i/" + token).status_code, 404)

    def test_expired_invite_is_gone(self):
        j = self._create()
        token = j["invite_url"].rsplit("/", 1)[1]
        invite_store._MEM[token]["created"] -= invite_store.TTL_SECONDS + 10
        self.assertEqual(self.c.get("/i/" + token).status_code, 404)
        invite_store.sweep()
        self.assertNotIn(token, invite_store._MEM)

    def test_bad_inputs(self):
        self.assertEqual(self.c.post("/invite/create", json={"birth_date": "", "lang": "de"}).status_code, 400)
        self.assertEqual(self.c.post("/invite/create", json={"birth_date": "1850-01-01", "lang": "de"}).status_code, 400)
        self.assertEqual(self.c.get("/i/short").status_code, 404)

    def test_element_relation(self):
        self.assertEqual(invite_page.relation("wood", "wood"), "same")
        self.assertEqual(invite_page.relation("wood", "fire"), "support")
        self.assertEqual(invite_page.relation("fire", "wood"), "support")
        self.assertEqual(invite_page.relation("wood", "earth"), "tension")
        self.assertEqual(invite_page.relation("earth", "wood"), "tension")

    def test_animal_uses_saju_year(self):
        # 입춘(2027-02-04) 전은 병오년(말), 후는 정미년(양). 달력 연도가 아니라 입춘 기준이어야 한다.
        for date, animal in (("2027-01-15", "Pferd"), ("2027-02-10", "Schaf")):
            j = self._create(date, "de")
            token = j["invite_url"].rsplit("/", 1)[1]
            self.assertIn(animal, self.c.get("/i/" + token).get_data(as_text=True))

    def test_all_languages_render(self):
        for lang in ("de", "es", "fr", "en"):
            j = self._create("1985-03-20", lang)
            token = j["invite_url"].rsplit("/", 1)[1]
            self.assertEqual(self.c.get("/i/" + token).status_code, 200)
            self.assertEqual(self.c.get("/r/" + j["result_url"].rsplit("/", 1)[1]).status_code, 200)



    def test_friend_page_brand_profile_cta_and_preview_image(self):
        old = os.environ.get("ES_DOMAIN")
        os.environ["ES_DOMAIN"] = "palja.es"
        self.addCleanup(lambda: os.environ.__setitem__("ES_DOMAIN", old) if old is not None else os.environ.pop("ES_DOMAIN", None))
        hosts = {"de": "palja.de", "es": "palja.es", "fr": "palja.fr", "en": "palja.one"}
        imgs = {"de": "/images/og-image.jpg", "es": "/images/og-image-es.jpg", "fr": "/images/og-image-fr.jpg", "en": "/images/og-image-en.jpg"}
        for lang, host in hosts.items():
            j = self._create("1985-03-20", lang)
            token = j["invite_url"].rsplit("/", 1)[1]
            page = self.c.get("/i/" + token, base_url="http://" + host).get_data(as_text=True)
            self.assertIn('class="brand"', page)
            self.assertIn("PALJA", page)
            self.assertIn("inv-brand", page)
            self.assertIn("inv-profile", page)      # 무료 프로필 버튼 링크(src 태그)
            self.assertIn("cta_profile", page)
            self.assertIn('og:image" content="https://%s%s"' % (host, imgs[lang]), page)
            self.assertIn('og:site_name', page)
            self.assertNotIn("1985", page)

    def test_open_beacon_counts_real_opens_only(self):
        import orders_store
        orders_store.reset_for_tests()
        j = self._create("1985-03-20", "de")
        token = j["invite_url"].rsplit("/", 1)[1]
        count = lambda: sum(r["n"] for r in orders_store.events_stats(3) if r["ev"].startswith("invite_open"))
        self.c.get("/i/" + token)                       # 링크를 가져가기만 한 것(미리보기 봇 등)은 세지 않는다
        self.assertEqual(count(), 0)
        self.assertEqual(self.c.post("/i/" + token + "/open").status_code, 204)
        self.assertEqual(count(), 1)
        self.assertEqual(self.c.post("/i/" + token + "/open", headers={"X-Palja-Test": "1"}).status_code, 204)
        self.assertEqual(count(), 1)                    # 운영자 점검 요청은 세지 않는다
        self.assertEqual(self.c.post("/i/" + "x" * 30 + "/open").status_code, 404)

    def test_match_returns_cards_without_birthdates(self):
        inv = self._create("1988-08-08", "es")
        token = inv["invite_url"].split("/i/")[1]
        m = self.c.post("/i/%s/match" % token, json={"birth_date": "1995-03-03", "lang": "es"}).get_json()
        self.assertTrue(m["pair_png"].startswith("/v/") and m["pair_png"].endswith(".png"))
        self.assertRegex(m["own_code"], r"^[0-8]{5}[0-4]$")
        for url in (m["pair_png"], "/t/%s.png" % m["own_code"]):
            r = self.c.get(url)
            self.assertEqual((r.status_code, r.mimetype), (200, "image/png"))
        # 코드에는 생년월일이 들어가지 않는다(띠·원소·관계·개수 7자리뿐)
        code = m["pair_png"][3:-4]
        self.assertEqual(len(code), 7)
        self.assertNotIn("1988", code + m["own_code"])
        self.assertNotIn("1995", code + m["own_code"])
        self.assertIn("save_pair", self.c.get("/i/" + token).get_data(as_text=True))

    def test_pair_card_bad_code_and_switch_off(self):
        self.assertEqual(self.c.get("/v/zzzzzzz.png").status_code, 404)
        self.assertEqual(self.c.get("/v/4209999.png").status_code, 404)
        os.environ.pop("INVITE_ENABLED", None)
        self.assertEqual(self.c.get("/v/42b0226.png").status_code, 404)

    def test_card_code_roundtrip(self):
        code = invite_page._card_code(4, "earth", 11, "wood", "tension", 3, 12)
        self.assertEqual(code, "42b0239")  # 개수는 0~9로 제한되어 12 -> 9
        p = invite_page._parse_card(code)
        self.assertEqual((p["a_animal"], p["b_animal"], p["rel"], p["c"], p["f"]), (4, 11, "tension", 3, 9))


def test_counts_singular_plural():
    import invite_page as ip
    assert ip._counts("de", 1, 1) == "1 Verbindung · 1 Abstimmungspunkt"
    assert ip._counts("es", 2, 1) == "2 conexiones · 1 punto por afinar"
    assert ip._counts("fr", 1, 3) == "1 connexion · 3 points à ajuster"


def test_invite_js_has_landing_and_pair_strings_for_all_languages():
    js = open("static_site/theme/invite.js", encoding="utf-8").read()
    for key in ("land:", "pairHint:", "pairBtn:", "need:"):
        assert js.count(key) == 4, key
    assert "mountLanding" in js and "mountPair" in js


if __name__ == "__main__":
    unittest.main()
