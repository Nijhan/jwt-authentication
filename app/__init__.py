from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from .config import Config

db = SQLAlchemy()
jwt = JWTManager()

def create_app():
    # Allow Flask to load configs from the instance folder
    app = Flask(__name__, instance_relative_config=True)

    # 1️⃣ Load the base config from app/config.py
    app.config.from_object(Config)

    # 2️⃣ Optionally load instance/config.py (if it exists)
    app.config.from_pyfile("config.py", silent=True)

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)

    # Register blueprints (routes)
    from .routes import main
    app.register_blueprint(main)

    # Create database tables automatically (for demo purposes)
    with app.app_context():
        db.create_all()

    return app
