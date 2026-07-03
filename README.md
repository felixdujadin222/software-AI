# secureai-backend

A FastAPI scaffold with PostgreSQL (via SQLAlchemy 2.x) and Alembic migrations. Exposes a health endpoint and a `POST /users` endpoint that persists users with hashed passwords.

## Project layout

```
secureai-backend/
├── app/
│   ├── __init__.py
│   ├── main.py            # FastAPI app entrypoint
│   ├── config.py          # Settings loaded from .env
│   ├── database.py        # Engine, SessionLocal, Base, get_db
│   ├── models/
│   │   └── user.py        # User ORM model
│   ├── schemas/
│   │   └── user.py        # Pydantic request/response schemas
│   └── routes/
│       ├── health.py      # GET /health
│       └── users.py       # POST /users
├── alembic/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/          # Generated migrations
├── alembic.ini
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.10 or newer (tested on 3.14)
- PostgreSQL 12+ running locally (or in Docker)
- `libpq-dev` if installing `psycopg2` from source (not needed for `psycopg2-binary`)

## Setup

### 1. Create a virtual environment and install dependencies

```bash
cd ~/secureai-backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure the database

Copy the example env file and edit it for your local Postgres:

```bash
cp .env.example .env
# then edit .env so DATABASE_URL points at your local Postgres
```

Default value:

```
DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/secureai
```

You'll need a database called `secureai`. Create it once:

```bash
createdb secureai
# or, if connecting as a different user:
# psql -U postgres -c "CREATE DATABASE secureai;"
```

### 3. Run database migrations

```bash
alembic upgrade head
```

This creates the `users` table.

### 4. Start the API server

```bash
uvicorn app.main:app --reload
```

The server listens on `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

## Endpoints

### `GET /health`

Liveness probe.

```bash
curl http://localhost:8000/health
# {"status":"ok"}
```

### `POST /users`

Create a new user. The plaintext password is hashed with bcrypt before storage and is never returned in the response.

Request:

```bash
curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@example.com","password":"supersecret"}'
```

Response (HTTP 201):

```json
{
  "id": 1,
  "email": "alice@example.com",
  "created_at": "2026-07-02T12:34:56.789012"
}
```

Validation rules:

- `email` must be a valid email address.
- `password` must be at least 8 characters.

Errors:

- `422 Unprocessable Entity` — payload failed validation.
- `409 Conflict` — a user with that email already exists.

### `GET /users`

List users, ordered by id ascending. Supports basic pagination.

Query parameters:

- `skip` (int, default `0`, must be ≥ 0) — number of users to skip.
- `limit` (int, default `100`, must be 1–1000) — maximum number of users to return.

Request:

```bash
curl 'http://localhost:8000/users?skip=0&limit=50'
```

Response (HTTP 200):

```json
[
  {"id": 1, "email": "alice@example.com", "created_at": "2026-07-02T12:34:56.789012"},
  {"id": 2, "email": "bob@example.com",   "created_at": "2026-07-02T12:35:10.123456"}
]
```

`hashed_password` is intentionally never returned.

### `GET /users/{id}`

Fetch a single user by id.

Request:

```bash
curl http://localhost:8000/users/1
```

Response (HTTP 200):

```json
{"id": 1, "email": "alice@example.com", "created_at": "2026-07-02T12:34:56.789012"}
```

Errors:

- `404 Not Found` — no user with that id.

## Migrations

Create a new migration after editing a model:

```bash
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

Roll back one migration:

```bash
alembic downgrade -1
```

## Troubleshooting

### `pip install` fails on `psycopg2-binary`

On Debian/Ubuntu you may need:

```bash
sudo apt-get install libpq-dev
```

### `passlib` complains about reading bcrypt

`passlib 1.7.4` is incompatible with `bcrypt >= 4.1`. The pinned `bcrypt<4.1` in `requirements.txt` avoids this. If you previously installed a newer `bcrypt`, force-reinstall:

```bash
pip install --force-reinstall 'bcrypt<4.1'
```

### `alembic upgrade head` fails to connect

- Confirm Postgres is running: `pg_isready`
- Confirm the `secureai` database exists.
- Confirm `.env` matches your local Postgres credentials.

### `ModuleNotFoundError: No module named 'app'`

Run uvicorn from the project root (`~/secureai-backend`), not from inside `app/`.

## Next steps (not included in this scaffold)

- JWT-based authentication (`/login`, `/me`).
- A `tests/` directory with pytest + httpx async client.
- CORS middleware if serving a separate frontend.
