from typing import NoReturn

from sqlalchemy.exc import IntegrityError
from app.exceptions.author_exceptions import AuthorNotFoundError, AuthorHasBooksError
from app.database.models import Author
from app.schemas.author import AuthorCreate, AuthorUpdate, AuthorReplace
from app.repositories.author_repository import AuthorRepository
from app.exceptions.base import EmptyUpdateError 

class AuthorService:

    def __init__(self, repository: AuthorRepository):
        self.repository = repository

    def get_all_authors(self) -> list[Author]:
        return self.repository.get_all_authors()

    def get_author(self, author_id: int) -> Author:
        target_author = self.repository.get_author_by_id(author_id)

        if target_author is None:
            raise AuthorNotFoundError(author_id)

        return target_author

    def create_author(self, author_data: AuthorCreate) -> Author:        
        with self.repository.session.begin():

            author_dict = author_data.model_dump()
            new_author = self.repository.create_author(author_dict)

        return new_author

    def replace_author(self, author_id: int, author_data: AuthorReplace) -> Author: 
        with self.repository.session.begin():
            current_author = self.repository.get_author_by_id(author_id)
            if current_author is None :
                raise AuthorNotFoundError(author_id)
            author_dict = author_data.model_dump()
            new_author = self.repository.update_author(current_author, author_dict)

        return new_author

    def patch_author(self, author_id: int, author_data: AuthorUpdate) -> Author: 
        with self.repository.session.begin():
            current_author = self.repository.get_author_by_id(author_id)
            if current_author is None :
                raise AuthorNotFoundError(author_id)
            author_dict = author_data.model_dump(exclude_unset=True)
            if not author_dict :
                raise EmptyUpdateError()
            new_author = self.repository.update_author(current_author, author_dict)
        return new_author

    def delete_author(self, author_id: int) -> None:
        try :
            with self.repository.session.begin():
                target_author = self.repository.get_author_by_id(author_id)
                if target_author is None :
                    raise AuthorNotFoundError(author_id)
                self.repository.delete_author(target_author)

        except IntegrityError as exc:
            self._handle_integrity_error(exc, author_id)


    def _handle_integrity_error(
        self,
        exc: IntegrityError,
        author_id: int
    ) -> NoReturn:

        constraint_name = getattr(
            getattr(exc.orig, "diag", None),
            "constraint_name",
            None
        )

        if constraint_name == "fk_books_author_id_authors":
            raise AuthorHasBooksError(author_id) from exc

        raise exc