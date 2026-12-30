from typing import NoReturn
from app.exceptions.base import EmptyUpdateError
from app.exceptions.author_exceptions import AuthorNotFoundError
from .author_service import AuthorRepository
from sqlalchemy.exc import IntegrityError
from app.database.models import Book, model_to_dict
from app.schemas.book import BookCreate, BookUpdate, BookReplace
from app.exceptions.book_exceptions import (
    BookNotFoundError,
    DuplicateBookError,
)
from app.repositories.book_repository import BookRepository


class BookService:

    def __init__(
        self,
        book_repository: BookRepository,
        author_repository: AuthorRepository
    ):
        self.book_repository = book_repository
        self.author_repository = author_repository

    def get_all_books(self) -> list[Book]:
        return self.book_repository.get_all_books()

    def get_book(self, book_id: int) -> Book:
        target_book = self.book_repository.get_book_by_id(book_id)

        if target_book is None:
            raise BookNotFoundError(book_id)

        return target_book

    def create_book(self, book_data: BookCreate) -> Book:
        title, author_id = book_data.title, book_data.author_id
        
        try:
            with self.book_repository.session.begin():

                self._ensure_author_exists(author_id)

                if self.book_repository.has_duplicate(title, author_id):
                    raise DuplicateBookError(title, author_id)

                book_dict = book_data.model_dump()
                new_book = self.book_repository.create_book(book_dict)

            return new_book

        except IntegrityError as exc:
            self._handle_integrity_error(exc, title, author_id)


    def replace_book(self, book_id: int, book_data: BookReplace) -> Book:
        title, author_id = book_data.title, book_data.author_id

        try:
            with self.book_repository.session.begin():
                current_book = self.book_repository.get_book_by_id(book_id)

                if current_book is None:
                    raise BookNotFoundError(book_id)

                self._ensure_author_exists(author_id)

                if self.book_repository.has_duplicate(
                    title, author_id, exclude_book_id=book_id
                ):
                    raise DuplicateBookError(title, author_id)

                new_book_dict = book_data.model_dump()

                updated_book = self.book_repository.update_book(
                    current_book, new_book_dict
                )

            return updated_book

        except IntegrityError as exc:
            self._handle_integrity_error(exc, title, author_id)


    def patch_book(self, book_id: int, changes: BookUpdate) -> Book:
        try :
            with self.book_repository.session.begin():

                current_book = self.book_repository.get_book_by_id(book_id)

                if current_book is None:
                    raise BookNotFoundError(book_id)

                changes_dict = changes.model_dump(exclude_unset=True)

                if not changes_dict :
                    raise EmptyUpdateError()

                candidate_book = model_to_dict(current_book)
                candidate_book.update(changes_dict)

                title = candidate_book["title"]
                author_id = candidate_book["author_id"]

                if "author_id" in changes_dict:
                    self._ensure_author_exists(author_id)

                if self.book_repository.has_duplicate(
                    title, author_id, exclude_book_id=book_id
                ):
                    raise DuplicateBookError(title, author_id)

                updated_book = self.book_repository.update_book(
                    current_book, changes_dict
                )

            return updated_book

        except IntegrityError as exc:
            self._handle_integrity_error(exc, title, author_id)

    def delete_book(self, book_id: int) -> None:
        with self.book_repository.session.begin():
            existing_book = self.book_repository.get_book_by_id(book_id)

            if existing_book is None:
                raise BookNotFoundError(book_id)

            self.book_repository.delete_book(existing_book)

    def _handle_integrity_error(
        self,
        exc: IntegrityError,
        title: str,
        author_id: int
    ) -> NoReturn:

        constraint_name = getattr(
            getattr(exc.orig, "diag", None),
            "constraint_name",
            None
        )

        if constraint_name == "uq_books_title_author_id":
            raise DuplicateBookError(title, author_id) from exc

        if constraint_name == "fk_books_author_id_authors":
            raise AuthorNotFoundError(author_id) from exc
        
        raise exc.with_traceback(exc.__traceback__)

    def _ensure_author_exists(self, author_id: int) -> None:
        author = self.author_repository.get_author_by_id(author_id)

        if author is None:
            raise AuthorNotFoundError(author_id)