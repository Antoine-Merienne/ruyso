"""Web data: downloaded once to a saved copy, then read like a file.

Served from a local HTTP server, so the suite never needs the internet."""

from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from ruyso_app.core import web
from ruyso_app.engine.run_cache import source_token
from ruyso_app.nodes.loaders import CSVLoader, WebLoader

PAGES = {
    "/semi": b"a;b\n1;2\n3;4\n",
    "/data.json": b'[{"a": 1, "b": 2}]',
}


@pytest.fixture
def server(tmp_path, monkeypatch):
    monkeypatch.setattr(web, "DOWNLOAD_DIR", tmp_path)
    hits = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802 - http.server API
            hits.append(self.path)
            body = PAGES.get(self.path)
            self.send_response(200 if body is not None else 404)
            self.end_headers()
            self.wfile.write(body or b"")

        def log_message(self, *_args):
            pass

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_port}", hits
    httpd.shutdown()


def test_a_url_is_downloaded_once_until_asked_again(server):
    base, hits = server
    url = base + "/semi"
    assert WebLoader({"url": url}).run()["df"].to_dict("list") == {"a": [1, 3], "b": [2, 4]}
    stamp = source_token(CSVLoader, {"filepath": url, "sep": ";"})
    assert CSVLoader({"filepath": url, "sep": ";"}).run()["df"].shape == (2, 2)
    assert hits == ["/semi"]  # the second loader read the saved copy

    PAGES["/semi"] = b"a;b\n9;9\n"
    web.forget(url)
    assert CSVLoader({"filepath": url, "sep": ";"}).run()["df"].shape == (1, 2)
    assert hits == ["/semi", "/semi"]
    # The stamp follows the copy, so cached results downstream are dropped.
    assert source_token(CSVLoader, {"filepath": url, "sep": ";"}) != stamp


def test_the_format_is_told_from_the_content(server):
    base, _ = server
    assert WebLoader({"url": base + "/data.json"}).run()["df"].to_dict("list") == {
        "a": [1],
        "b": [2],
    }


def test_a_failed_download_says_why_and_leaves_no_copy(server, tmp_path):
    base, _ = server
    with pytest.raises(ConnectionError, match="HTTP 404"):
        WebLoader({"url": base + "/missing"}).run()
    assert list(tmp_path.iterdir()) == []
