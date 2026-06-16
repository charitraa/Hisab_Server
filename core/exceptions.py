"""DRF exception handling that wraps every error in the response envelope."""

from rest_framework.views import exception_handler as drf_exception_handler


def _flatten_detail(detail):
    """Turn a DRF error detail structure into a single human-readable string."""
    if isinstance(detail, dict):
        parts = []
        for field, value in detail.items():
            message = _flatten_detail(value)
            if field == 'non_field_errors':
                parts.append(message)
            else:
                parts.append(f'{field}: {message}')
        return ' '.join(parts)
    if isinstance(detail, (list, tuple)):
        return ' '.join(_flatten_detail(item) for item in detail)
    return str(detail)


def envelope_exception_handler(exc, context):
    """Return DRF errors in the ``{"success": false, ...}`` envelope."""
    response = drf_exception_handler(exc, context)
    if response is None:
        # Not a handled DRF exception — let Django produce a 500.
        return None

    detail = response.data
    message = _flatten_detail(detail.get('detail', detail) if isinstance(detail, dict) else detail)

    response.data = {
        'success': False,
        'data': detail if isinstance(detail, dict) and 'detail' not in detail else None,
        'message': message,
    }
    return response
