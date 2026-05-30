from typing import Any

from fastapi import HTTPException, status


class PMPException(Exception):
    """Base exception untuk PMP Horizon."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class NotFoundError(PMPException):
    pass


class ConflictError(PMPException):
    pass


class ForbiddenError(PMPException):
    pass


class ValidationError(PMPException):
    pass


class SLABreachError(PMPException):
    pass


class WorkflowError(PMPException):
    pass


# HTTP exception factories
def not_found(entity: str, id: Any = None) -> HTTPException:
    detail = f"{entity} not found" if id is None else f"{entity} with id '{id}' not found"
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


def conflict(message: str) -> HTTPException:
    return HTTPException(status_code=status.HTTP_409_CONFLICT, detail=message)


def forbidden(message: str = "Insufficient permissions") -> HTTPException:
    return HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=message)


def bad_request(message: str) -> HTTPException:
    return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)



