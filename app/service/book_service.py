from sqlalchemy.exc import IntegrityError
from app.database.models import Book, model_to_dict
from app.schemas.book import BookCreate, BookUpdate, BookReplace
from app.exceptions.book_exceptions import (
    BookNotFoundError,
    DuplicateBookError,
)
from app.repositories.book_repository import BookRepository


class BookService:

    def __init__(self, repository: BookRepository):
        self.repository = repository

    def get_all_books(self) -> list[Book]:
        return self.repository.get_all_books()

    def get_book(self, book_id: int) -> Book:
        target_book = self.repository.get_book_by_id(book_id)

        if target_book is None:
            raise BookNotFoundError(book_id)

        return target_book

    def create_book(self, book_data: BookCreate) -> Book:
        title, author = book_data.title, book_data.author

        if self.repository.has_duplicate(title, author):
            raise DuplicateBookError(title, author)

        try:
            book_dict = book_data.model_dump()
            new_book = self.repository.create_book(book_dict)
            self.repository.session.commit()
            return new_book

        except Exception:
            self.repository.session.rollback()
            raise

    def replace_book(self, book_id: int, book_data: BookReplace) -> Book:
        current_book = self.repository.get_book_by_id(book_id)

        if current_book is None:
            raise BookNotFoundError(book_id)

        title, author = book_data.title, book_data.author

        if self.repository.has_duplicate(
            title, author, exclude_book_id=book_id
        ):
            raise DuplicateBookError(title, author)

        try:
            new_book_dict = book_data.model_dump()
            updated_book = self.repository.update_book(
                current_book, new_book_dict
            )
            self.repository.session.commit()
            return updated_book

        except Exception:
            self.repository.session.rollback()
            raise

    def patch_book(self, book_id: int, changes: BookUpdate) -> Book:
        current_book = self.repository.get_book_by_id(book_id)

        if current_book is None:
            raise BookNotFoundError(book_id)

        changes_dict = changes.model_dump(exclude_unset=True)

        candidate_book = model_to_dict(current_book)
        candidate_book.update(changes_dict)

        title = candidate_book["title"]
        author = candidate_book["author"]

        if self.repository.has_duplicate(
            title, author, exclude_book_id=book_id
        ):
            raise DuplicateBookError(title, author)

        try:
            updated_book = self.repository.update_book(
                current_book, changes_dict
            )
            self.repository.session.commit()
            return updated_book

        except Exception:
            self.repository.session.rollback()
            raise

    def delete_book(self, book_id: int) -> None:
        existing_book = self.repository.get_book_by_id(book_id)

        if existing_book is None:
            raise BookNotFoundError(book_id)

        try:
            self.repository.delete_book(existing_book)
            self.repository.session.commit()

        except Exception:
            self.repository.session.rollback()
            raise
