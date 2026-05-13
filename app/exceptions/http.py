class AppException(Exception):
    status_code = 400
    code = "app_error"

    def __init__(self, message: str | None = None) -> None:
        self.message = message or "Application error"
        super().__init__(self.message)


class NotFoundError(AppException):
    status_code = 404
    code = "not_found"


class ConflictError(AppException):
    status_code = 409
    code = "conflict"


class PermissionDeniedError(AppException):
    status_code = 403
    code = "permission_denied"


class AuthenticationError(AppException):
    status_code = 401
    code = "authentication_failed"


class ValidationAppError(AppException):
    status_code = 422
    code = "validation_error"
