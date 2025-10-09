from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from .models import User
from .auth import generate_token
from . import db

# ✅ Define the blueprint BEFORE using @main.route
main = Blueprint("main", __name__)

# ✅ Add your home route
@main.route("/", methods=["GET"])
def home():
    return {"message": "Welcome to the Flask JWT Authentication API!"}, 200

# ✅ Register route
@main.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"error": "User already exists"}), 400

    new_user = User(username=username)
    new_user.set_password(password)
    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": "User registered successfully"}), 201


# ✅ Login route
@main.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid username or password"}), 401

    token = generate_token(username)
    return jsonify({"access_token": token}), 200


# ✅ Protected route
@main.route("/profile", methods=["GET"])
@jwt_required()
def profile():
    current_user = get_jwt_identity()
    print(f"Current user: {current_user}")
    return jsonify({"message": f"Welcome {current_user}!"}), 200
