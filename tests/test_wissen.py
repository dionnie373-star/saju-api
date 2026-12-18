import unittest
import app as appmod


class WissenTest(unittest.TestCase):
    def setUp(self):
        self.c = appmod.app.test_client()

    def test_index_and_articles(self):
        for path in ("/wissen", "/wissen/", "/wissen/chinesisches-horoskop-2027", "/wissen/jahr-des-feuer-schafs-2027"):
            r = self.c.get(path)
            self.assertEqual(r.status_code, 200, path)
        t = self.c.get("/wissen/chinesisches-horoskop-2027").get_data(as_text=True)
        self.assertIn("丁未", t)
        self.assertIn("src=cta-horoskop-2027", t)
        self.assertIn("canonical", t)

    def test_unknown_and_traversal(self):
        self.assertEqual(self.c.get("/wissen/gibt-es-nicht").status_code, 404)
        self.assertEqual(self.c.get("/wissen/..%2Fapp").status_code, 404)

    def test_not_on_fr_host(self):
        r = self.c.get("/wissen/chinesisches-horoskop-2027", headers={"Host": "palja.fr"})
        self.assertEqual(r.status_code, 404)


if __name__ == "__main__":
    unittest.main()


class ZodiacPagesTest(unittest.TestCase):
    def setUp(self):
        self.c = appmod.app.test_client()

    def test_twelve_zodiac_pages(self):
        import re
        from tools.build_zodiac_pages import ANIMALS, page_slug
        self.assertEqual(len(ANIMALS), 12)
        banned = ("garantiert", "sicher wird", "wird passieren", "Krankheit", "Geld verdien", "Todes")
        for a in ANIMALS:
            r = self.c.get("/wissen/" + page_slug(a))
            self.assertEqual(r.status_code, 200, a[0])
            t = r.get_data(as_text=True)
            self.assertIn("丁未", t)
            self.assertIn("canonical", t)
            self.assertIn("src=cta-%s-2027" % a[0], t)
            self.assertIn("ohne Gewähr", t)
            for b in banned:
                self.assertNotIn(b, t, a[0])
        sm = open("static_site/sitemap.xml", encoding="utf-8").read()
        self.assertEqual(len(re.findall(r"2027-koreanisches-horoskop", sm)), 12)
