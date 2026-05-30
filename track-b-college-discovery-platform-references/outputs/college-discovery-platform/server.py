import hashlib
import hmac
import json
import os
import secrets
import sqlite3
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(BASE_DIR, "college_compass.db")
STATIC_DIR = os.path.join(BASE_DIR, "static")
SESSIONS = {}


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def unpack(value, fallback):
    try:
        return json.loads(value)
    except (TypeError, json.JSONDecodeError):
        return fallback


def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 120000)
    return f"{salt}${digest.hex()}"


def password_ok(password, stored):
    try:
        salt, expected = stored.split("$", 1)
    except ValueError:
        return False
    return hmac.compare_digest(password_hash(password, salt).split("$", 1)[1], expected)


def summary(row, saved=False):
    return {
        "id": row["id"],
        "name": row["name"],
        "slug": row["slug"],
        "city": row["city"],
        "state": row["state"],
        "location": f"{row['city']}, {row['state']}",
        "type": row["type"],
        "programs": unpack(row["programs"], []),
        "fees": row["fees"],
        "rating": row["rating"],
        "avgPackage": row["avg_package"],
        "highestPackage": row["highest_package"],
        "image": row["image"],
        "overview": row["overview"],
        "saved": saved,
    }


class App(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def send_json(self, payload, status=200):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_body(self):
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length).decode()) if length else {}

    def user_id(self):
        token = self.headers.get("Authorization", "").replace("Bearer ", "").strip()
        return SESSIONS.get(token)

    def require_user(self):
        user_id = self.user_id()
        if not user_id:
            raise PermissionError("Sign in required.")
        return user_id

    def do_GET(self):
        parsed = urlparse(self.path)
        if not parsed.path.startswith("/api/"):
            return super().do_GET()
        try:
            self.get_api(parsed)
        except ValueError as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except PermissionError as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.UNAUTHORIZED)
        except Exception as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def do_POST(self):
        try:
            self.post_api(urlparse(self.path))
        except ValueError as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except PermissionError as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.UNAUTHORIZED)
        except Exception as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def do_DELETE(self):
        try:
            parsed = urlparse(self.path)
            if parsed.path.startswith("/api/saved/"):
                user_id = self.require_user()
                college_id = int(parsed.path.rsplit("/", 1)[-1])
                with connect() as conn:
                    conn.execute("DELETE FROM saved_colleges WHERE user_id = ? AND college_id = ?", (user_id, college_id))
                    conn.commit()
                self.send_json({"saved": False})
            else:
                self.send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)
        except PermissionError as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.UNAUTHORIZED)

    def get_api(self, parsed):
        path = parsed.path
        if path == "/api/health":
            return self.send_json({"ok": True})
        if path == "/api/me":
            return self.me()
        if path == "/api/filters":
            return self.filters()
        if path == "/api/colleges":
            return self.colleges(parsed)
        if path.startswith("/api/colleges/"):
            return self.college(unquote(path.rsplit("/", 1)[-1]))
        if path == "/api/compare":
            return self.compare(parsed)
        if path == "/api/predict":
            return self.predict(parsed)
        if path == "/api/saved":
            return self.saved()
        self.send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)

    def post_api(self, parsed):
        routes = {
            "/api/auth/signup": self.signup,
            "/api/auth/login": self.login,
            "/api/saved": self.save_college,
            "/api/comparisons": self.save_comparison,
        }
        handler = routes.get(parsed.path)
        if not handler:
            return self.send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)
        return handler()

    def me(self):
        user_id = self.user_id()
        if not user_id:
            return self.send_json({"user": None})
        with connect() as conn:
            row = conn.execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,)).fetchone()
        self.send_json({"user": dict(row) if row else None})

    def filters(self):
        with connect() as conn:
            rows = conn.execute("SELECT programs, city, state, type FROM colleges").fetchall()
            exams = conn.execute("SELECT DISTINCT exam FROM cutoffs ORDER BY exam").fetchall()
        self.send_json(
            {
                "programs": sorted({p for row in rows for p in unpack(row["programs"], [])}),
                "states": sorted({row["state"] for row in rows}),
                "types": sorted({row["type"] for row in rows}),
                "exams": [row["exam"] for row in exams],
            }
        )

    def colleges(self, parsed):
        q = parse_qs(parsed.query)
        page = max(1, int(q.get("page", ["1"])[0] or 1))
        size = min(12, max(3, int(q.get("pageSize", ["6"])[0] or 6)))
        clauses, params = [], []
        search = q.get("search", [""])[0].strip().lower()
        if search:
            clauses.append("(lower(name) LIKE ? OR lower(city) LIKE ? OR lower(state) LIKE ?)")
            params += [f"%{search}%"] * 3
        for key, column in [("state", "state"), ("type", "type")]:
            value = q.get(key, [""])[0].strip()
            if value:
                clauses.append(f"{column} = ?")
                params.append(value)
        program = q.get("program", [""])[0].strip()
        if program:
            clauses.append("programs LIKE ?")
            params.append(f"%{program}%")
        if q.get("maxFee", [""])[0]:
            clauses.append("fees <= ?")
            params.append(int(q["maxFee"][0]))
        if q.get("minRating", [""])[0]:
            clauses.append("rating >= ?")
            params.append(float(q["minRating"][0]))
        where = "WHERE " + " AND ".join(clauses) if clauses else ""
        sort = q.get("sort", ["rating_desc"])[0]
        order = {"fees_asc": "fees ASC", "fees_desc": "fees DESC", "package_desc": "avg_package DESC"}.get(sort, "rating DESC")
        user_id = self.user_id()
        with connect() as conn:
            total = conn.execute(f"SELECT COUNT(*) total FROM colleges {where}", params).fetchone()["total"]
            rows = conn.execute(f"SELECT * FROM colleges {where} ORDER BY {order}, name ASC LIMIT ? OFFSET ?", params + [size, (page - 1) * size]).fetchall()
            saved = set()
            if user_id:
                saved = {r["college_id"] for r in conn.execute("SELECT college_id FROM saved_colleges WHERE user_id = ?", (user_id,))}
        self.send_json({"items": [summary(row, row["id"] in saved) for row in rows], "page": page, "pageSize": size, "total": total, "totalPages": max(1, (total + size - 1) // size)})

    def college(self, slug_or_id):
        with connect() as conn:
            row = conn.execute("SELECT * FROM colleges WHERE slug = ? OR id = ?", (slug_or_id, int(slug_or_id) if slug_or_id.isdigit() else -1)).fetchone()
            if not row:
                return self.send_json({"error": "College not found"}, HTTPStatus.NOT_FOUND)
            college = summary(row)
            college["highlights"] = unpack(row["highlights"], [])
            college["courses"] = [dict(r) for r in conn.execute("SELECT name, duration, seats, fees FROM courses WHERE college_id = ?", (row["id"],))]
            college["reviews"] = [dict(r) for r in conn.execute("SELECT author, rating, text FROM reviews WHERE college_id = ?", (row["id"],))]
            college["cutoffs"] = [dict(r) for r in conn.execute("SELECT exam, closing_rank FROM cutoffs WHERE college_id = ? ORDER BY exam", (row["id"],))]
            if self.user_id():
                college["saved"] = bool(conn.execute("SELECT 1 FROM saved_colleges WHERE user_id = ? AND college_id = ?", (self.user_id(), row["id"])).fetchone())
        self.send_json({"college": college})

    def compare(self, parsed):
        ids = [int(x) for x in parse_qs(parsed.query).get("ids", [""])[0].split(",") if x.isdigit()][:3]
        if not ids:
            return self.send_json({"items": []})
        placeholders = ",".join("?" for _ in ids)
        with connect() as conn:
            rows = conn.execute(f"SELECT * FROM colleges WHERE id IN ({placeholders})", ids).fetchall()
        by_id = {row["id"]: summary(row) for row in rows}
        self.send_json({"items": [by_id[i] for i in ids if i in by_id]})

    def predict(self, parsed):
        q = parse_qs(parsed.query)
        exam, rank = q.get("exam", [""])[0].strip(), int(q.get("rank", ["0"])[0] or 0)
        if not exam or rank <= 0:
            raise ValueError("Exam and rank are required.")
        sql = """
            SELECT colleges.*, cutoffs.closing_rank FROM cutoffs
            JOIN colleges ON colleges.id = cutoffs.college_id
            WHERE cutoffs.exam = ?
            ORDER BY CASE WHEN cutoffs.closing_rank >= ? THEN 0 ELSE 1 END,
                     ABS(cutoffs.closing_rank - ?) ASC
            LIMIT 8
        """
        with connect() as conn:
            rows = conn.execute(sql, (exam, rank, rank)).fetchall()
        items = []
        for row in rows:
            item = summary(row)
            item["closingRank"] = row["closing_rank"]
            item["matchType"] = "Likely" if row["closing_rank"] >= rank else "Reach"
            items.append(item)
        self.send_json({"items": items})

    def signup(self):
        data = self.read_body()
        name, email, password = data.get("name", "").strip(), data.get("email", "").strip().lower(), data.get("password", "")
        if len(name) < 2 or "@" not in email or len(password) < 6:
            raise ValueError("Enter a name, valid email, and 6+ character password.")
        with connect() as conn:
            try:
                cur = conn.execute("INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)", (name, email, password_hash(password)))
                conn.commit()
            except sqlite3.IntegrityError:
                raise ValueError("Email already exists.")
        return self.issue_session(cur.lastrowid, name, email, HTTPStatus.CREATED)

    def login(self):
        data = self.read_body()
        with connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE email = ?", (data.get("email", "").strip().lower(),)).fetchone()
        if not row or not password_ok(data.get("password", ""), row["password_hash"]):
            raise PermissionError("Invalid email or password.")
        return self.issue_session(row["id"], row["name"], row["email"])

    def issue_session(self, user_id, name, email, status=200):
        token = secrets.token_urlsafe(32)
        SESSIONS[token] = user_id
        self.send_json({"token": token, "user": {"id": user_id, "name": name, "email": email}}, status)

    def saved(self):
        user_id = self.require_user()
        with connect() as conn:
            rows = conn.execute("SELECT colleges.* FROM saved_colleges JOIN colleges ON colleges.id = saved_colleges.college_id WHERE user_id = ? ORDER BY saved_colleges.created_at DESC", (user_id,)).fetchall()
            comps = conn.execute("SELECT id, college_ids, created_at FROM saved_comparisons WHERE user_id = ? ORDER BY created_at DESC", (user_id,)).fetchall()
        self.send_json({"colleges": [summary(row, True) for row in rows], "comparisons": [{"id": row["id"], "collegeIds": unpack(row["college_ids"], []), "createdAt": row["created_at"]} for row in comps]})

    def save_college(self):
        user_id = self.require_user()
        college_id = int(self.read_body().get("collegeId", 0))
        with connect() as conn:
            conn.execute("INSERT OR IGNORE INTO saved_colleges (user_id, college_id) VALUES (?, ?)", (user_id, college_id))
            conn.commit()
        self.send_json({"saved": True})

    def save_comparison(self):
        user_id = self.require_user()
        ids = [int(x) for x in self.read_body().get("collegeIds", [])][:3]
        if len(ids) < 2:
            raise ValueError("Choose at least two colleges.")
        with connect() as conn:
            conn.execute("INSERT INTO saved_comparisons (user_id, college_ids) VALUES (?, ?)", (user_id, json.dumps(ids)))
            conn.commit()
        self.send_json({"saved": True}, HTTPStatus.CREATED)


if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        import seed

        seed.main()
    server = ThreadingHTTPServer(("localhost", 8000), App)
    print("College Compass running at http://localhost:8000")
    server.serve_forever()
