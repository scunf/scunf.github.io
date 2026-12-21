#!/usr/bin/env python3
"""Small admin helper for the blog comments service.

Run from the server, for example:
    python3 manage.py create-user alice --password 'a-long-password'
    python3 manage.py list-users
    python3 manage.py reset-password wusi321
"""

from __future__ import annotations

import argparse
import secrets
import sys
import time

from server import DB_WRITE_LOCK, USERNAME_RE, db_connect, hash_password, init_db


def reset_user_password(conn, username: str, password: str) -> None:
    now = int(time.time())
    with DB_WRITE_LOCK:
        cur = conn.execute(
            "UPDATE users SET password_hash = ?, updated_at = ? WHERE username = ? COLLATE NOCASE",
            (hash_password(password), now, username),
        )
        if cur.rowcount == 0:
            raise SystemExit(f"user not found: {username}")
        conn.execute("DELETE FROM sessions WHERE user_id = (SELECT id FROM users WHERE username = ? COLLATE NOCASE)", (username,))
        conn.commit()


def main() -> None:
    init_db()
    parser = argparse.ArgumentParser(description="WUSI321 blog comments admin helper")
    sub = parser.add_subparsers(dest="command", required=True)

    create = sub.add_parser("create-user", help="create a normal user or an admin")
    create.add_argument("username")
    create.add_argument("--password", help="password; generated and printed when omitted")
    create.add_argument("--admin", action="store_true")

    reset = sub.add_parser("reset-password", help="set a user's password and revoke their sessions")
    reset.add_argument("username")
    reset.add_argument("--password", help="password; generated and printed when omitted")

    sub.add_parser("list-users", help="list accounts")
    ls_comments = sub.add_parser("list-comments", help="list recent comments")
    ls_comments.add_argument("--path", default=None)
    ls_comments.add_argument("--limit", type=int, default=50)

    args = parser.parse_args()
    conn = db_connect()
    try:
        if args.command == "create-user":
            username = args.username.strip()
            if not USERNAME_RE.fullmatch(username):
                raise SystemExit("username must be 2–24 chars: Chinese, letters, digits, _ or -")
            password = args.password or secrets.token_urlsafe(18)
            if len(password) < 8:
                raise SystemExit("password must be at least 8 characters")
            now = int(time.time())
            role = "admin" if args.admin else "user"
            try:
                conn.execute(
                    "INSERT INTO users (username, password_hash, role, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                    (username, hash_password(password), role, now, now),
                )
                conn.commit()
            except Exception as exc:  # sqlite3.IntegrityError
                raise SystemExit(f"could not create user: {exc}")
            print(f"created {role} user: {username}")
            if not args.password:
                print(f"password: {password}")
        elif args.command == "reset-password":
            password = args.password or secrets.token_urlsafe(18)
            if len(password) < 8:
                raise SystemExit("password must be at least 8 characters")
            reset_user_password(conn, args.username.strip(), password)
            print(f"password updated for: {args.username.strip()}")
            if not args.password:
                print(f"password: {password}")
        elif args.command == "list-users":
            rows = conn.execute("SELECT id, username, role, created_at FROM users ORDER BY id").fetchall()
            for row in rows:
                print(f"{row['id']}\t{row['username']}\t{row['role']}")
        elif args.command == "list-comments":
            if args.path:
                rows = conn.execute(
                    """SELECT c.id, c.page_path, u.username, c.status, c.content, c.created_at
                       FROM comments c JOIN users u ON u.id = c.user_id
                       WHERE c.page_path = ? ORDER BY c.id DESC LIMIT ?""",
                    (args.path, args.limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    """SELECT c.id, c.page_path, u.username, c.status, c.content, c.created_at
                       FROM comments c JOIN users u ON u.id = c.user_id
                       ORDER BY c.id DESC LIMIT ?""",
                    (args.limit,),
                ).fetchall()
            for row in rows:
                snippet = row["content"].replace("\n", " ")[:80]
                print(f"{row['id']}\t{row['page_path']}\t{row['username']}\t{row['status']}\t{snippet}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
