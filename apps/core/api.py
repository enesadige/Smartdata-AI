from rest_framework import status
from rest_framework.response import Response


def success_response(data=None, message="İşlem başarılı.", status_code=status.HTTP_200_OK):
    return Response(
        {
            "success": True,
            "message": message,
            "data": data if data is not None else {},
        },
        status=status_code,
    )


def error_response(message, errors=None, status_code=status.HTTP_400_BAD_REQUEST):
    payload = {
        "success": False,
        "message": message,
        "errors": errors if errors is not None else {},
    }
    if isinstance(errors, dict) and errors.get("error_reason"):
        payload["error_reason"] = errors["error_reason"]
    return Response(payload, status=status_code)
