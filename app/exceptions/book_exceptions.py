from .base import ApplicationError

class BookDomainError(ApplicationError):
    pass

class BookNotFoundError(BookDomainError):
    status_code = 404

    def __init__(self, book_id: int):
        self.book_id = book_id
        super().__init__(f"Book {book_id} not found")


class DuplicateBookError(BookDomainError):
    status_code = 409

    def __init__(self, title: str, author: str):
        self.title = title
        self.author = author
        super().__init__(f"Book '{title}' written by '{author}' already exists")