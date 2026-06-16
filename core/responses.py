"""Standard response envelope used across the API.

Every endpoint returns the shape::

    {"success": <bool>, "data": <any>, "message": <str>}
"""

from rest_framework.response import Response


def envelope(data=None, message='', success=True, status=None, headers=None):
    """Build a :class:`~rest_framework.response.Response` with the envelope."""
    return Response(
        {
            'success': success,
            'data': data,
            'message': message,
        },
        status=status,
        headers=headers,
    )


def success_response(data=None, message='', status=None, headers=None):
    return envelope(data=data, message=message, success=True, status=status, headers=headers)


def error_response(message='', data=None, status=None, headers=None):
    return envelope(data=data, message=message, success=False, status=status, headers=headers)
