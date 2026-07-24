# Notes App — Flask Backend

A secure RESTful Flask API for a personal notes productivity app. Users can register, log in, and manage their own notes. Session-based authentication ensures users can only access their own data.

## Installation

```bash
cd server
pipenv install
pipenv shell
flask db init
flask db migrate -m "initial migration"
flask db upgrade
python seed.py
```

## Running the App

```bash
flask run
```

The API runs on `http://localhost:5000` by default.

To use with the provided frontend, start the React client from `client-with-sessions/` and it will proxy requests to the Flask server.

## Endpoints

### Auth

| Method | Path | Description |
|--------|------|-------------|
| POST | `/signup` | Register a new user. Body: `{ username, password, password_confirmation }` |
| POST | `/login` | Log in. Body: `{ username, password }` |
| DELETE | `/logout` | Log out the current user (session required) |
| GET | `/check_session` | Returns the logged-in user or 401 |

### Notes (authentication required)

| Method | Path | Description |
|--------|------|-------------|
| GET | `/notes` | Get paginated notes for the current user. Query params: `page`, `per_page` |
| POST | `/notes` | Create a new note. Body: `{ title, content }` |
| PATCH | `/notes/<id>` | Update a note by ID. Body: `{ title?, content? }` |
| DELETE | `/notes/<id>` | Delete a note by ID |

All resource endpoints return `401` if unauthenticated and `403` if a user attempts to access another user's note.
