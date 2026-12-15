import json

from flask import Blueprint, Response, current_app, g, jsonify, request
from grpc_client import (
    GrpcAuthenticationError,
    GrpcInvalidRequest,
    GrpcPermissionDenied,
    UserServiceUnavailable,
)
from marshmallow import ValidationError
from services import (
    ServiceError,
    can_access_record,
    create_record,
    get_resource,
)
from sqlalchemy.exc import IntegrityError

from auth import authenticate_request
from extensions import db
from models import Record
from schemas import PositiveInteger, RecordSchema

rpc = Blueprint("rpc", __name__)


def rpc_success(request_id, result):
    return {
        "jsonrpc": "2.0",
        "result": result,
        "id": request_id,
    }


def rpc_error(request_id, code, message, data=None):
    error = {
        "code": code,
        "message": message,
    }

    if data is not None:
        error["data"] = data

    return {
        "jsonrpc": "2.0",
        "error": error,
        "id": request_id,
    }


def rpc_create_record(params, actor):
    record = create_record(
        params,
        actor,
        g.user_service_client,
    )

    return {
        "record_id": record.id,
        "status": "created",
    }


def rpc_get_record(params, actor):
    if set(params) != {"record_id"}:
        raise ValidationError(
            "record_id is required"
        )

    record_id = PositiveInteger().deserialize(
        params["record_id"]
    )

    record = get_resource(
        Record,
        record_id,
    )

    if record is None or not can_access_record(
        record,
        actor,
    ):
        raise ServiceError(
            "Record not found",
            404,
        )

    return RecordSchema().dump(record)


def rpc_delete_record(params, actor):
    if actor.role not in ("user", "admin"):
        raise ServiceError(
            "Access denied: insufficient privileges",
            403,
        )

    if set(params) != {"record_id"}:
        raise ValidationError(
            "record_id is required"
        )

    record_id = PositiveInteger().deserialize(
        params["record_id"]
    )

    record = get_resource(
        Record,
        record_id,
    )

    if record is None or not can_access_record(
        record,
        actor,
    ):
        raise ServiceError(
            "Record not found",
            404,
        )

    db.session.delete(record)
    db.session.commit()

    return {
        "record_id": record_id,
        "status": "deleted",
    }


METHODS = {
    "create_record": rpc_create_record,
    "get_record": rpc_get_record,
    "delete_record": rpc_delete_record,
}


def process_request(payload):
    if not isinstance(payload, dict):
        return rpc_error(
            None,
            -32600,
            "Invalid Request",
        )

    request_id = payload.get("id")

    if (
        request_id is not None
        and type(request_id) not in (str, int, float)
    ):
        return rpc_error(
            None,
            -32600,
            "Invalid Request",
        )

    if (
        payload.get("jsonrpc") != "2.0"
        or not isinstance(payload.get("method"), str)
    ):
        return rpc_error(
            request_id,
            -32600,
            "Invalid Request",
        )

    notification = "id" not in payload

    method = payload["method"]
    params = payload.get("params", {})

    if method not in METHODS:
        response = rpc_error(
            request_id,
            -32601,
            "Method not found",
        )

        return None if notification else response

    if not isinstance(params, dict):
        response = rpc_error(
            request_id,
            -32602,
            "Invalid params",
        )

        return None if notification else response

    try:
        actor = authenticate_request()

        result = METHODS[method](
            params,
            actor,
        )

        response = rpc_success(
            request_id,
            result,
        )

    except ValidationError as error:
        db.session.rollback()

        response = rpc_error(
            request_id,
            -32602,
            "Invalid params",
            error.messages,
        )

    except GrpcAuthenticationError as error:
        db.session.rollback()

        response = rpc_error(
            request_id,
            -32001,
            "Unauthorized",
            str(error),
        )

    except GrpcPermissionDenied as error:
        db.session.rollback()

        response = rpc_error(
            request_id,
            -32003,
            "Forbidden",
            str(error),
        )

    except GrpcInvalidRequest as error:
        db.session.rollback()

        response = rpc_error(
            request_id,
            -32602,
            "Invalid params",
            str(error),
        )

    except UserServiceUnavailable as error:
        db.session.rollback()

        response = rpc_error(
            request_id,
            -32005,
            "User Service unavailable",
            str(error),
        )

    except ServiceError as error:
        db.session.rollback()

        error_codes = {
            400: -32602,
            401: -32001,
            403: -32003,
            404: -32004,
            503: -32005,
        }

        response = rpc_error(
            request_id,
            error_codes.get(error.status, -32000),
            error.message,
        )

    except IntegrityError:
        db.session.rollback()

        response = rpc_error(
            request_id,
            -32000,
            "Database constraint violation",
        )

    except Exception:
        db.session.rollback()

        current_app.logger.exception(
            "Unexpected JSON-RPC error"
        )

        response = rpc_error(
            request_id,
            -32603,
            "Internal error",
        )

    return None if notification else response


def reject_invalid_constant(value):
    raise ValueError(
        f"Invalid JSON constant: {value}"
    )


@rpc.post("/rpc")
def handle_rpc():
    try:
        payload = json.loads(
            request.get_data(),
            parse_constant=reject_invalid_constant,
        )

    except (ValueError, UnicodeError):
        return jsonify(
            rpc_error(
                None,
                -32700,
                "Parse error",
            )
        ), 200

    if isinstance(payload, list):
        if not payload:
            return jsonify(
                rpc_error(
                    None,
                    -32600,
                    "Invalid Request",
                )
            ), 200

        responses = []

        for item in payload:
            response = process_request(item)

            if response is not None:
                responses.append(response)

        if not responses:
            return Response(status=204)

        return jsonify(responses), 200

    response = process_request(payload)

    if response is None:
        return Response(status=204)

    return jsonify(response), 200
    