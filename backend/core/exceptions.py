"""
Unified JSON error handler and Cursor/Limit pagination conventions (§5.9.3).
Returns: {code, message, details, request_id}.
"""
import uuid
from rest_framework import status
from rest_framework.views import exception_handler


def unified_exception_handler(exc, context):
    response = exception_handler(exc, context)
    request = context.get("request")
    request_id = getattr(request, "request_id", str(uuid.uuid4()))

    if response is not None:
        code_map = {
            status.HTTP_400_BAD_REQUEST: "VALIDATION_ERROR",
            status.HTTP_401_UNAUTHORIZED: "UNAUTHORIZED",
            status.HTTP_403_FORBIDDEN: "FORBIDDEN",
            status.HTTP_404_NOT_FOUND: "NOT_FOUND",
            status.HTTP_409_CONFLICT: "CONFLICT",
            status.HTTP_422_UNPROCESSABLE_ENTITY: "UNPROCESSABLE_ENTITY",
            status.HTTP_429_TOO_MANY_REQUESTS: "RATE_LIMITED",
        }
        code = code_map.get(response.status_code, "API_ERROR")
        detail_data = response.data
        if isinstance(detail_data, dict) and "message" in detail_data and "code" in detail_data:
            detail_data.setdefault("request_id", request_id)
            return response

        message = "حدث خطأ أثناء معالجة الطلب."
        if isinstance(detail_data, dict) and "detail" in detail_data:
            message = str(detail_data["detail"])
        elif isinstance(detail_data, list) and detail_data:
            message = str(detail_data[0])

        response.data = {
            "code": code,
            "message": message,
            "details": detail_data,
            "request_id": request_id,
        }
    return response
