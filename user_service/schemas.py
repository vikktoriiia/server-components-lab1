import re

from marshmallow import Schema, ValidationError, fields, validate


class PositiveInteger(fields.Integer):
    def _deserialize(self, value, attr, data, **kwargs):
        if type(value) is not int or not 1 <= value <= 2147483647:
            raise ValidationError("Must be a positive integer.")

        return value


class NonEmptyString(fields.String):
    def _deserialize(self, value, attr, data, **kwargs):
        if not isinstance(value, str):
            raise ValidationError("Must be a string.")

        value = value.strip()

        if not value or len(value) > 100:
            raise ValidationError(
                "Must contain between 1 and 100 characters."
            )

        return value


class Username(fields.String):
    def _deserialize(self, value, attr, data, **kwargs):
        if not isinstance(value, str):
            raise ValidationError("Username must be a string.")

        value = value.strip().lower()

        if not re.fullmatch(r"[a-z0-9_]{3,100}", value):
            raise ValidationError(
                "Username must contain 3-100 Latin letters, "
                "digits or underscores."
            )

        return value


class Password(fields.String):
    def _deserialize(self, value, attr, data, **kwargs):
        if not isinstance(value, str):
            raise ValidationError("Password must be a string.")

        if not 8 <= len(value) <= 128:
            raise ValidationError(
                "Password must contain between 8 and 128 characters."
            )

        return value


class RegisterSchema(Schema):
    name = NonEmptyString(required=True)
    username = Username(required=True)
    password = Password(required=True, load_only=True)
    default_currency_id = PositiveInteger(required=False)


class LoginSchema(Schema):
    username = Username(required=True)
    password = Password(required=True, load_only=True)


class RoleUpdateSchema(Schema):
    role = fields.String(
        required=True,
        validate=validate.OneOf(["user", "auditor", "admin"]),
    )


class UserCurrencyUpdateSchema(Schema):
    default_currency_id = PositiveInteger(required=True)


class UserRegistrationDTOSchema(Schema):
    name = NonEmptyString(required=True)
    username = Username(required=True)

    password_hash = fields.String(
        required=True,
        load_only=True,
        validate=validate.Length(min=1, max=255),
    )

    role = fields.String(
        required=True,
        validate=validate.OneOf(["user"]),
    )

    default_currency_id = PositiveInteger(required=True)


class UserSchema(Schema):
    id = fields.Integer()
    name = fields.String()
    username = fields.String()
    role = fields.String()
    default_currency_id = fields.Integer()