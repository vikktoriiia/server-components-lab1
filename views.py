from dataclasses import asdict
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from flask import Flask, jsonify, request

from models import Category, Record, User
from storage import (
    categories,
    category_id_counter,
    record_id_counter,
    records,
    user_id_counter,
    users,
)

app = Flask(__name__)


# Healthcheck endpoints


@app.route("/healthz/live", methods=["GET"])
def liveness_check():
    return jsonify({
        "status": "alive",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }), 200


@app.route("/healthz/ready", methods=["GET"])
def readiness_check():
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


# Category endpoints


@app.get("/category")
def get_categories():
    return jsonify([asdict(category) for category in categories.values()]), 200


@app.post("/category")
def create_category():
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

    category = Category(id=next(category_id_counter), name=name.strip())
    categories[category.id] = category

    return jsonify(asdict(category)), 201


@app.delete("/category/<int:category_id>")
def delete_category(category_id):
    if category_id not in categories:
        return jsonify({
            "error": "not_found",
            "message": "Category not found"
        }), 404

    for record_id in list(records):
        if records[record_id].category_id == category_id:
            del records[record_id]

    del categories[category_id]

    return "", 204


# Record endpoints


@app.post("/record")
def create_record():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "JSON object is required"
        }), 400

    user_id = data.get("user_id")
    category_id = data.get("category_id")

    if (
        type(user_id) is not int
        or type(category_id) is not int
        or user_id <= 0
        or category_id <= 0
    ):
        return jsonify({
            "error": "invalid_request",
            "message": "user_id and category_id must be positive integers"
        }), 400

    if user_id not in users:
        return jsonify({
            "error": "not_found",
            "message": "User not found"
        }), 404

    if category_id not in categories:
        return jsonify({
            "error": "not_found",
            "message": "Category not found"
        }), 404

    try:
        amount = Decimal(str(data.get("amount")))

        if not amount.is_finite() or amount <= 0:
            raise ValueError

    except (InvalidOperation, ValueError):
        return jsonify({
            "error": "invalid_request",
            "message": "Amount must be a positive decimal number"
        }), 400

    record = Record(
        id=next(record_id_counter),
        user_id=user_id,
        category_id=category_id,
        created_at=datetime.now(timezone.utc).isoformat(),
        amount=amount,
    )

    records[record.id] = record

    return jsonify(asdict(record)), 201


@app.get("/record/<int:record_id>")
def get_record(record_id):
    record = records.get(record_id)

    if record is None:
        return jsonify({
            "error": "not_found",
            "message": "Record not found"
        }), 404

    return jsonify(asdict(record)), 200


@app.delete("/record/<int:record_id>")
def delete_record(record_id):
    if record_id not in records:
        return jsonify({
            "error": "not_found",
            "message": "Record not found"
        }), 404

    del records[record_id]

    return "", 204


@app.get("/record")
def filter_records():
    user_id = request.args.get("user_id")
    category_id = request.args.get("category_id")

    if user_id is None and category_id is None:
        return jsonify({
            "error": "invalid_request",
            "message": (
                "At least one query parameter "
                "('user_id' or 'category_id') is required for filtration"
            )
        }), 400

    try:
        if user_id is not None:
            user_id = int(user_id)
            if user_id <= 0:
                raise ValueError

        if category_id is not None:
            category_id = int(category_id)
            if category_id <= 0:
                raise ValueError

    except ValueError:
        return jsonify({
            "error": "invalid_request",
            "message": "Query parameters must be positive integers"
        }), 400

    result = [
        asdict(record)
        for record in records.values()
        if (user_id is None or record.user_id == user_id)
        and (category_id is None or record.category_id == category_id)
    ]

    return jsonify(result), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
