from .base import ApplicationError

class ExternalServiceError(ApplicationError):
    status_code = 502

    def __init__(self, message: str):
        super().__init__(message)


class ExternalServiceTimeoutError(ExternalServiceError):
    status_code = 504

    def __init__(self):
        super().__init__("External service timeout")


class ExternalServiceConnectionError(ExternalServiceError):
    status_code = 502

    def __init__(self):
        super().__init__("Connection with external service failed")


class ExternalServiceResponseError(ExternalServiceError):
    def __init__(self, status_code: int = 502):
        self.status_code = status_code
        super().__init__(f"External service returned {status_code}")