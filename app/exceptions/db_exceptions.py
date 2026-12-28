from base import ApplicationError

class DatabaseUnavailableError(ApplicationError):
    status_code = 503
    def __init__(self):
        super().__init__("Database service is temporarily unavailable")