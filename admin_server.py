"""Owner panel and website server for M Powered Life.

Run from the project folder: python admin_server.py
Then open http://127.0.0.1:8765/admin
"""
from __future__ import annotations

import json
import re
import secrets
import sys
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "cook"))
import cms  # noqa: E402

ADMIN = ROOT / "admin"
HOST = "127.0.0.1"
PORT = 8765
DEFAULT_PASSWORD = "mpowered-owner"
MAX_JSON = 1_000_000
MAX_UPLOAD = 22 * 1024 * 1024

SESSIONS = {}
FAILS = []

TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".gif": "image/gif",
    ".webp": "image/webp",
    ".svg": "image/svg+xml",
    ".ico": "image/x-icon",
    ".tif": "image/tiff",
    ".tiff": "image/tiff",
    ".bmp": "image/bmp",
}
PUBLIC_SUFFIXES = {".html", ".css", ".js", ".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".ico"}


def too_many_failures():
    now = time.time()
    FAILS[:] = [stamp for stamp in FAILS if now - stamp < 600]
    return len(FAILS) >= 8


def session_ok(token):
    expiry = SESSIONS.get(token or "")
    if not expiry:
        return False
    if expiry < time.time():
        SESSIONS.pop(token, None)
        return False
    return True


def parse_multipart(body, content_type):
    match = re.search(r'boundary=("?)([^";]+)\1', content_type or "")
    if not match:
        raise ValueError("Choose a photo and try again.")
    marker = b"--" + match.group(2).encode("latin1", "ignore")
    fields = {}
    files = []
    for part in body.split(marker)[1:]:
        if part.startswith(b"--"):
            continue
        if part.startswith(b"\r\n"):
            part = part[2:]
        elif part.startswith(b"\n"):
            part = part[1:]
        header, sep, data = part.partition(b"\r\n\r\n")
        if not sep:
            header, sep, data = part.partition(b"\n\n")
        if not sep:
            continue
        if data.endswith(b"\r\n"):
            data = data[:-2]
        elif data.endswith(b"\n"):
            data = data[:-1]
        text = header.decode("utf-8", "replace")
        name = re.search(r'name="([^"]*)"', text)
        if not name:
            continue
        filename = re.search(r'filename="([^"]*)"', text)
        if filename and filename.group(1):
            files.append({"name": name.group(1), "filename": filename.group(1), "data": data})
        else:
            fields[name.group(1)] = data.decode("utf-8", "replace")
    return fields, files


class Handler(BaseHTTPRequestHandler):
    server_version = "MPoweredAdmin"

    def log_message(self, fmt, *args):
        request = args[0] if args else ""
        if isinstance(request, str) and request.startswith("GET /img/"):
            return
        super().log_message(fmt, *args)

    def do_GET(self):
        self.route("GET")

    def do_POST(self):
        self.route("POST")

    def do_PUT(self):
        self.route("PUT")

    def do_DELETE(self):
        self.route("DELETE")

    def route(self, method):
        try:
            path = unquote(urlparse(self.path).path)
            if path.startswith("/api/"):
                self.api(method, [part for part in path.split("/") if part])
                return
            if method != "GET":
                self.send_error(405)
                return
            self.static(path)
        except ValueError as error:
            self.send_json(400, {"error": str(error)})
        except RuntimeError as error:
            self.send_json(400, {"error": str(error)})
        except Exception:
            traceback.print_exc()
            self.send_json(500, {"error": "Something went wrong on the server."})

    def static(self, path):
        if path in ("/admin", "/admin/"):
            self.serve(ADMIN / "index.html", "no-store")
            return
        if path.startswith("/admin/"):
            name = path[len("/admin/"):]
            if name in {"admin.css", "admin.js"} and (ADMIN / name).is_file():
                self.serve(ADMIN / name, "no-store")
                return
            self.send_error(404)
            return
        file = self.public_file(path)
        if file is None:
            self.send_error(404)
            return
        cache = "no-cache" if file.suffix.lower() in {".html", ".css", ".js"} else "public, max-age=86400"
        self.serve(file, cache)

    def public_file(self, path):
        if path in ("", "/"):
            path = "/index.html"
        lowered = path.lower()
        if lowered.startswith(("/private_uploads", "/data", "/cook", "/admin_server.py")):
            return None
        if ".." in path:
            return None
        file = (ROOT / path.lstrip("/")).resolve()
        if not cms._inside(file, ROOT) or not file.is_file():
            return None
        if file.suffix.lower() not in PUBLIC_SUFFIXES:
            return None
        return file

    def serve(self, file, cache):
        data = file.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", TYPES.get(file.suffix.lower(), "application/octet-stream"))
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, code, obj, cookie=None):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if cookie is not None:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(data)

    def read_body(self, limit):
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length < 0 or length > limit:
            raise ValueError("That upload is too large.")
        return self.rfile.read(length) if length else b""

    def read_json(self):
        raw = self.read_body(MAX_JSON)
        if not raw:
            return {}
        try:
            data = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError as error:
            raise ValueError("The form could not be read.") from error
        if not isinstance(data, dict):
            raise ValueError("The form could not be read.")
        return data

    def token(self):
        for part in self.headers.get("Cookie", "").split(";"):
            name, _, value = part.strip().partition("=")
            if name == "admin_session":
                return value
        return ""

    def require(self):
        if session_ok(self.token()):
            return True
        self.send_json(401, {"error": "Please sign in."})
        return False

    def api(self, method, parts):
        if method == "POST" and parts == ["api", "login"]:
            self.login()
            return
        if not self.require():
            return
        if method == "GET" and parts == ["api", "me"]:
            self.send_json(200, {"ok": True})
            return
        if method == "POST" and parts == ["api", "logout"]:
            SESSIONS.pop(self.token(), None)
            self.send_json(200, {"ok": True}, "admin_session=; HttpOnly; SameSite=Lax; Path=/; Max-Age=0")
            return
        if method == "GET" and parts == ["api", "site"]:
            self.send_json(200, cms.public_view())
            return
        if method == "PUT" and parts == ["api", "copy"]:
            self.send_json(200, cms.update_copy(self.read_json()))
            return
        if method == "POST" and parts == ["api", "password"]:
            body = self.read_json()
            cms.set_password(body.get("current", ""), body.get("next", ""))
            self.send_json(200, {"ok": True})
            return
        if len(parts) < 2:
            self.send_json(404, {"error": "That action is not available."})
            return
        if parts[1] == "offers":
            self.offers(method, parts)
            return
        if parts[1] == "retreats":
            self.retreats(method, parts)
            return
        if parts[1] == "photos":
            self.site_photos(method, parts)
            return
        self.send_json(404, {"error": "That action is not available."})

    def offers(self, method, parts):
        if parts[:2] != ["api", "offers"]:
            return
        if method == "POST" and len(parts) == 2:
            self.send_json(200, cms.add_offer(self.read_json()))
            return
        if len(parts) == 3 and cms.OFFER_RE.match(parts[2]):
            if method == "PUT":
                self.send_json(200, cms.update_offer(parts[2], self.read_json()))
                return
            if method == "DELETE":
                self.send_json(200, cms.delete_offer(parts[2]))
                return
        if method == "POST" and len(parts) == 4 and parts[3] == "move" and cms.OFFER_RE.match(parts[2]):
            self.send_json(200, cms.move_offer(parts[2], int(self.read_json().get("direction", 0))))
            return
        self.send_json(404, {"error": "That action is not available."})

    def retreats(self, method, parts):
        if parts[:2] != ["api", "retreats"]:
            return
        if method == "POST" and len(parts) == 2:
            self.send_json(200, cms.add_retreat(self.read_json().get("title", "")))
            return
        if len(parts) >= 3 and not cms.ID_RE.match(parts[2]):
            raise ValueError("Unknown retreat.")
        if len(parts) == 3:
            if method == "PUT":
                self.send_json(200, cms.update_retreat(parts[2], self.read_json().get("title", "")))
                return
            if method == "DELETE":
                self.send_json(200, cms.delete_retreat(parts[2]))
                return
        if method == "POST" and len(parts) == 4 and parts[3] == "move":
            self.send_json(200, cms.move_retreat(parts[2], int(self.read_json().get("direction", 0))))
            return
        if method == "POST" and len(parts) == 4 and parts[3] == "photos":
            _fields, files = parse_multipart(self.read_body(MAX_UPLOAD), self.headers.get("Content-Type", ""))
            if not files:
                raise ValueError("Choose a photo first.")
            view = None
            for item in files:
                view = cms.add_photo(parts[2], item["filename"], item["data"])
            self.send_json(200, view)
            return
        if method == "POST" and len(parts) == 4 and parts[3] == "publish-all":
            self.send_json(200, cms.publish_all(parts[2]))
            return
        if len(parts) == 5 and parts[3] == "photos" and method == "GET" and parts[4].endswith("preview"):
            pass
        if len(parts) >= 5 and parts[3] == "photos":
            photo_id = parts[4]
            if method == "GET" and len(parts) == 6 and parts[5] == "preview":
                file = cms.preview_path(parts[2], photo_id)
                self.serve(file, "private, no-store")
                return
            if method == "PUT" and len(parts) == 5:
                self.send_json(200, cms.update_photo_alt(parts[2], photo_id, self.read_json().get("alt", "")))
                return
            if method == "DELETE" and len(parts) == 5:
                self.send_json(200, cms.delete_photo(parts[2], photo_id))
                return
            if method == "POST" and len(parts) == 6 and parts[5] == "publish":
                body = self.read_json()
                alt = body.get("alt") if "alt" in body else None
                self.send_json(200, cms.publish_photo(parts[2], photo_id, alt))
                return
            if method == "POST" and len(parts) == 6 and parts[5] == "unpublish":
                self.send_json(200, cms.unpublish_photo(parts[2], photo_id))
                return
        self.send_json(404, {"error": "That action is not available."})

    def site_photos(self, method, parts):
        if method != "POST" or len(parts) != 3:
            self.send_json(404, {"error": "That action is not available."})
            return
        _fields, files = parse_multipart(self.read_body(MAX_UPLOAD), self.headers.get("Content-Type", ""))
        if not files:
            raise ValueError("Choose a photo first.")
        self.send_json(200, cms.replace_site_photo(parts[2], files[0]["data"]))

    def login(self):
        if too_many_failures():
            self.send_json(429, {"error": "Too many tries. Wait a few minutes and try again."})
            return
        password = self.read_json().get("password", "")
        if not cms.check_password(password):
            FAILS.append(time.time())
            self.send_json(401, {"error": "That password is not right."})
            return
        token = secrets.token_urlsafe(32)
        SESSIONS[token] = time.time() + 14 * 24 * 3600
        cookie = f"admin_session={token}; HttpOnly; SameSite=Lax; Path=/; Max-Age=1209600"
        self.send_json(200, {"ok": True}, cookie)


def main():
    created = cms.ensure_auth(DEFAULT_PASSWORD)
    cms.apply_all()
    if cms.Image is None:
        print("Pillow is not installed, so photo publishing will fail until you run:")
        print("  python -m pip install -r requirements.txt")
    try:
        server = ThreadingHTTPServer((HOST, PORT), Handler)
    except OSError as error:
        print(f"Could not start on {HOST}:{PORT} ({error}).")
        print("Close the other program using that port and run this again.")
        return 1
    print(f"Website:     http://{HOST}:{PORT}/")
    print(f"Owner panel: http://{HOST}:{PORT}/admin")
    if created:
        print(f"First password: {DEFAULT_PASSWORD}")
        print("Change it in the panel after you sign in.")
    else:
        print("Sign in with the owner password.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
