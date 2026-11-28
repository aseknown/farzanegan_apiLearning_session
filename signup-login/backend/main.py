import hashlib
import hmac
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Signup & Login API (SQLite)")

# Same CORS setup as the student-crud project: allow every origin so the
# frontend works when index.html is opened straight from disk (file://
# pages send Origin: null).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# SQLite database file, created next to this file on first start.
DB_PATH = Path(__file__).resolve().parent / "users.db"

# Logged-in sessions: token -> user id.
# Kept in memory on purpose (simplest possible auth). That means:
#   - restarting the backend logs everyone out
#   - real apps store sessions in the DB, or use signed JWTs instead
sessions = {}


class Credentials(BaseModel):
    username: str
    password: str


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # rows behave like dicts: row["username"]
    return conn


def init_db():
    """Create the table if it does not exist yet (runs once at startup)."""
    with closing(get_connection()) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                username      TEXT UNIQUE NOT NULL,
                salt          TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at    TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        conn.commit()


def hash_password(password: str, salt: bytes) -> str:
    """PBKDF2-HMAC-SHA256 with 100,000 rounds. Never store plain passwords."""
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return digest.hex()


def extract_token(authorization: Optional[str]) -> str:
    """Pull the token out of an 'Authorization: Bearer <token>' header."""
    if authorization and authorization.startswith("Bearer "):
        return authorization[len("Bearer "):].strip()
    return ""


@app.get("/")
def root():
    return {"message": "Signup & Login API is running. Open /docs for interactive docs."}


@app.post("/register", status_code=201)
def register(credentials: Credentials):
    username = credentials.username.strip()
    if len(username) < 3:
        raise HTTPException(status_code=400, detail="Username must be at least 3 characters.")
    if len(credentials.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters.")

    # A random salt makes the same password hash differently for each user.
    salt = secrets.token_bytes(16)
    password_hash = hash_password(credentials.password, salt)

    try:
        with closing(get_connection()) as conn:
            conn.execute(
                "INSERT INTO users (username, salt, password_hash) VALUES (?, ?, ?)",
                (username, salt.hex(), password_hash),
            )
            conn.commit()
    except sqlite3.IntegrityError:
        # username column is UNIQUE -> duplicate insert lands here
        raise HTTPException(status_code=409, detail="Username already taken.")

    return {"message": f"Account created for '{username}'. You can log in now."}


@app.post("/login")
def login(credentials: Credentials):
    with closing(get_connection()) as conn:
        row = conn.execute(
            "SELECT id, username, salt, password_hash FROM users WHERE username = ?",
            (credentials.username.strip(),),
        ).fetchone()

    # Same error for unknown user and wrong password, so nobody can probe
    # which usernames exist.
    if row is None:
        raise HTTPException(status_code=401, detail="Wrong username or password.")

    # Re-compute the hash with the stored salt and compare safely.
    candidate = hash_password(credentials.password, bytes.fromhex(row["salt"]))
    if not hmac.compare_digest(candidate, row["password_hash"]):
        raise HTTPException(status_code=401, detail="Wrong username or password.")

    token = secrets.token_hex(32)
    sessions[token] = row["id"]
    return {"token": token, "username": row["username"]}


@app.get("/me")
def me(authorization: Optional[str] = Header(default=None)):
    """Protected endpoint: only works with a valid token."""
    user_id = sessions.get(extract_token(authorization))
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token.")
    with closing(get_connection()) as conn:
        row = conn.execute(
            "SELECT id, username, created_at FROM users WHERE id = ?", (user_id,)
        ).fetchone()
    return dict(row)


@app.post("/logout")
def logout(authorization: Optional[str] = Header(default=None)):
    token = extract_token(authorization)
    if sessions.pop(token, None) is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token.")
    return {"message": "Logged out."}


# Create the table when the server starts.
init_db()
