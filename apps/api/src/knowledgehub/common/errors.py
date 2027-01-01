class DomainError(Exception):
    status_code = 400


class Invalid(DomainError):
    status_code = 400


class Unauthorized(DomainError):
    status_code = 401


class PermissionDenied(DomainError):
    status_code = 403


class NotFound(DomainError):
    status_code = 404


class Conflict(DomainError):
    status_code = 409


class TooLarge(DomainError):
    status_code = 413


class UnsupportedFile(DomainError):
    status_code = 415


class TooManyRequests(DomainError):
    status_code = 429


class ModelUnavailable(DomainError):
    status_code = 503
