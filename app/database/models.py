from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column
from app.database.database import Base
from sqlalchemy.inspection import inspect


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    author: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    year: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )


def model_to_dict(instance) -> dict:
    return {
        column.key: getattr(instance, column.key)
        for column in inspect(instance).mapper.column_attrs
        if column.key != "id"
    }