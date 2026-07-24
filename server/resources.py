from flask import request, session
from flask_restful import Resource
from models import db, User, Note


def current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return User.query.get(user_id)


def login_required(fn):
    """Decorator that returns 401 if no active session."""
    from functools import wraps

    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user():
            return {"errors": ["Unauthorized"]}, 401
        return fn(*args, **kwargs)

    return wrapper


# ── Auth ──────────────────────────────────────────────────────────────────────

class Signup(Resource):
    def post(self):
        data = request.get_json()
        username = data.get("username", "").strip()
        password = data.get("password", "")
        confirmation = data.get("password_confirmation", "")

        errors = []
        if not username:
            errors.append("Username is required.")
        if User.query.filter_by(username=username).first():
            errors.append("Username already taken.")
        if len(password) < 6:
            errors.append("Password must be at least 6 characters.")
        if password != confirmation:
            errors.append("Passwords do not match.")
        if errors:
            return {"errors": errors}, 422

        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        session["user_id"] = user.id
        return user.to_dict(), 201


class Login(Resource):
    def post(self):
        data = request.get_json()
        user = User.query.filter_by(username=data.get("username", "")).first()

        if not user or not user.check_password(data.get("password", "")):
            return {"errors": ["Invalid username or password."]}, 401

        session["user_id"] = user.id
        return user.to_dict(), 200


class Logout(Resource):
    @login_required
    def delete(self):
        session.pop("user_id", None)
        return {}, 204


class CheckSession(Resource):
    def get(self):
        user = current_user()
        if not user:
            return {"errors": ["Not logged in."]}, 401
        return user.to_dict(), 200


# ── Notes CRUD ────────────────────────────────────────────────────────────────

class NoteList(Resource):
    @login_required
    def get(self):
        """Return paginated notes for the current user."""
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 10, type=int)

        pagination = (
            Note.query.filter_by(user_id=current_user().id)
            .order_by(Note.id.desc())
            .paginate(page=page, per_page=per_page, error_out=False)
        )
        return {
            "notes": [n.to_dict() for n in pagination.items],
            "total": pagination.total,
            "pages": pagination.pages,
            "page": page,
        }, 200

    @login_required
    def post(self):
        data = request.get_json()
        title = data.get("title", "").strip()
        content = data.get("content", "").strip()

        if not title or not content:
            return {"errors": ["Title and content are required."]}, 422

        note = Note(title=title, content=content, user_id=current_user().id)
        db.session.add(note)
        db.session.commit()
        return note.to_dict(), 201


class NoteDetail(Resource):
    def _get_owned_note(self, note_id):
        note = Note.query.get(note_id)
        if not note:
            return None, ({"errors": ["Note not found."]}, 404)
        if note.user_id != current_user().id:
            return None, ({"errors": ["Forbidden."]}, 403)
        return note, None

    @login_required
    def patch(self, note_id):
        note, err = self._get_owned_note(note_id)
        if err:
            return err

        data = request.get_json()
        if "title" in data:
            note.title = data["title"].strip()
        if "content" in data:
            note.content = data["content"].strip()

        db.session.commit()
        return note.to_dict(), 200

    @login_required
    def delete(self, note_id):
        note, err = self._get_owned_note(note_id)
        if err:
            return err

        db.session.delete(note)
        db.session.commit()
        return {}, 204
