import os
from flask import Flask
from .config import Config
from .extensions import db, login_manager, migrate, csrf
from .views import main


def create_app(config_class=Config):
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(config_class)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "main.login"
    login_manager.login_message_category = "warning"
    migrate.init_app(app, db)
    csrf.init_app(app)

    app.register_blueprint(main)
    return app
