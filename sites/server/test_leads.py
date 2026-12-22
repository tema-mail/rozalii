"""Тесты приёмника заявок: python3 -m unittest sites/server/test_leads.py (без сети и пакетов)."""
import json, os, sys, tempfile, threading, unittest, urllib.request, urllib.error
from http.server import ThreadingHTTPServer

os.environ["DATA_DIR"] = tempfile.mkdtemp()
os.environ["STAND"] = "1"
sys.path.insert(0, os.path.dirname(__file__))
import leads  # noqa: E402

OK = {"kind": "order", "site": "retail", "name": "Тест", "phone": "+7 (900) 123-45-67", "consent": True, "page": "/cart/"}


class Normalize(unittest.TestCase):
    def test_ok(self):
        l, err = leads.normalize(dict(OK, items=[{"title": "Венок", "qty": "2"}]), "1.1.1.1")
        self.assertIsNone(err)
        self.assertEqual(l["items"][0]["qty"], 2)
        self.assertEqual(l["test"], 1)

    def test_rejects(self):
        self.assertEqual(leads.normalize(dict(OK, consent=False), "")[1], "consent")
        self.assertEqual(leads.normalize(dict(OK, consent="true"), "")[1], "consent")
        self.assertEqual(leads.normalize(dict(OK, phone="123"), "")[1], "phone")
        self.assertEqual(leads.normalize(dict(OK, name=" "), "")[1], "name")

    def test_bad_shapes_do_not_crash(self):
        for bad in ({"items": {"a": 1}}, {"items": 5}, {"kind": ["x"]}, {"items": [{"qty": "²"}]},
                    {"source": {"referrer": "http://[abc", "utm": {}}}):
            l, err = leads.normalize(dict(OK, **bad), "")
            self.assertIsNone(err, bad)

    def test_channel(self):
        self.assertEqual(leads.channel({"utm": {"yclid": "1"}}), "Яндекс: реклама")
        self.assertEqual(leads.channel({"utm": {}, "referrer": "https://yandex.ru/search"}), "Яндекс: поиск")
        self.assertEqual(leads.channel({"utm": {}, "referrer": ""}), "Прямой заход")


class TelegramText(unittest.TestCase):
    def test_big_order_stays_valid_and_short(self):
        items = [{"title": "Венок <&> " * 20, "category": "Венки & корзины", "qty": 1, "color": "белый", "ribbon": "Помним & любим"}] * 40
        l, _ = leads.normalize(dict(OK, comment="&" * 3000, items=items), "")
        t = leads.lead_text(l)
        self.assertLess(len(t), 4096)
        self.assertIn("Источник", t)
        self.assertRegex(t, r"ещё позиций: \d+")
        self.assertNotRegex(t, r"&[a-z]*$")


class Http(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), leads.Handler)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.srv.server_port}/api/lead"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def post(self, body, ctype="application/json"):
        req = urllib.request.Request(self.url, data=body if isinstance(body, bytes) else json.dumps(body).encode(),
                                     headers={"Content-Type": ctype, "X-Forwarded-For": f"10.0.0.{id(body) % 250}"})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status
        except urllib.error.HTTPError as e:
            return e.code

    def test_codes(self):
        self.assertEqual(self.post(OK), 201)
        self.assertEqual(self.post(dict(OK, consent=False)), 400)
        self.assertEqual(self.post(dict(OK, items=5)), 201)
        self.assertEqual(self.post(b"[1,2]"), 400)
        self.assertEqual(self.post(b"{}", "text/plain"), 415)

    def test_trap_goes_to_spam_not_db(self):
        before = leads.db().execute("select count(*) from leads").fetchone()[0]
        self.assertEqual(self.post(dict(OK, website="x")), 201)
        self.assertEqual(leads.db().execute("select count(*) from leads").fetchone()[0], before)
        self.assertTrue(os.path.exists(os.path.join(leads.DATA, "spam.jsonl")))


if __name__ == "__main__":
    unittest.main()
