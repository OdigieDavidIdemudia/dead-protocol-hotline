"""Domain errors for the API layer. Translated to HTTP once, in `main.py`."""

from __future__ import annotations


class HotlineError(Exception):
    """Base for errors the API reports with the shared envelope."""

    status_code = 400
    code = "error"

    def __init__(self, message: str, field: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.field = field

    def as_dict(self) -> dict[str, object]:
        body: dict[str, object] = {"code": self.code, "message": self.message}
        if self.field:
            body["field"] = self.field
        return body


class Unauthorized(HotlineError):
    status_code = 401
    code = "unauthorized"


class NotFound(HotlineError):
    """Also raised for rows the caller does not own, so ids do not leak."""

    status_code = 404
    code = "not_found"


class ValidationFailed(HotlineError):
    status_code = 422
    code = "validation_failed"