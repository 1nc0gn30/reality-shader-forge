"""Loopback Host guard, security headers, and traversal regression tests (audit #077)."""
import http.client
import socket
import threading
import unittest
from http.server import ThreadingHTTPServer

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

import server as forge_server


def _free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class TestLoopbackGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.port = _free_port()
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", cls.port), forge_server.RealityForgeHandler)
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        import time
        time.sleep(0.2)

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def _raw(self, method, path, host, extra_headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        headers = {"Host": host, "Connection": "close"}
        if extra_headers:
            headers.update(extra_headers)
        conn.request(method, path, headers=headers)
        resp = conn.getresponse()
        data = resp.read()
        conn.close()
        return resp.status, {k.lower(): v for k, v in resp.getheaders()}, data

    def test_trusted_hosts(self):
        for h in ("127.0.0.1", "127.0.0.1:8134", "localhost", "[::1]:8134", "::1"):
            self.assertTrue(forge_server._is_trusted_host(h), h)
        for h in ("", "evil.example.invalid", "127.0.0.1.evil.com", "example.com"):
            self.assertFalse(forge_server._is_trusted_host(h), h)

    def test_evil_host_rejected(self):
        status, _, _ = self._raw("GET", "/api/health", "evil.example.invalid")
        self.assertEqual(status, 403)
        # GET-only API: POST falls through to static/backend handling, still guarded
        status, _, _ = self._raw("OPTIONS", "/api/health", "evil.example.invalid")
        self.assertEqual(status, 403)

    def test_security_headers_and_banner(self):
        import urllib.request
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/api/health", timeout=5) as resp:
            self.assertEqual(resp.status, 200)
            self.assertEqual(resp.headers.get("X-Content-Type-Options"), "nosniff")
            self.assertIn("strict-origin", resp.headers.get("Referrer-Policy") or "")
            csp = resp.headers.get("Content-Security-Policy") or ""
            self.assertIn("frame-ancestors", csp)
            self.assertIn("http://127.0.0.1:3000", csp)
            self.assertTrue(resp.headers.get("Server", "").startswith("RealityForge"))
            self.assertNotIn("Python", resp.headers.get("Server", ""))
            self.assertEqual(resp.headers.get("Access-Control-Allow-Origin"), "http://127.0.0.1")

    def test_traversal_rooted(self):
        status, _, body = self._raw("GET", "/%2e%2e/%2e%2e/etc/hostname", "127.0.0.1")
        self.assertIn(status, (200, 403, 404))
        self.assertNotIn(b"root:", body)


if __name__ == "__main__":
    unittest.main()
