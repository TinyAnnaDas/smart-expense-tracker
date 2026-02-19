import logging
from flask import jsonify

logger = logging.getLogger(__name__)


def error_response(message, field=None, status=400):
    body = {"error": message}
    if field:
        body["field"] = field
    return jsonify(body), status


def register_error_handlers(app):
    @app.errorhandler(404)
    def not_found(e):
        return error_response("Resource not found.", status=404)

    @app.errorhandler(405)
    def method_not_allowed(e):
        return error_response("Method not allowed.", status=405)

    @app.errorhandler(500)
    def internal_error(e):
        logger.exception("Unhandled server error")
        return error_response("An unexpected error occurred.", status=500)
