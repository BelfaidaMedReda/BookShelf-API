from .base import ApplicationError


class AuthorDomainError(ApplicationError):
    pass


class AuthorNotFoundError(AuthorDomainError):
    status_code = 404

    def __init__(self, author_id: int):
        super().__init__(f"Author {author_id} not found")


class AuthorHasBooksError(ApplicationError):
    status_code = 409

    def __init__(self, author_id: int):
        super().__init__(
            f"Author {author_id} cannot be deleted because books are associated with it."
        )