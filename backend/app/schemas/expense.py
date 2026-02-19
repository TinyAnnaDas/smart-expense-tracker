from datetime import date
from marshmallow import Schema, fields, validates, ValidationError, pre_load
from app.models.expense import Category


class ExpenseCreateSchema(Schema):
    description = fields.String(required=True)
    amount = fields.Float(required=True)
    date = fields.Date(required=True)
    category = fields.String(load_default=None)

    @pre_load
    def strip_strings(self, data, **kwargs):
        if "description" in data and isinstance(data["description"], str):
            data["description"] = data["description"].strip()
        return data

    @validates("description")
    def validate_description(self, value):
        if not value:
            raise ValidationError("Description cannot be empty.")
        if len(value) > 200:
            raise ValidationError("Description must be 200 characters or fewer.")

    @validates("amount")
    def validate_amount(self, value):
        if value <= 0:
            raise ValidationError("Amount must be a positive number.")

    @validates("date")
    def validate_date(self, value):
        if value > date.today():
            raise ValidationError("Date cannot be in the future.")

    @validates("category")
    def validate_category(self, value):
        if value is None:
            return
        valid = {c.value for c in Category}
        if value not in valid:
            raise ValidationError(
                f"Invalid category. Must be one of: {', '.join(valid)}"
            )


class ExpenseFilterSchema(Schema):
    category = fields.String(load_default=None)
    from_date = fields.Date(load_default=None)
    to_date = fields.Date(load_default=None)
