# Social Media Post API

An industry-standard REST API for managing social media posts, comments, and likes — built with **FastAPI**, **PostgreSQL**, and **SQLAlchemy ORM**.

Built as the final project for **PROG315 – Object-Oriented Programming 2**, Bachelor of Science in Electronic Media, Limkokwing University of Creative Technology, Sierra Leone (Semester 4, March–July 2026).

**Author:** Mohamed Alieu Sesay (Student ID: 905005684)

## SDG Alignment

This project aligns with **SDG 9 – Industry, Innovation and Infrastructure**. It provides a free, open-source, well-documented digital infrastructure template that students and young developers in Sierra Leone can reuse or extend to build local community and social platforms, lowering the barrier to entry for local software innovation. It also supports **SDG 4 – Quality Education** by serving as a reference implementation of industry-standard API design for fellow students.

## Features

- Full **CRUD** for posts, comments, and likes
- **User registration & login** with hashed passwords (bcrypt)
- **OAuth2 + JWT** authentication and **role-based access control** (user/admin)
- **PostgreSQL** database via **SQLAlchemy ORM**
- **Dependency Injection** for database sessions (`Depends(get_db)`) and current user resolution
- **Async/await** endpoints (`/health`, `GET /posts`) demonstrating non-blocking I/O
- Full **type annotations** and **Pydantic v2** request/response validation
- Auto-generated docs via **Swagger UI** (`/docs`) and **ReDoc** (`/redoc`)
- RESTful endpoint design with correct HTTP methods and status codes

## Tech Stack

| Layer            | Technology                         |
|-------------------|-------------------------------------|
| Framework         | FastAPI                            |
| Database          | PostgreSQL                          |
| ORM               | SQLAlchemy 2.0                      |
| Auth              | OAuth2 Password Flow + JWT (python-jose) |
| Password Hashing  | passlib (bcrypt)                    |
| Validation        | Pydantic v2                         |
| Server            | Uvicorn (ASGI)                      |

## Project Structure

```
social-media-api/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app instance & all route handlers
│   ├── models.py         # SQLAlchemy ORM models (User, Post, Comment, Like)
│   ├── schemas.py        # Pydantic request/response schemas
│   ├── database.py       # DB engine, session, Base, get_db dependency
│   └── auth.py            # Password hashing, JWT creation/validation, RBAC
├── .env.example           # Environment variable template (masked credentials)
├── requirements.txt
├── LICENSE                 # MIT License
└── README.md
```

## Data Model

- **User** — id, username, email, full_name, hashed_password, role (`user`/`admin`), is_active, created_at
- **Post** — id, content, image_url, owner_id (FK → User), created_at, updated_at
- **Comment** — id, content, post_id (FK → Post), owner_id (FK → User), created_at
- **Like** — id, user_id (FK → User), post_id (FK → Post), unique constraint on (user_id, post_id)

## Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/<your-username>/social-media-post-api.git
cd social-media-post-api
```

### 2. Create a virtual environment
```bash
python3 -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
cp .env.example .env
# then edit .env with your real PostgreSQL credentials and a strong SECRET_KEY
```

### 5. Create the PostgreSQL database
```bash
createdb social_media_db
```
(Tables are auto-created on first run via SQLAlchemy's `Base.metadata.create_all`.)

### 6. Run the application
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Authentication Workflow

1. `POST /auth/register` — create a new account.
2. `POST /auth/login` — exchange username/password for a JWT access token (`OAuth2PasswordRequestForm`, form-encoded `username` and `password`).
3. Click **Authorize** in Swagger UI and paste the access token, or send it manually as a header: `Authorization: Bearer <token>`.
4. Use the token to access protected endpoints (creating/editing/deleting posts, comments, and likes).

## API Endpoints

| Method | Endpoint                     | Auth Required | Description                          |
|--------|-------------------------------|:--------------:|---------------------------------------|
| GET    | `/`                            | No             | API welcome message                  |
| GET    | `/health`                      | No             | Async health check                   |
| POST   | `/auth/register`               | No             | Register a new user                  |
| POST   | `/auth/login`                  | No             | Login, returns JWT                   |
| GET    | `/auth/me`                     | Yes            | Get current authenticated user       |
| GET    | `/users`                       | Yes            | List users                           |
| GET    | `/users/{user_id}`             | No             | Get a single user                    |
| PUT    | `/users/me`                    | Yes            | Update own profile                   |
| DELETE | `/users/{user_id}`             | Yes (admin)    | Delete a user (RBAC)                 |
| POST   | `/posts`                       | Yes            | Create a post                        |
| GET    | `/posts`                       | No             | List posts (paginated, async)        |
| GET    | `/posts/{post_id}`             | No             | Get post detail with comments+likes  |
| PUT    | `/posts/{post_id}`             | Yes (owner)    | Update a post                        |
| DELETE | `/posts/{post_id}`             | Yes (owner)    | Delete a post                        |
| POST   | `/posts/{post_id}/comments`    | Yes            | Add a comment                        |
| GET    | `/posts/{post_id}/comments`    | No             | List comments on a post              |
| DELETE | `/comments/{comment_id}`       | Yes (owner)    | Delete a comment                     |
| POST   | `/posts/{post_id}/like`        | Yes            | Like a post                          |
| DELETE | `/posts/{post_id}/like`        | Yes            | Unlike a post                        |
| GET    | `/posts/{post_id}/likes`       | No             | Get like count for a post            |

## Security Notes

- Passwords are never stored in plain text; they are hashed using bcrypt before persisting.
- JWT tokens are signed using a server-side `SECRET_KEY` and expire after a configurable interval.
- Sensitive configuration (DB credentials, `SECRET_KEY`) is loaded from environment variables, never hard-coded.
- `.env` is excluded from version control via `.gitignore`; only `.env.example` (masked) is committed.

## License

This project is licensed under the [MIT License](LICENSE).

## Contributing

Contributions are tracked via GitHub Issues and Pull Requests as part of this module's collaborative development requirement. Please open an issue before submitting a major change.
