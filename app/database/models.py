from sqlalchemy import Boolean, CheckConstraint, ForeignKey, String, Integer, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.database import Base
from sqlalchemy.inspection import inspect


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    books: Mapped[list["Book"]] = relationship(
        back_populates="author",
        passive_deletes="all"
    )


class Book(Base):
    __tablename__ = "books"

    __table_args__ = (
        UniqueConstraint(
            "title",
            "author_id",
            name="uq_books_title_author_id"
        ),
        CheckConstraint(
            "year >= 0",
            name="books_year_check"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    year: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    description: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    published: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("true")
    )

    author_id: Mapped[int] = mapped_column(
        ForeignKey(
            "authors.id",
            ondelete="RESTRICT"
        ),
        nullable=False
    )

    author: Mapped["Author"] = relationship(
        back_populates="books"
    )