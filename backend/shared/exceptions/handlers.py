"""Consistent, safe DRF exception formatting."""
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Return a consistent JSON error envelope without leaking internals."""
    response = exception_handler(exc, context)
    if response is None:
        return None

    return_data = {
        "error": {
            "status_code": response.status_code,
            "code": getattr(exc, "default_code", "error"),
            "details": response.data,
        }
    }
    response.data = return_data
    return response
