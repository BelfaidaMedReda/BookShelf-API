from typing import Mapping, Any
from app.database.models import Book
from sqlalchemy import select
from sqlalchemy.orm import Session

# Library book

class BookRepository:

    def __init__(self, session: Session):
        self.session = session

    def get_all_books(self) -> list[Book]:
        statement = select(Book)
        result = self.session.scalars(statement)
        return list(result.all())

    def has_duplicate(
        self,
        title: str,
        author: str,
        exclude_book_id: int | None = None
    ) -> bool:

        statement = select(Book.id).where(
            Book.title == title,
            Book.author == author
        )

        if exclude_book_id is not None:
            statement = statement.where(
                Book.id != exclude_book_id
            )

        return self.session.scalar(statement) is not None

    def get_book_by_id(self, book_id: int) -> Book | None:
        return self.session.get(Book, book_id)

    def find_by_title_and_author(
        self,
        title: str,
        author: str
    ) -> Book | None:

        statement = select(Book).where(
            Book.title == title,
            Book.author == author
        )

        return self.session.scalars(statement).first()

    def create_book(
        self,
        book_dict: Mapping[str, Any]
    ) -> Book:

        book = Book(**book_dict)
        self.session.add(book)
        return book

    def update_book(
        self,
        book: Book,
        book_dict: Mapping[str, Any]
    ) -> Book:

        for key, value in book_dict.items():
            if key not in {"title", "author", "year"}:
                raise ValueError(f"Invalid book attribute: {key}")

            setattr(book, key, value)

        return book

    def delete_book(self, book: Book) -> None:
        self.session.delete(book)