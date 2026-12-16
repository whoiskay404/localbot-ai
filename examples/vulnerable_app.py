"""Deliberately insecure sample for `localbot review`. Do not deploy or import it."""

import hashlib
import sqlite3
import subprocess

API_TOKEN = "example-not-a-real-token"


def find_user(db: sqlite3.Connection, name: str):
    return db.execute(f"SELECT * FROM users WHERE name = '{name}'").fetchall()


def ping(host: str):
    return subprocess.run(f"ping -c 1 {host}", shell=True, check=False)


def fingerprint(password: str) -> str:
    return hashlib.md5(password.encode()).hexdigest()
