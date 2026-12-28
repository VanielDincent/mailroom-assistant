"""Three pretend agency websites for the portal step. Provided for you.

Run it in its own terminal and leave it open: uv run python practice/fake_portals.py
"""

import html
import json
import secrets
import threading
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).parent.parent
PORTALS = json.loads((ROOT / "portals.json").read_text(encoding="utf-8"))
DOCUMENTS = json.loads((ROOT / "practice" / "portal_documents.json").read_text(encoding="utf-8"))

PAGE = """<!doctype html><title>{name}</title>
<style>body{{font:16px system-ui;max-width:520px;margin:60px auto;color:#1c2733}}
label{{display:block;margin:14px 0 4px}}input{{width:100%;padding:9px;box-sizing:border-box}}
button{{margin-top:18px;padding:10px 18px}}.error{{color:#a4161a}}</style>
<h1>{name}</h1><p>Practice site. Not a real agency.</p>{body}"""

LOGIN = """<form method="post" action="/login">
<label for="u">Username</label><input id="u" name="username">
<label for="p">Password</label><input id="p" name="password" type="password">
<button>Sign in</button></form>"""

SEARCH = """<p>Signed in for {client}</p><form action="/document">
<label for="c">Access code</label><input id="c" name="code">
<button>Find document</button></form>"""


def make_handler(host: str) -> type[BaseHTTPRequestHandler]:
    portal = PORTALS[host]
    sessions: dict[str, str] = {}  # session cookie -> client

    class Handler(BaseHTTPRequestHandler):
        def page(self, body: str, status: int = 200, cookie: str = "") -> None:
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            if cookie:
                self.send_header("Set-Cookie", f"session={cookie}; HttpOnly; Path=/")
            self.end_headers()
            self.wfile.write(PAGE.format(name=html.escape(portal["name"]), body=body).encode())

        def client(self) -> str | None:
            cookie = SimpleCookie(self.headers.get("Cookie", "")).get("session")
            return sessions.get(cookie.value) if cookie else None

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", 0))
            form = parse_qs(self.rfile.read(length).decode())
            given = (form.get("username", [""])[0], form.get("password", [""])[0])
            for client, login in portal["logins"].items():
                if given == (login["username"], login["password"]):
                    token = secrets.token_hex(16)
                    sessions[token] = client
                    print(f"{portal['name']}: sign-in for {client}", flush=True)
                    self.page(SEARCH.format(client=html.escape(client)), cookie=token)
                    return
            self.page(f'<p class="error">Wrong username or password.</p>{LOGIN}', 401)

        def do_GET(self) -> None:
            url = urlparse(self.path)
            client = self.client()
            if not client:
                self.page(LOGIN)
                return
            search = SEARCH.format(client=html.escape(client))
            code = parse_qs(url.query).get("code", [""])[0]
            document = DOCUMENTS.get(code)
            found = document and (document["host"], document["client"]) == (host, client)
            if url.path == "/document" and not found:
                self.page(f'<p class="error">No document found.</p>{search}')
            elif url.path == "/document":
                link = f'<p><a href="/download?code={html.escape(code)}">Download document</a></p>'
                self.page(link + search)
            elif url.path == "/download" and found:
                self.send_response(200)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Disposition", f'attachment; filename="{code}.txt"')
                self.end_headers()
                self.wfile.write(document["text"].encode())
            else:
                self.page(search)

        def log_message(self, *args) -> None:
            pass

    return Handler


def start() -> list[ThreadingHTTPServer]:
    servers = []
    for host, portal in PORTALS.items():
        port = urlparse(portal["url"]).port
        server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(host))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        servers.append(server)
        print(f"{portal['name']}: {portal['url']}", flush=True)
    return servers


if __name__ == "__main__":
    start()
    print("Portals are running. Press Ctrl+C to stop.", flush=True)
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass
