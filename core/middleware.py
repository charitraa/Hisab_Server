"""Request/response logging middleware.

Logs every incoming request (method, path) and its outgoing response
(status code, duration) so the dev/prod console shows what is coming in
and what is going out.
"""

import json
import logging
import time

logger = logging.getLogger('hisab.request')

# Bodies larger than this (in bytes) are truncated in the log.
MAX_BODY_LOG = 2000


def _format_body(raw):
    if not raw:
        return ''
    body = raw[:MAX_BODY_LOG]
    text = body.decode('utf-8', errors='replace')
    if len(raw) > MAX_BODY_LOG:
        text += ' …(truncated)'
    return text


class RequestResponseLoggingMiddleware:
    """Log the request line on the way in and the status on the way out."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.monotonic()

        body = ''
        if request.method in ('POST', 'PUT', 'PATCH'):
            body = _format_body(request.body)

        logger.info('--> %s %s %s', request.method, request.get_full_path(), body)

        response = self.get_response(request)

        duration_ms = (time.monotonic() - start) * 1000
        logger.info(
            '<-- %s %s %s (%.1fms)',
            request.method,
            request.get_full_path(),
            response.status_code,
            duration_ms,
        )
        return response
