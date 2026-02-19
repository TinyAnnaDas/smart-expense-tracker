import logging
import time
from flask import g, request


def configure_logging(app):
    """Set up structured request logging and attach before/after request hooks."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s — %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )

    logger = logging.getLogger("request")

    @app.before_request
    def start_timer():
        g.start_time = time.monotonic()

    @app.after_request
    def log_request(response):
        duration_ms = round((time.monotonic() - g.start_time) * 1000, 1)
        logger.info(
            "method=%s path=%s status=%s duration_ms=%s",
            request.method,
            request.path,
            response.status_code,
            duration_ms,
        )
        return response
