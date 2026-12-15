import re
from decimal import Decimal, InvalidOperation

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


class PositiveDecimal(fields.Decimal):
    def __init__(self, precision, scale, **kwargs):
        super().__init__(as_string=True, **kwargs)
        self.precision = precision
        self.scale = scale

    def _deserialize(self, value, attr, data, **kwargs):
        if isinstance(value, bool) or not isinstance(
            value, (str, int, float, Decimal)
        ):
            raise ValidationError("Must be a decimal number.")

        try:
            number = Decimal(str(value))

        except (InvalidOperation, ValueError) as exc:
            raise ValidationError(
                "Invalid decimal number."
            ) from exc

        if not number.is_finite() or number <= 0:
            raise ValidationError(
                "Must be a positive finite number."
            )

        if number >= Decimal(10) ** (self.precision - self.scale):
            raise ValidationError("Number is too large.")

        quantum = Decimal(1).scaleb(-self.scale)

        if number != number.quantize(quantum):
            raise ValidationError(
                f"Maximum {self.scale} decimal places allowed."
            )

        return number


class CurrencyCode(fields.String):
    def _deserialize(self, value, attr, data, **kwargs):
        if not isinstance(value, str):
            raise ValidationError(
                "Currency code must be a string."
            )

        value = value.strip().upper()

        if not re.fullmatch(r"[A-Z]{3}", value):
            raise ValidationError(
                "Currency code must contain three Latin letters."
            )

        return value


# Input schemas


class CurrencyCreateSchema(Schema):
    code = CurrencyCode(required=True)

    rate = PositiveDecimal(
        precision=18,
        scale=8,
        required=True,
    )


class CategoryCreateSchema(Schema):
    name = NonEmptyString(required=True)


class AccountCreateSchema(Schema):
    name = NonEmptyString(required=True)
    currency_id = PositiveInteger(required=True)


class RecordCreateSchema(Schema):
    user_id = PositiveInteger(required=True)
    category_id = PositiveInteger(required=True)
    account_id = PositiveInteger(required=False)

    amount = PositiveDecimal(
        precision=18,
        scale=2,
        required=True,
    )

    currency_code = CurrencyCode(required=False)


class RecordFilterSchema(Schema):
    user_id = fields.Integer(
        validate=validate.Range(min=1, max=2147483647)
    )

    category_id = fields.Integer(
        validate=validate.Range(min=1, max=2147483647)
    )

    account_id = fields.Integer(
        validate=validate.Range(min=1, max=2147483647)
    )


# Internal DTO schemas


class RecordDTOSchema(Schema):
    user_id = PositiveInteger(required=True)
    category_id = PositiveInteger(required=True)
    currency_id = PositiveInteger(required=True)

    account_id = PositiveInteger(
        required=False,
        allow_none=True,
    )

    amount = PositiveDecimal(
        precision=18,
        scale=2,
        required=True,
    )


# Response schemas


class CurrencySchema(Schema):
    id = fields.Integer()
    code = fields.String()
    rate = fields.Decimal(as_string=True)


class CategorySchema(Schema):
    id = fields.Integer()
    name = fields.String()
    owner_id = fields.Integer(allow_none=True)
    is_global = fields.Boolean()


class AccountSchema(Schema):
    id = fields.Integer()
    name = fields.String()
    user_id = fields.Integer()
    currency_id = fields.Integer()
    currency = fields.Nested(CurrencySchema)


class RecordSchema(Schema):
    id = fields.Integer()
    user_id = fields.Integer()
    category_id = fields.Integer()
    currency_id = fields.Integer()
    account_id = fields.Integer(allow_none=True)
    currency_code = fields.String(attribute="currency.code")
    created_at = fields.DateTime()
    amount = fields.Decimal(as_string=True)
    