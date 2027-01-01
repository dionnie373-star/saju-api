"""대시보드가 에러 없이 렌더되고, 결제 완료가 상품별로 나뉘어 보이며, '구매 시도 인원'으로 오해될 라벨이 없는지 확인."""
import base64
import os
import unittest

os.environ.setdefault("ADMIN_DASH_PASSWORD", "dash_test_pw")
os.environ.setdefault("ANTHROPIC_API_KEY", "test-not-used")

import app as app_module  # noqa: E402
import orders_store  # noqa: E402


class DashboardRenderTests(unittest.TestCase):
    def setUp(self):
        app_module.app.config["TESTING"] = True
        orders_store.reset_for_tests()
        self.client = app_module.app.test_client()
        pw = "dash_test_pw"
        self._old_pw = os.environ.get("ADMIN_DASH_PASSWORD")
        os.environ["ADMIN_DASH_PASSWORD"] = pw  # 다른 테스트가 지웠을 수 있으므로 매번 직접 설정
        self.hdr = {"Authorization": "Basic " + base64.b64encode(f"u:{pw}".encode()).decode()}

    def tearDown(self):
        if self._old_pw is None:
            os.environ.pop("ADMIN_DASH_PASSWORD", None)
        else:
            os.environ["ADMIN_DASH_PASSWORD"] = self._old_pw
        orders_store.reset_for_tests()

    def test_dashboard_renders_with_tier_rows(self):
        for ev in ("order_paid", "order_paid_annual", "order_paid", "order_paid_lifetime", "buy_open", "res_up_paid"):
            orders_store.record_event("none", ev, "de")
        r = self.client.get("/admin/dashboard", headers=self.hdr)
        self.assertEqual(r.status_code, 200)
        body = r.get_data(as_text=True)
        for label in ("└ 연간 리포트", "└ 일생(프리미엄)", "└ 궁합", "상품 구분 도입 전 결제"):
            self.assertIn(label, body)
        self.assertIn("구매 관련 이벤트 횟수(중복 포함)", body)
        self.assertNotIn("<th>구매 클릭</th>", body)


class DashboardNewCriteriaTests(unittest.TestCase):
    def setUp(self):
        import base64 as _b
        app_module.app.config["TESTING"] = True
        orders_store.reset_for_tests()
        self.client = app_module.app.test_client()
        os.environ["ADMIN_DASH_PASSWORD"] = "dash_test_pw"
        self.hdr = {"Authorization": "Basic " + _b.b64encode(b"u:dash_test_pw").decode()}

    def tearDown(self):
        orders_store.reset_for_tests()

    def _body(self):
        r = self.client.get("/admin/dashboard", headers=self.hdr)
        self.assertEqual(r.status_code, 200)
        return r.get_data(as_text=True)

    def test_core_metrics_and_invite_funnel_render(self):
        orders_store.record_event("inv", "invite_create", "es")
        orders_store.record_event("inv", "invite_match", "es")
        orders_store.record_event("yt-inv", "res_up_view", "es")
        body = self._body()
        for label in ("핵심 3지표", "유료 안내를 본 사람", "친구 초대 퍼널", "초대 링크 생성", "친구가 결과 제출"):
            self.assertIn(label, body)
        self.assertIn("1/30", body)
        self.assertIn("2027-01-02부터 집계", body)  # 기준일 이전(오늘 포함) 점검분은 제외

    def test_test_src_excluded(self):
        ua = {"User-Agent": "Mozilla/5.0 (iPhone) Safari"}
        self.client.post("/api/hit", json={"src": "test-check", "path": "/"}, headers=ua)
        self.client.post("/api/hit", json={"src": "yt-inv", "path": "/"}, headers=ua)
        orders_store.record_event("test-check", "res_up_view", "es")
        body = self._body()
        self.assertNotIn("<td>test-check</td>", body)
        self.assertIn("<td>yt-inv</td>", body)
        self.assertIn("방문 1건", body)

    def test_test_header_skips_recording(self):
        ua = {"User-Agent": "Mozilla/5.0 (iPhone) Safari", "X-Palja-Test": "1"}
        self.client.post("/api/hit", json={"src": "yt-inv", "path": "/"}, headers=ua)
        self.assertNotIn("<td>yt-inv</td>", self._body())
