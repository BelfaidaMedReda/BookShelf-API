class ApplicationError(Exception):
    status_code = 500

    def __init__(self, message: str):
        super().__init__(message)


class EmptyUpdateError(ApplicationError):
    status_code = 422

    def __init__(self):
        super().__init__("Empty Update performed")