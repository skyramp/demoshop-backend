"""Exceptions"""
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

class  ResourceNotFoundException(Exception):
    def __init__(self, status_code: int, detail: str ):
        self.status_code = status_code
        self.detail = detail

# Common OpenAPI response definitions
COMMON_RESPONSES = {
    401: {
        "description": "Unauthorized - Invalid or missing authentication token",
        "content": {
            "application/json": {
                "example": {"detail": "Not authenticated"}
            }
        }
    },
    404: {
        "description": "Resource not found",
        "content": {
            "application/json": {
                "example": {"detail": "Resource not found"}
            }
        }
    }
}

async def custom_request_validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """
    Custom handler for validation errors.
    Returns 400 with one entry per invalid field.
    """
    errors = exc.errors()
    response_content = {"detail": []}

    for error in errors:
        loc_length = len(error["loc"])
        field = error["loc"][loc_length - 1]
        message = error["msg"]
        error_type = error["type"]

        response_content["detail"].append({
            "field": field,
            "message": message,
            "type": error_type
        })

    return JSONResponse(
        status_code=400,
        content=response_content,
    )

async def resource_not_found_exception_handler(
    request: Request, exc: ResourceNotFoundException
) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail})
