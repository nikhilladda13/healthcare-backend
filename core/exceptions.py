"""
A single place that turns every error into the same JSON shape:

    {
        "success": false,
        "status_code": 400,
        "message": "Validation failed.",
        "errors": {"email": ["A user with this email already exists."]}
    }
"""
import logging

from django.db import IntegrityError
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    # Let DRF build its normal response first (handles 400/401/403/404/405...).
    response = exception_handler(exc, context)

    if response is not None:
        if isinstance(exc, ValidationError):
            message, errors = "Validation failed.", response.data
        else:
            detail = response.data.get("detail") if isinstance(response.data, dict) else None
            message, errors = (str(detail) if detail else "Request failed."), None
        response.data = {
            "success": False,
            "status_code": response.status_code,
            "message": message,
            "errors": errors,
        }
        return response

    # Database constraint broken (e.g. duplicate unique value) -> 400, not 500.
    if isinstance(exc, IntegrityError):
        return Response(
            {"success": False, "status_code": 400,
             "message": "Database integrity error.", "errors": None},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Anything else is an unexpected bug: log it, hide the details from the client.
    logger.exception("Unhandled error in %s", context.get("view"))
    return Response(
        {"success": False, "status_code": 500,
         "message": "Internal server error.", "errors": None},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
