"""Calls the app's handlers against a local stub of the API's reply shapes (null answer, null titles and
dates, empty cells, a page the site refused), then launches the app and calls its API endpoints live
with gradio_client on the no key data lists.

    pip install -r requirements.txt && python -m unittest discover tests
"""

import json
import os
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
CANARY = "canary_key_7f3q"
os.environ["SPECSTREAM_API_KEY"] = CANARY  # the deployer's key, which must never reach a browser
import gradio as gr  # noqa: E402

import app  # noqa: E402

SEEN = {}


class Stub(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        SEEN["get"] = self.path
        if self.path.startswith("/v1/data/lists/sample"):
            return self.send(200, {"title": "Stub", "total_rows": 2, "columns": ["Company", "ZIP"],
                                   "rows": [{"Company": "Acme", "ZIP": "02139"}, {"Company": None, "ZIP": None}]})
        if self.headers.get("Authorization") != "Bearer test_key":
            return self.send(402, {"error": "PAYMENT-SIGNATURE header is required"})
        self.send(200, {"data": {"answer": {"value": "Paris", "page": "https://example.org/a"},
                                 "sources": [{"url": "https://example.org/a", "title": None, "snippet": "s", "published": "2026-11-30T08:00:00Z"}]}})

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        self.send(200, {"data": {"results": [{"url": "https://example.org/x", "status": "blocked", "reason": "the site refused", "title": None, "text": ""}]}})


class GradioTest(unittest.TestCase):
    def test_handlers_against_stub(self):
        server = HTTPServer(("127.0.0.1", 0), Stub)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        os.environ["SPECSTREAM_API_BASE"] = f"http://127.0.0.1:{server.server_port}"
        with self.assertRaises(gr.Error):
            app.web_search("x", 5, True, "")
        summary, table = app.web_search("capital of france", 5, True, "test_key")
        self.assertIn("**Paris**", summary)
        self.assertEqual(table.values.tolist(), [["", "https://example.org/a", "s", "2026-11-30"]])
        self.assertIn("num=5&speed=fast", SEEN["get"])
        self.assertEqual(app.read_page("https://example.org/x", "test_key"), "Could not read the page: the site refused")
        title, rows = app.read_list("stub")
        self.assertEqual(list(rows["ZIP"]), ["02139", ""])
        server.shutdown()

    def test_live_endpoints_no_key(self):
        from gradio_client import Client

        os.environ["SPECSTREAM_API_BASE"] = "https://api.specstream.ai"
        _, local_url, _ = app.demo.launch(prevent_thread_lock=True, server_port=7861, quiet=True)
        try:
            import urllib.request

            for path in ("", "config"):
                self.assertNotIn(CANARY, urllib.request.urlopen(local_url + path).read().decode())
            client = Client(local_url, verbose=False)
            lists = client.predict("bank failures texas", api_name="/find_lists")
            pages = [row[0] for row in lists["data"]]
            self.assertIn("/data/bank-failures/state/texas", pages)
            title, rows = client.predict("/data/bank-failures/state/texas", api_name="/read_list")
            self.assertEqual(len(rows["data"]), 10)
            print(f"\nlive: {title}")
        finally:
            app.demo.close()


if __name__ == "__main__":
    unittest.main()
