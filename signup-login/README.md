# Signup & Login — FastAPI + SQLite + vanilla JavaScript

Companion to `../student-crud`: same folder layout, same CORS setup, same
`fetch()`-only frontend — but now data lives in a real database (SQLite) and
the endpoints handle accounts: register, login, "who am I", logout.

```
signup-login/
├── backend/
│   ├── main.py           # FastAPI app + sqlite3 + password hashing
│   └── requirements.txt  # fastapi + uvicorn (sqlite3 is built into Python)
├── frontend/
│   └── index.html        # register/login forms + profile card, fetch() only
└── README.md
```

## Run it

Backend (note the `--port 8001`):

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

Port 8001 (not the default 8000) is used so you can keep the student-crud
backend running at the same time. The frontend expects it: the `API` constant
at the top of `frontend/index.html` points to `http://127.0.0.1:8001` —
change both together if you like.

Interactive docs: http://127.0.0.1:8001/docs

Frontend: open `frontend/index.html` straight in Chrome (double-click works —
`file://` pages send `Origin: null` and the backend allows all origins, the
same trick as in student-crud). Live Server on port 5500 works too.

## The API

| Method | Path | Body / Header | Does |
|---|---|---|---|
| POST | `/register` | `{"username": "sara", "password": "secret1"}` | Create account (201; 400 too short, 409 taken) |
| POST | `/login` | `{"username": "sara", "password": "secret1"}` | Verify password, return a token |
| GET | `/me` | header `Authorization: Bearer <token>` | Who is logged in |
| POST | `/logout` | header `Authorization: Bearer <token>` | Invalidate the token |

### curl walkthrough

```bash
# 1. Register (run twice -> 409 Username already taken)
curl -X POST http://127.0.0.1:8001/register \
  -H "Content-Type: application/json" \
  -d '{"username": "sara", "password": "secret1"}'

# 2. Login -> copy the "token" value from the answer
curl -X POST http://127.0.0.1:8001/login \
  -H "Content-Type: application/json" \
  -d '{"username": "sara", "password": "secret1"}'

# 3. Ask who you are (paste your token)
curl http://127.0.0.1:8001/me -H "Authorization: Bearer PASTE_TOKEN"

# 4. Log out (then step 3 returns 401)
curl -X POST http://127.0.0.1:8001/logout -H "Authorization: Bearer PASTE_TOKEN"
```

## What is inside (the learning part)

1. **SQLite, zero setup.** Python ships with the `sqlite3` module, so there is
   nothing to install and no server to start. On first run `main.py` creates
   `backend/users.db` with one `users` table
   (`id, username, salt, password_hash, created_at`). Unlike the list in
   student-crud, the data survives backend restarts.

2. **Passwords are never stored.** `hash_password()` applies
   PBKDF2-HMAC-SHA256 (100,000 rounds) with a random 16-byte salt per user;
   only the hex strings land in the database. Login recomputes the hash and
   compares with `hmac.compare_digest` (constant-time comparison).

3. **Tokens instead of cookies.** `/login` returns a random 32-byte token;
   the frontend stores it in `localStorage` and sends it back as
   `Authorization: Bearer <token>` on every protected call. The backend keeps
   a simple `token -> user_id` dict; `/me` and `/logout` just look it up.

Deliberate simplifications (fine for learning, not for production):

| Simplification here | What real apps do instead |
|---|---|
| Tokens in a Python dict | Store sessions in DB/Redis, or use signed JWTs (`pyjwt`, `python-jose`) |
| Tokens vanish on restart | Persist sessions, or issue stateless JWTs |
| Manual `Bearer` header check | FastAPI's `OAuth2PasswordBearer` + `Depends` security utilities |
| PBKDF2 100k rounds | `bcrypt` / `argon2` via `passlib` (slower on purpose) |
| Every endpoint is public | Require a valid token in `/students` endpoints (`Depends(get_current_user)`) |

## Suggested next exercise

Merge the two projects: bring the `users.db` handling and `/login` into the
student-crud backend, then make every `/students` endpoint return 401 unless
the request carries a valid token. In the frontend, log the user in first and
show the student list only afterwards. That single exercise combines auth +
CRUD — the two halves of almost every real web app.
