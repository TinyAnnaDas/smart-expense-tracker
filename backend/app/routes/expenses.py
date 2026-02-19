import logging
from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from app import db
from app.models.expense import Expense, Category
from app.schemas.expense import ExpenseCreateSchema, ExpenseFilterSchema
from app.services import ai_categorizer
from app.errors import error_response

logger = logging.getLogger(__name__)
bp = Blueprint("expenses", __name__, url_prefix="/api")

create_schema = ExpenseCreateSchema()
filter_schema = ExpenseFilterSchema()


@bp.get("/health")
def health():
    return jsonify({"status": "ok"})


@bp.post("/expenses")
def create_expense():
    try:
        data = create_schema.load(request.get_json(silent=True) or {})
    except ValidationError as err:
        first_field = next(iter(err.messages))
        first_msg = err.messages[first_field][0]
        logger.warning("Validation error: field=%s value=%s", first_field, request.json.get(first_field))
        return error_response(first_msg, field=first_field, status=400)

    # Determine category
    if data.get("category"):
        category = Category(data["category"])
        ai_categorized = False
    else:
        category, ai_categorized = ai_categorizer.categorize(data["description"])

    expense = Expense(
        description=data["description"],
        amount=data["amount"],
        date=data["date"],
        category=category,
        ai_categorized=ai_categorized,
    )
    db.session.add(expense)
    db.session.commit()

    logger.info("Created expense id=%s category=%s ai=%s", expense.id, category.value, ai_categorized)
    return jsonify(expense.to_dict()), 201


@bp.get("/expenses")
def list_expenses():
    try:
        filters = filter_schema.load(request.args)
    except ValidationError as err:
        first_field = next(iter(err.messages))
        return error_response(err.messages[first_field][0], field=first_field)

    query = Expense.query

    if filters.get("category"):
        try:
            cat = Category(filters["category"])
            query = query.filter(Expense.category == cat)
        except ValueError:
            valid = ", ".join(c.value for c in Category)
            return error_response(f"Invalid category. Must be one of: {valid}", field="category")

    if filters.get("from_date"):
        query = query.filter(Expense.date >= filters["from_date"])
    if filters.get("to_date"):
        query = query.filter(Expense.date <= filters["to_date"])

    expenses = query.order_by(Expense.date.desc()).all()
    return jsonify([e.to_dict() for e in expenses])


@bp.get("/expenses/summary")
def summary():
    expenses = Expense.query.all()
    totals = {}
    for e in expenses:
        key = e.category.value
        totals[key] = round(totals.get(key, 0) + float(e.amount), 2)
    return jsonify(totals)


@bp.get("/expenses/<int:expense_id>")
def get_expense(expense_id):
    expense = db.session.get(Expense, expense_id)
    if not expense:
        return error_response("Expense not found.", status=404)
    return jsonify(expense.to_dict())


@bp.delete("/expenses/<int:expense_id>")
def delete_expense(expense_id):
    expense = db.session.get(Expense, expense_id)
    if not expense:
        return error_response("Expense not found.", status=404)
    db.session.delete(expense)
    db.session.commit()
    logger.info("Deleted expense id=%s", expense_id)
    return jsonify({"message": "Expense deleted."})
