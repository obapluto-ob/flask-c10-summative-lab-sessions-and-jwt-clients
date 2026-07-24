from flask import Flask
from flask_migrate import Migrate
from flask_restful import Api

from models import db, bcrypt
from resources import Signup, Login, Logout, CheckSession, NoteList, NoteDetail

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "super-secret-change-me"

db.init_app(app)
bcrypt.init_app(app)
Migrate(app, db)

api = Api(app)
api.add_resource(Signup, "/signup")
api.add_resource(Login, "/login")
api.add_resource(Logout, "/logout")
api.add_resource(CheckSession, "/check_session")
api.add_resource(NoteList, "/notes")
api.add_resource(NoteDetail, "/notes/<int:note_id>")

if __name__ == "__main__":
    app.run(debug=True)
