#!/usr/bin/env python3
"""Lightweight password login + comments API for the WUSI321 blog.

Uses only Python's standard library + SQLite. Designed to run behind an HTTPS
tunnel or reverse proxy on a small server.

Environment variables are read from .env next to this file (if present).
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

BASE_DIR = Path(__file__).resolve().parent


def load_env_file(path: Path) -> None:
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        if key:
            os.environ.setdefault(key, value)


load_env_file(BASE_DIR / ".env")

HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8787"))

_db_env = os.environ.get("DB_PATH")
DB_PATH = Path(_db_env) if _db_env else BASE_DIR / "data" / "blog.db"
if not DB_PATH.is_absolute():
    DB_PATH = BASE_DIR / DB_PATH

ALLOWED_ORIGINS = {
    origin.strip().rstrip("/")
    for origin in os.environ.get(
        "ALLOWED_ORIGINS",
        "https://wusi321.dpdns.org,https://scunf.github.io,http://localhost:4173,http://localhost:4859",
    ).split(",")
    if origin.strip()
}

SESSION_TTL_SECONDS = int(float(os.environ.get("SESSION_TTL_DAYS", "30")) * 86400)
MAX_BODY_BYTES = 32 * 1024
MAX_COMMENT_LENGTH = int(os.environ.get("MAX_COMMENT_LENGTH", "2000"))
MAX_THREAD_TITLE_LENGTH = 80
MAX_THREAD_CONTENT_LENGTH = 5000
MAX_REPLY_LENGTH = 2000
MAX_ANNOUNCEMENT_TITLE_LENGTH = 80
MAX_ANNOUNCEMENT_CONTENT_LENGTH = 5000
USERNAME_RE = re.compile(r"^[A-Za-z0-9_\-\u4e00-\u9fff]{2,24}$")

DB_WRITE_LOCK = threading.Lock()
RATE_LOCK = threading.Lock()
RATE_BUCKETS: dict[str, list[float]] = {}


def db_connect() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 10000")
    return conn


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = db_connect()
    try:
        conn.executescript(
            """
            PRAGMA journal_mode = WAL;
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'admin')),
                created_at INTEGER NOT NULL,
                updated_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sessions (
                token_hash TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                created_at INTEGER NOT NULL,
                expires_at INTEGER NOT NULL,
                last_used_at INTEGER NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                page_path TEXT NOT NULL,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                parent_id INTEGER REFERENCES comments(id) ON DELETE SET NULL,
                content TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'visible' CHECK (status IN ('visible', 'deleted')),
                created_at INTEGER NOT NULL,
                updated_at INTEGER NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_comments_page ON comments(page_path, created_at);
            CREATE INDEX IF NOT EXISTS idx_comments_parent ON comments(parent_id);
            CREATE TABLE IF NOT EXISTS community_threads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'visible' CHECK (status IN ('visible', 'deleted')),
                created_at INTEGER NOT NULL,
                updated_at INTEGER NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_community_threads_activity ON community_threads(status, updated_at);
            CREATE TABLE IF NOT EXISTS community_replies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                thread_id INTEGER NOT NULL REFERENCES community_threads(id) ON DELETE CASCADE,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                content TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'visible' CHECK (status IN ('visible', 'deleted')),
                created_at INTEGER NOT NULL,
                updated_at INTEGER NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_community_replies_thread ON community_replies(thread_id, created_at);
            CREATE TABLE IF NOT EXISTS announcements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                pinned INTEGER NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'visible' CHECK (status IN ('visible', 'deleted')),
                created_at INTEGER NOT NULL,
                updated_at INTEGER NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_announcements_visibility ON announcements(status, pinned, created_at);
            """
        )
        conn.commit()
    finally:
        conn.close()
    try:
        os.chmod(DB_PATH, 0o600)
    except OSError:
        pass


# ---------------------------------------------------------------------------
# Passwords / sessions
# ---------------------------------------------------------------------------

def hash_password(password: str) -> str:
    salt = os.urandom(16)
    n, r, p = 2 ** 14, 8, 1
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=n,
        r=r,
        p=p,
        dklen=32,
        maxmem=64 * 1024 * 1024,
    )
    return f"scrypt${n}${r}${p}${salt.hex()}${derived.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        scheme, n, r, p, salt_hex, expected_hex = stored.split("$")
        if scheme != "scrypt":
            return False
        derived = hashlib.scrypt(
            password.encode("utf-8"),
            salt=bytes.fromhex(salt_hex),
            n=int(n),
            r=int(r),
            p=int(p),
            dklen=32,
            maxmem=64 * 1024 * 1024,
        )
        return hmac.compare_digest(derived.hex(), expected_hex)
    except (ValueError, TypeError):
        return False


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_session(conn: sqlite3.Connection, user_id: int) -> str:
    now = int(time.time())
    token = secrets.token_urlsafe(32)
    conn.execute(
        "INSERT INTO sessions (token_hash, user_id, created_at, expires_at, last_used_at) VALUES (?, ?, ?, ?, ?)",
        (token_hash(token), user_id, now, now + SESSION_TTL_SECONDS, now),
    )
    conn.execute("DELETE FROM sessions WHERE expires_at < ?", (now,))
    return token


def seed_admin_if_needed() -> None:
    username = os.environ.get("ADMIN_USERNAME", "").strip()
    password = os.environ.get("ADMIN_PASSWORD", "")
    if not username or not password:
        return
    conn = db_connect()
    try:
        row = conn.execute("SELECT id FROM users WHERE username = ? COLLATE NOCASE", (username,)).fetchone()
        if row is None:
            now = int(time.time())
            with DB_WRITE_LOCK:
                conn.execute(
                    "INSERT INTO users (username, password_hash, role, created_at, updated_at) VALUES (?, ?, 'admin', ?, ?)",
                    (username, hash_password(password), now, now),
                )
                conn.commit()
            print(f"[init] admin user '{username}' created", flush=True)
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Rate limiting
# ---------------------------------------------------------------------------

def rate_allow(key: str, limit: int, window_seconds: int) -> bool:
    now = time.time()
    with RATE_LOCK:
        bucket = RATE_BUCKETS.get(key)
        if bucket is None:
            bucket = []
            RATE_BUCKETS[key] = bucket
        cutoff = now - window_seconds
        while bucket and bucket[0] <= cutoff:
            bucket.pop(0)
        if len(bucket) >= limit:
            return False
        bucket.append(now)
        if len(RATE_BUCKETS) > 5000:
            for old_key in list(RATE_BUCKETS):
                old_bucket = RATE_BUCKETS[old_key]
                if not old_bucket or old_bucket[-1] <= now - 86400:
                    RATE_BUCKETS.pop(old_key, None)
        return True


# ---------------------------------------------------------------------------
# HTTP API
# ---------------------------------------------------------------------------

class ApiError(Exception):
    def __init__(self, status: int, message: str, headers: dict[str, str] | None = None):
        super().__init__(message)
        self.status = status
        self.message = message
        self.headers = headers or {}


def public_user(user: sqlite3.Row | dict) -> dict:
    return {"id": user["id"], "username": user["username"], "role": user["role"]}


def normalize_page_path(raw) -> str:
    if not isinstance(raw, str):
        raise ApiError(400, "页面路径无效")
    path = raw.strip().split("?", 1)[0].split("#", 1)[0]
    if not path.startswith("/"):
        raise ApiError(400, "页面路径必须以 / 开头")
    if len(path) > 300 or any(ord(ch) < 32 for ch in path):
        raise ApiError(400, "页面路径无效")
    if len(path) > 1:
        path = path.rstrip("/") or "/"
    return path


def comment_payload(row: sqlite3.Row) -> dict:
    deleted = row["status"] == "deleted"
    return {
        "id": row["id"],
        "parent_id": row["parent_id"],
        "content": "" if deleted else row["content"],
        "status": row["status"],
        "deleted": deleted,
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "user": {"id": row["user_id"], "username": row["username"], "role": row["role"]},
    }


COMMENT_SELECT = """
    SELECT c.id, c.parent_id, c.content, c.status, c.created_at, c.updated_at,
           u.id AS user_id, u.username, u.role
    FROM comments c
    JOIN users u ON u.id = c.user_id
"""

THREAD_SELECT = """
    SELECT t.id, t.title, t.content, t.created_at, t.updated_at,
           u.id AS user_id, u.username, u.role,
           (SELECT COUNT(*) FROM community_replies r
             WHERE r.thread_id = t.id AND r.status = 'visible') AS reply_count
    FROM community_threads t
    JOIN users u ON u.id = t.user_id
"""

REPLY_SELECT = """
    SELECT r.id, r.thread_id, r.content, r.status, r.created_at, r.updated_at,
           u.id AS user_id, u.username, u.role
    FROM community_replies r
    JOIN users u ON u.id = r.user_id
"""

ANNOUNCEMENT_SELECT = """
    SELECT a.id, a.title, a.content, a.pinned, a.status, a.created_at, a.updated_at,
           u.id AS user_id, u.username, u.role
    FROM announcements a
    JOIN users u ON u.id = a.user_id
"""


def clean_title(raw, label: str = "标题", max_length: int = MAX_THREAD_TITLE_LENGTH) -> str:
    if not isinstance(raw, str):
        raise ApiError(400, f"{label}无效")
    title = " ".join(raw.split())
    if len(title) < 2 or len(title) > max_length:
        raise ApiError(400, f"{label}需为 2–{max_length} 个字符")
    if "\x00" in title:
        raise ApiError(400, f"{label}包含无效字符")
    return title


def clean_multiline(raw, max_length: int, label: str) -> str:
    if not isinstance(raw, str):
        raise ApiError(400, f"{label}无效")
    content = raw.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not content:
        raise ApiError(400, f"{label}不能为空")
    if len(content) > max_length:
        raise ApiError(400, f"{label}最多 {max_length} 个字符")
    if "\x00" in content:
        raise ApiError(400, f"{label}包含无效字符")
    return content


def thread_payload(row: sqlite3.Row, include_content: bool = False) -> dict:
    content = row["content"]
    payload = {
        "id": row["id"],
        "title": row["title"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "reply_count": row["reply_count"],
        "user": {"id": row["user_id"], "username": row["username"], "role": row["role"]},
    }
    if include_content:
        payload["content"] = content
    else:
        excerpt = " ".join(content.split())
        if len(excerpt) > 140:
            excerpt = excerpt[:140].rstrip() + "…"
        payload["excerpt"] = excerpt
    return payload


def reply_payload(row: sqlite3.Row) -> dict:
    deleted = row["status"] == "deleted"
    return {
        "id": row["id"],
        "thread_id": row["thread_id"],
        "content": "" if deleted else row["content"],
        "status": row["status"],
        "deleted": deleted,
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "user": {"id": row["user_id"], "username": row["username"], "role": row["role"]},
    }


def announcement_payload(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "content": row["content"],
        "pinned": bool(row["pinned"]),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "user": {"id": row["user_id"], "username": row["username"], "role": row["role"]},
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "WusiBlogComments/1.0"
    sys_version = ""
    protocol_version = "HTTP/1.1"

    # -- low-level helpers -------------------------------------------------

    def log_message(self, fmt, *args):  # noqa: A003
        sys.stderr.write("%s %s\n" % (self.log_date_time_string(), fmt % args))

    def _origin(self) -> str:
        return (self.headers.get("Origin") or "").strip().rstrip("/")

    def _origin_allowed(self) -> bool:
        origin = self._origin()
        return bool(origin) and origin in ALLOWED_ORIGINS

    def _cors_headers(self) -> None:
        if self._origin_allowed():
            self.send_header("Access-Control-Allow-Origin", self._origin())
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
            self.send_header("Access-Control-Max-Age", "86400")

    def _send_json(self, status: int, payload: dict, extra_headers: dict[str, str] | None = None) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self._cors_headers()
        for key, value in (extra_headers or {}).items():
            self.send_header(key, value)
        if self.close_connection:
            self.send_header("Connection", "close")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _read_body(self) -> bytes:
        if getattr(self, "_body_loaded", False):
            return self._request_body
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            self.close_connection = True
            raise ApiError(400, "请求长度无效")
        if length < 0 or length > MAX_BODY_BYTES:
            self.close_connection = True
            raise ApiError(413, "请求体过大")
        self._request_body = self.rfile.read(length) if length else b""
        self._body_loaded = True
        return self._request_body

    def _read_json(self) -> dict:
        raw = self._read_body()
        if not raw:
            return {}
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ApiError(400, "请求体不是合法的 JSON")
        if not isinstance(data, dict):
            raise ApiError(400, "请求体必须是对象")
        return data

    def _client_ip(self) -> str:
        forwarded = (
            self.headers.get("X-Forwarded-For")
            or self.headers.get("X-Real-IP")
            or self.headers.get("CF-Connecting-IP")
        )
        if forwarded:
            return forwarded.split(",", 1)[0].strip()
        return self.client_address[0]

    def _bearer(self, conn: sqlite3.Connection) -> dict | None:
        header = self.headers.get("Authorization") or ""
        if not header.lower().startswith("bearer "):
            return None
        token = header[7:].strip()
        if not token or len(token) > 256:
            return None
        th = token_hash(token)
        row = conn.execute(
            "SELECT u.id, u.username, u.role, s.expires_at FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token_hash = ?",
            (th,),
        ).fetchone()
        if row is None:
            return None
        if row["expires_at"] < time.time():
            with DB_WRITE_LOCK:
                conn.execute("DELETE FROM sessions WHERE token_hash = ?", (th,))
                conn.commit()
            return None
        return {
            "id": row["id"],
            "username": row["username"],
            "role": row["role"],
            "session_hash": th,
        }

    def _require_user(self, conn: sqlite3.Connection) -> dict:
        user = self._bearer(conn)
        if user is None:
            raise ApiError(401, "请先登录")
        return user

    # -- HTTP methods ------------------------------------------------------

    def do_OPTIONS(self):  # noqa: N802
        self.send_response(204)
        self.send_header("Content-Length", "0")
        self._cors_headers()
        self.end_headers()

    def do_GET(self):  # noqa: N802
        self._handle("GET")

    def do_POST(self):  # noqa: N802
        self._handle("POST")

    def do_DELETE(self):  # noqa: N802
        self._handle("DELETE")

    def _handle(self, method: str) -> None:
        # One Handler instance serves multiple keep-alive requests.
        self._request_body = b""
        self._body_loaded = False
        parsed = urlsplit(self.path)
        path = parsed.path.rstrip("/") or "/"
        conn = db_connect()
        try:
            # Consume the request body before any auth/validation error can be
            # raised. Otherwise the unread bytes would be parsed as the next
            # HTTP request on a keep-alive connection.
            if method == "POST" or self.headers.get("Content-Length"):
                self._read_body()
            if method == "GET" and path == "/":
                self._send_json(
                    200,
                    {
                        "service": "wusi-blog-comments",
                        "version": "1.0",
                        "health": "/api/health",
                    },
                )
                return
            if method == "GET" and path == "/api/health":
                conn.execute("SELECT 1").fetchone()
                self._send_json(200, {"ok": True, "service": "wusi-blog-comments", "time": int(time.time())})
                return
            if method == "POST" and path == "/api/auth/register":
                self._register(conn)
                return
            if method == "POST" and path == "/api/auth/login":
                self._login(conn)
                return
            if method == "POST" and path == "/api/auth/logout":
                self._logout(conn)
                return
            if method == "GET" and path == "/api/auth/me":
                user = self._require_user(conn)
                self._send_json(200, {"user": public_user(user)})
                return
            if method == "POST" and path == "/api/auth/password":
                self._change_password(conn)
                return
            if method == "GET" and path == "/api/comments":
                self._list_comments(conn, parsed.query)
                return
            if method == "POST" and path == "/api/comments":
                self._create_comment(conn)
                return
            if path.startswith("/api/comments/"):
                tail = path[len("/api/comments/"):]
                if method == "DELETE" and tail.isdigit():
                    self._delete_comment(conn, int(tail))
                    return
            if method == "GET" and path == "/api/community":
                self._community_overview(conn)
                return
            if method == "POST" and path == "/api/community/threads":
                self._create_thread(conn)
                return
            if path.startswith("/api/community/threads/"):
                tail = path[len("/api/community/threads/"):]
                parts = tail.split("/")
                if len(parts) == 1 and parts[0].isdigit():
                    if method == "GET":
                        self._get_thread(conn, int(parts[0]))
                        return
                    if method == "DELETE":
                        self._delete_thread(conn, int(parts[0]))
                        return
                if (
                    len(parts) == 2
                    and parts[0].isdigit()
                    and parts[1] == "replies"
                    and method == "POST"
                ):
                    self._create_reply(conn, int(parts[0]))
                    return
            if path.startswith("/api/community/replies/") and method == "DELETE":
                tail = path[len("/api/community/replies/"):]
                if tail.isdigit():
                    self._delete_reply(conn, int(tail))
                    return
            if method == "POST" and path == "/api/community/announcements":
                self._create_announcement(conn)
                return
            if path.startswith("/api/community/announcements/") and method == "DELETE":
                tail = path[len("/api/community/announcements/"):]
                if tail.isdigit():
                    self._delete_announcement(conn, int(tail))
                    return
            raise ApiError(404, "接口不存在")
        except ApiError as exc:
            self._send_json(exc.status, {"error": exc.message}, exc.headers)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception:  # pragma: no cover - defensive
            traceback.print_exc()
            try:
                self._send_json(500, {"error": "服务器内部错误"})
            except Exception:
                pass
        finally:
            conn.close()

    # -- auth endpoints ----------------------------------------------------

    def _register(self, conn: sqlite3.Connection) -> None:
        data = self._read_json()
        username = str(data.get("username") or "").strip()
        password = data.get("password")
        if not USERNAME_RE.fullmatch(username):
            raise ApiError(400, "用户名需为 2–24 位中文、字母、数字、下划线或连字符")
        if not isinstance(password, str) or not (8 <= len(password) <= 128):
            raise ApiError(400, "密码长度需为 8–128 位")
        if not rate_allow("register:ip:" + self._client_ip(), 5, 3600):
            raise ApiError(429, "注册太频繁，请稍后再试", {"Retry-After": "600"})
        now = int(time.time())
        password_hash = hash_password(password)
        with DB_WRITE_LOCK:
            try:
                cur = conn.execute(
                    "INSERT INTO users (username, password_hash, role, created_at, updated_at) VALUES (?, ?, 'user', ?, ?)",
                    (username, password_hash, now, now),
                )
                user_id = cur.lastrowid
                token = create_session(conn, user_id)
                conn.commit()
            except sqlite3.IntegrityError:
                conn.rollback()
                raise ApiError(409, "用户名已被使用")
        self._send_json(
            201,
            {"token": token, "user": {"id": user_id, "username": username, "role": "user"}},
        )

    def _login(self, conn: sqlite3.Connection) -> None:
        data = self._read_json()
        username = str(data.get("username") or "").strip()
        password = data.get("password")
        if not username or not isinstance(password, str):
            raise ApiError(400, "请输入用户名和密码")
        if not rate_allow("login:ip:" + self._client_ip(), 30, 600):
            raise ApiError(429, "登录尝试太频繁，请稍后再试", {"Retry-After": "600"})
        if not rate_allow("login:user:" + username.lower(), 12, 600):
            raise ApiError(429, "登录尝试太频繁，请稍后再试", {"Retry-After": "600"})
        row = conn.execute(
            "SELECT id, username, role, password_hash FROM users WHERE username = ? COLLATE NOCASE",
            (username,),
        ).fetchone()
        if row is None or not verify_password(password, row["password_hash"]):
            raise ApiError(401, "用户名或密码错误")
        with DB_WRITE_LOCK:
            token = create_session(conn, row["id"])
            conn.commit()
        self._send_json(
            200,
            {"token": token, "user": {"id": row["id"], "username": row["username"], "role": row["role"]}},
        )

    def _logout(self, conn: sqlite3.Connection) -> None:
        user = self._bearer(conn)
        if user is not None:
            with DB_WRITE_LOCK:
                conn.execute("DELETE FROM sessions WHERE token_hash = ?", (user["session_hash"],))
                conn.commit()
        self._send_json(200, {"ok": True})

    def _change_password(self, conn: sqlite3.Connection) -> None:
        user = self._require_user(conn)
        data = self._read_json()
        current = data.get("current_password")
        new = data.get("new_password")
        if not isinstance(current, str) or not isinstance(new, str):
            raise ApiError(400, "请输入当前密码和新密码")
        if not (8 <= len(new) <= 128):
            raise ApiError(400, "新密码长度需为 8–128 位")
        row = conn.execute("SELECT password_hash FROM users WHERE id = ?", (user["id"],)).fetchone()
        if row is None or not verify_password(current, row["password_hash"]):
            raise ApiError(401, "当前密码不正确")
        new_hash = hash_password(new)
        now = int(time.time())
        with DB_WRITE_LOCK:
            conn.execute("UPDATE users SET password_hash = ?, updated_at = ? WHERE id = ?", (new_hash, now, user["id"]))
            conn.execute(
                "DELETE FROM sessions WHERE user_id = ? AND token_hash != ?",
                (user["id"], user["session_hash"]),
            )
            conn.commit()
        self._send_json(200, {"ok": True, "message": "密码已更新"})

    # -- comment endpoints -------------------------------------------------

    def _list_comments(self, conn: sqlite3.Connection, query: str) -> None:
        values = parse_qs(query).get("path") or []
        path = normalize_page_path(values[0] if values else "")
        rows = conn.execute(
            COMMENT_SELECT + " WHERE c.page_path = ? ORDER BY c.created_at ASC, c.id ASC LIMIT 500",
            (path,),
        ).fetchall()
        comments = [comment_payload(row) for row in rows]
        visible = sum(1 for item in comments if item["status"] == "visible")
        self._send_json(200, {"comments": comments, "count": visible, "path": path})

    def _create_comment(self, conn: sqlite3.Connection) -> None:
        user = self._require_user(conn)
        data = self._read_json()
        path = normalize_page_path(data.get("path"))
        content = data.get("content")
        if not isinstance(content, str):
            raise ApiError(400, "评论内容无效")
        content = content.replace("\r\n", "\n").replace("\r", "\n").strip()
        if not content:
            raise ApiError(400, "评论内容不能为空")
        if len(content) > MAX_COMMENT_LENGTH:
            raise ApiError(400, f"评论最多 {MAX_COMMENT_LENGTH} 个字符")
        if "\x00" in content:
            raise ApiError(400, "评论内容包含无效字符")
        if not rate_allow("comment:user:minute:" + str(user["id"]), 6, 60):
            raise ApiError(429, "评论太频繁，请稍后再试", {"Retry-After": "60"})
        if not rate_allow("comment:user:hour:" + str(user["id"]), 120, 3600):
            raise ApiError(429, "今天已经评论很多了，请稍后再试", {"Retry-After": "3600"})

        parent_id = None
        raw_parent = data.get("parent_id")
        if raw_parent not in (None, ""):
            try:
                parent_id = int(raw_parent)
            except (TypeError, ValueError):
                raise ApiError(400, "回复目标无效")
            parent = conn.execute(
                "SELECT id, parent_id, page_path, status FROM comments WHERE id = ?",
                (parent_id,),
            ).fetchone()
            if parent is None or parent["page_path"] != path:
                raise ApiError(400, "要回复的评论不存在")
            if parent["status"] != "visible":
                raise ApiError(400, "该评论已删除，无法回复")
            # Keep threads one level deep: a reply to a reply joins the same thread.
            if parent["parent_id"] is not None:
                parent_id = parent["parent_id"]

        now = int(time.time())
        with DB_WRITE_LOCK:
            cur = conn.execute(
                "INSERT INTO comments (page_path, user_id, parent_id, content, status, created_at, updated_at) VALUES (?, ?, ?, ?, 'visible', ?, ?)",
                (path, user["id"], parent_id, content, now, now),
            )
            comment_id = cur.lastrowid
            conn.commit()
        row = conn.execute(COMMENT_SELECT + " WHERE c.id = ?", (comment_id,)).fetchone()
        self._send_json(201, {"comment": comment_payload(row)})

    def _delete_comment(self, conn: sqlite3.Connection, comment_id: int) -> None:
        user = self._require_user(conn)
        row = conn.execute("SELECT id, user_id, status FROM comments WHERE id = ?", (comment_id,)).fetchone()
        if row is None:
            raise ApiError(404, "评论不存在")
        if user["role"] != "admin" and row["user_id"] != user["id"]:
            raise ApiError(403, "只能删除自己的评论")
        if row["status"] == "visible":
            now = int(time.time())
            with DB_WRITE_LOCK:
                conn.execute(
                    "UPDATE comments SET status = 'deleted', content = '', updated_at = ? WHERE id = ?",
                    (now, comment_id),
                )
                conn.commit()
        self._send_json(200, {"ok": True, "id": comment_id})

    # -- community endpoints ------------------------------------------------

    def _community_overview(self, conn: sqlite3.Connection) -> None:
        announcement_rows = conn.execute(
            ANNOUNCEMENT_SELECT
            + " WHERE a.status = 'visible' ORDER BY a.pinned DESC, a.created_at DESC, a.id DESC LIMIT 20"
        ).fetchall()
        thread_rows = conn.execute(
            THREAD_SELECT
            + " WHERE t.status = 'visible' ORDER BY t.updated_at DESC, t.id DESC LIMIT 100"
        ).fetchall()
        stats = {
            "threads": conn.execute(
                "SELECT COUNT(*) AS n FROM community_threads WHERE status = 'visible'"
            ).fetchone()["n"],
            "replies": conn.execute(
                "SELECT COUNT(*) AS n FROM community_replies r JOIN community_threads t ON t.id = r.thread_id "
                "WHERE r.status = 'visible' AND t.status = 'visible'"
            ).fetchone()["n"],
            "announcements": conn.execute(
                "SELECT COUNT(*) AS n FROM announcements WHERE status = 'visible'"
            ).fetchone()["n"],
        }
        self._send_json(
            200,
            {
                "announcements": [announcement_payload(row) for row in announcement_rows],
                "threads": [thread_payload(row) for row in thread_rows],
                "stats": stats,
            },
        )

    def _get_thread(self, conn: sqlite3.Connection, thread_id: int) -> None:
        row = conn.execute(
            THREAD_SELECT + " WHERE t.id = ? AND t.status = 'visible'",
            (thread_id,),
        ).fetchone()
        if row is None:
            raise ApiError(404, "帖子不存在或已删除")
        reply_rows = conn.execute(
            REPLY_SELECT + " WHERE r.thread_id = ? ORDER BY r.created_at ASC, r.id ASC LIMIT 500",
            (thread_id,),
        ).fetchall()
        thread = thread_payload(row, include_content=True)
        thread["replies"] = [reply_payload(reply) for reply in reply_rows]
        self._send_json(200, {"thread": thread})

    def _create_thread(self, conn: sqlite3.Connection) -> None:
        user = self._require_user(conn)
        data = self._read_json()
        title = clean_title(data.get("title"))
        content = clean_multiline(data.get("content"), MAX_THREAD_CONTENT_LENGTH, "帖子内容")
        if not rate_allow("community:thread:short:" + str(user["id"]), 3, 300):
            raise ApiError(429, "发帖太频繁，请稍后再试", {"Retry-After": "300"})
        if not rate_allow("community:thread:hour:" + str(user["id"]), 30, 3600):
            raise ApiError(429, "发帖太频繁，请稍后再试", {"Retry-After": "3600"})
        now = int(time.time())
        with DB_WRITE_LOCK:
            cur = conn.execute(
                "INSERT INTO community_threads (user_id, title, content, status, created_at, updated_at) VALUES (?, ?, ?, 'visible', ?, ?)",
                (user["id"], title, content, now, now),
            )
            thread_id = cur.lastrowid
            conn.commit()
        self._send_json(201, {"thread": {"id": thread_id}})

    def _delete_thread(self, conn: sqlite3.Connection, thread_id: int) -> None:
        user = self._require_user(conn)
        row = conn.execute(
            "SELECT id, user_id, status FROM community_threads WHERE id = ?",
            (thread_id,),
        ).fetchone()
        if row is None:
            raise ApiError(404, "帖子不存在")
        if user["role"] != "admin" and row["user_id"] != user["id"]:
            raise ApiError(403, "只能删除自己的帖子")
        if row["status"] == "visible":
            with DB_WRITE_LOCK:
                conn.execute(
                    "UPDATE community_threads SET status = 'deleted', updated_at = ? WHERE id = ?",
                    (int(time.time()), thread_id),
                )
                conn.commit()
        self._send_json(200, {"ok": True, "id": thread_id})

    def _create_reply(self, conn: sqlite3.Connection, thread_id: int) -> None:
        user = self._require_user(conn)
        thread = conn.execute(
            "SELECT id, status FROM community_threads WHERE id = ?",
            (thread_id,),
        ).fetchone()
        if thread is None or thread["status"] != "visible":
            raise ApiError(404, "帖子不存在或已删除")
        data = self._read_json()
        content = clean_multiline(data.get("content"), MAX_REPLY_LENGTH, "回复内容")
        if not rate_allow("community:reply:minute:" + str(user["id"]), 12, 60):
            raise ApiError(429, "回复太频繁，请稍后再试", {"Retry-After": "60"})
        if not rate_allow("community:reply:hour:" + str(user["id"]), 200, 3600):
            raise ApiError(429, "回复太频繁，请稍后再试", {"Retry-After": "3600"})
        now = int(time.time())
        with DB_WRITE_LOCK:
            cur = conn.execute(
                "INSERT INTO community_replies (thread_id, user_id, content, status, created_at, updated_at) VALUES (?, ?, ?, 'visible', ?, ?)",
                (thread_id, user["id"], content, now, now),
            )
            reply_id = cur.lastrowid
            conn.execute(
                "UPDATE community_threads SET updated_at = ? WHERE id = ?",
                (now, thread_id),
            )
            conn.commit()
        row = conn.execute(REPLY_SELECT + " WHERE r.id = ?", (reply_id,)).fetchone()
        self._send_json(201, {"reply": reply_payload(row)})

    def _delete_reply(self, conn: sqlite3.Connection, reply_id: int) -> None:
        user = self._require_user(conn)
        row = conn.execute(
            "SELECT id, thread_id, user_id, status FROM community_replies WHERE id = ?",
            (reply_id,),
        ).fetchone()
        if row is None:
            raise ApiError(404, "回复不存在")
        if user["role"] != "admin" and row["user_id"] != user["id"]:
            raise ApiError(403, "只能删除自己的回复")
        if row["status"] == "visible":
            with DB_WRITE_LOCK:
                conn.execute(
                    "UPDATE community_replies SET status = 'deleted', content = '', updated_at = ? WHERE id = ?",
                    (int(time.time()), reply_id),
                )
                conn.commit()
        self._send_json(200, {"ok": True, "id": reply_id})

    def _create_announcement(self, conn: sqlite3.Connection) -> None:
        user = self._require_user(conn)
        if user["role"] != "admin":
            raise ApiError(403, "只有管理员可以发布公告")
        data = self._read_json()
        title = clean_title(
            data.get("title"),
            label="公告标题",
            max_length=MAX_ANNOUNCEMENT_TITLE_LENGTH,
        )
        content = clean_multiline(
            data.get("content"),
            MAX_ANNOUNCEMENT_CONTENT_LENGTH,
            "公告内容",
        )
        pinned = 1 if data.get("pinned") else 0
        now = int(time.time())
        with DB_WRITE_LOCK:
            cur = conn.execute(
                "INSERT INTO announcements (user_id, title, content, pinned, status, created_at, updated_at) VALUES (?, ?, ?, ?, 'visible', ?, ?)",
                (user["id"], title, content, pinned, now, now),
            )
            announcement_id = cur.lastrowid
            conn.commit()
        row = conn.execute(
            ANNOUNCEMENT_SELECT + " WHERE a.id = ?",
            (announcement_id,),
        ).fetchone()
        self._send_json(201, {"announcement": announcement_payload(row)})

    def _delete_announcement(self, conn: sqlite3.Connection, announcement_id: int) -> None:
        user = self._require_user(conn)
        if user["role"] != "admin":
            raise ApiError(403, "只有管理员可以删除公告")
        row = conn.execute(
            "SELECT id, status FROM announcements WHERE id = ?",
            (announcement_id,),
        ).fetchone()
        if row is None:
            raise ApiError(404, "公告不存在")
        if row["status"] == "visible":
            with DB_WRITE_LOCK:
                conn.execute(
                    "UPDATE announcements SET status = 'deleted', updated_at = ? WHERE id = ?",
                    (int(time.time()), announcement_id),
                )
                conn.commit()
        self._send_json(200, {"ok": True, "id": announcement_id})


def main() -> None:
    init_db()
    seed_admin_if_needed()
    httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    httpd.daemon_threads = True
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] wusi-blog-comments listening on {HOST}:{PORT}", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
