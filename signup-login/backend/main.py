# ابزارهای موردنیاز برای رمزنگاری، نشست ورود و SQLite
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

# ساخت برنامهٔ اصلی FastAPI
app = FastAPI(title="Signup & Login API (SQLite)")

# تنظیم CORS برای اجازه دادن به صفحهٔ HTML از هر آدرس یا فایل محلی.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# فایل پایگاه‌دادهٔ SQLite کنار این فایل ساخته و در راه‌اندازی‌های بعدی خوانده می‌شود.
DB_PATH = Path(__file__).resolve().parent / "users.db"

# نگاشت توکن ورود به شناسهٔ کاربر؛ برای سادگی فقط در حافظه نگهداری می‌شود.
sessions = {}


class Credentials(BaseModel):
    """نام کاربری و رمز عبوری که هنگام ثبت‌نام یا ورود ارسال می‌شوند."""
    username: str
    password: str


def get_connection():
    """یک اتصال تازه به SQLite می‌سازد و ردیف‌ها را مانند دیکشنری برمی‌گرداند."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # نمونه: row["username"]
    return conn


def init_db():
    """اگر جدول کاربران وجود ندارد، آن را هنگام شروع برنامه می‌سازد."""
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
    """رمز عبور را با الگوریتم PBKDF2 و نمک تصادفی هش می‌کند."""
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return digest.hex()


def extract_token(authorization: Optional[str]) -> str:
    """توکن را از هدر Authorization: Bearer <token> استخراج می‌کند."""
    if authorization and authorization.startswith("Bearer "):
        return authorization[len("Bearer "):].strip()
    return ""


@app.get("/")
def root():
    """آدرس اصلی برای بررسی اجرای سرویس."""
    return {"message": "Signup & Login API is running. Open /docs for interactive docs."}


@app.post("/register", status_code=201)
def register(credentials: Credentials):
    """نام کاربری و رمز عبور جدید را ثبت می‌کند."""
    username = credentials.username.strip()
    if len(username) < 3:
        raise HTTPException(status_code=400, detail="Username must be at least 3 characters.")
    if len(credentials.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters.")

    # نمک تصادفی باعث می‌شود رمزهای یکسان برای کاربران مختلف هش‌های متفاوت داشته باشند.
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
        # ستون نام کاربری یکتا است؛ تکرار نام کاربری در این بخش خطا می‌دهد.
        raise HTTPException(status_code=409, detail="Username already taken.")

    return {"message": f"Account created for '{username}'. You can log in now."}


@app.post("/login")
def login(credentials: Credentials):
    """اطلاعات کاربر را بررسی می‌کند و در صورت صحت یک توکن می‌سازد."""
    with closing(get_connection()) as conn:
        row = conn.execute(
            "SELECT id, username, salt, password_hash FROM users WHERE username = ?",
            (credentials.username.strip(),),
        ).fetchone()

    # برای نام کاربری ناشناس و رمز اشتباه پیام یکسان نشان داده می‌شود.
    if row is None:
        raise HTTPException(status_code=401, detail="Wrong username or password.")

    # هش رمز واردشده را دوباره با نمک ذخیره‌شده می‌سازیم و امن مقایسه می‌کنیم.
    candidate = hash_password(credentials.password, bytes.fromhex(row["salt"]))
    if not hmac.compare_digest(candidate, row["password_hash"]):
        raise HTTPException(status_code=401, detail="Wrong username or password.")

    token = secrets.token_hex(32)
    sessions[token] = row["id"]
    return {"token": token, "username": row["username"]}


@app.get("/me")
def me(authorization: Optional[str] = Header(default=None)):
    """آندپوینت محافظت‌شده: فقط با توکن معتبر کار می‌کند."""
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
    """توکن فعلی را از حافظهٔ نشست‌ها حذف می‌کند."""
    token = extract_token(authorization)
    if sessions.pop(token, None) is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token.")
    return {"message": "Logged out."}


# هنگام شروع سرور، جدول کاربران در صورت نبودن ساخته می‌شود.
init_db()
