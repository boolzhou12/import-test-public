import json
import threading
import unittest
import urllib.error
import urllib.request

from app.server import MENU, base_path, make_server


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class ServerTest(unittest.TestCase):
    base = "/cube-ci-check"

    def setUp(self):
        self.server = make_server(0, self.base)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.root = f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()

    def get(self, path):
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect)  # a local server: never a proxy
        try:
            with opener.open(self.root + path, timeout=5) as r:
                return r.status, r.headers, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.headers, e.read()

    def test_health_is_at_the_root(self):
        status, _, body = self.get("/health")
        self.assertEqual((status, json.loads(body)), (200, {"status": "ok"}))

    def test_page_under_the_prefix(self):
        status, headers, body = self.get(self.base + "/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", headers["Content-Type"])
        self.assertIn(b"Espresso", body)
        self.assertNotIn(b"/slot-", body)

    def test_prefix_without_slash_redirects(self):
        status, headers, _ = self.get(self.base)
        self.assertEqual((status, headers["Location"]), (301, self.base + "/"))

    def test_menu_and_one_item(self):
        self.assertEqual(json.loads(self.get(self.base + "/menu")[2]), MENU)
        status, _, body = self.get(self.base + "/menu/2")
        self.assertEqual((status, json.loads(body)["name"]), (200, "Flat white"))
        self.assertEqual(self.get(self.base + "/menu/99")[0], 404)

    def test_outside_the_prefix_is_not_found(self):
        self.assertEqual(self.get("/menu")[0], 404)


class NoPrefixTest(ServerTest):
    base = ""

    def test_prefix_without_slash_redirects(self):
        self.skipTest("no prefix")

    def test_outside_the_prefix_is_not_found(self):
        self.skipTest("no prefix")


class BasePathTest(unittest.TestCase):
    def test_normalised(self):
        self.assertEqual([base_path(v) for v in (None, "", "/", "/slot-1", "/slot-1/", "slot-1")],
                         ["", "", "", "/slot-1", "/slot-1", "/slot-1"])


if __name__ == "__main__":
    unittest.main()
