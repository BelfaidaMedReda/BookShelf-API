from typing import Any, Mapping

from sqlalchemy import inspect, select

from app.database.models import Author
from sqlalchemy.orm import Session


class AuthorRepository:

    def __init__(self, session: Session):
        self.session = session

    def get_all_authors(self) -> list[Author]:
        statement = select(Author)
        result = self.session.scalars(statement)
        return list(result.all())

    def get_author_by_id(self, author_id: int) -> Author | None:
        return self.session.get(Author, author_id)

    def create_author(
        self,
        author_dict: Mapping[str, Any]
    ) -> Author:

        author = Author(**author_dict)
        self.session.add(author)
        return author

    def update_author(
        self,
        author: Author,
        author_dict: Mapping[str, Any]
    ) -> Author:

        mapper = inspect(Author)

        valid_attributes = {
            attribute.key
            for attribute in mapper.column_attrs
            if not any(column.primary_key for column in attribute.columns)
        }

        for key, val in author_dict.items():
            if key not in valid_attributes :
                raise ValueError(f"Invalid Author attribute: {key}")
            setattr(author, key, val)

        return author


    def delete_author(
        self,
        author: Author
    ):
        self.session.delete(author)