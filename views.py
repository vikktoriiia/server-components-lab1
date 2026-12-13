from dataclasses import asdict
from datetime import datetime, timezone

from flask import Flask, jsonify, request

from models import User
from storage import records, user_id_counter, users

app = Flask(__name__)
@app.route("/healthz/live", methods=["GET"])
def liveness_check():
    """Перевірка життєздатності процесу застосунку."""
    return jsonify({
        "status": "alive",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }), 200
@app.route("/healthz/ready", methods=["GET"])
def readiness_check():
    """Перевірка готовності застосунку до обробки трафіку."""
    return jsonify({
        "status": "ready",
        "database": "not_connected_yet",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }), 200
# User endpoints
@app.get("/users")
def get_users():
    return jsonify([asdict(user) for user in users.values()]), 200
@app.get("/user/<int:user_id>")
def get_user(user_id):
    user = users.get(user_id)
    if user is None:
        return jsonify({
            "error": "not_found",
            "message": "User not found"
        }), 404

    return jsonify(asdict(user)), 200
@app.post("/user")
def create_user():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "JSON object is required"
        }), 400

    name = data.get("name")

    if not isinstance(name, str) or not name.strip():
        return jsonify({
            "error": "invalid_request",
            "message": "Name must be a non-empty string"
        }), 400

    user = User(id=next(user_id_counter), name=name.strip())
    users[user.id] = user

    return jsonify(asdict(user)), 201


@app.delete("/user/<int:user_id>")
def delete_user(user_id):
    if user_id not in users:
        return jsonify({
            "error": "not_found",
            "message": "User not found"
        }), 404

    for record_id in list(records):
        if records[record_id].user_id == user_id:
            del records[record_id]

    del users[user_id]

    return "", 204


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
