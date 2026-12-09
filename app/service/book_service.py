from app.schemas.book import BookCreate, BookUpdate
from ..exceptions.book_exceptions import BookNotFoundError, DuplicateBookError
from ..repositories.book_repository import BookRepository



class BookService:

    def __init__(self, repository: BookRepository):
        self.repository = repository

    def get_all_books(self):
        return self.repository.get_all_books()

    def get_book(self, book_id: int):
        target_book = self.repository.get_book_by_id(book_id)
        if target_book is None :
            raise BookNotFoundError(book_id)
        return target_book

    def create_book(self, book: BookCreate):
        title, author = book.title, book.author
        target_book = self.repository.find_by_title_and_author(title, author)
        if target_book is not None : 
            raise DuplicateBookError(title, author)
        return  self.repository.create_book(book)

    def replace_book(self, book_id: int, book: BookCreate):

        current_book = self.repository.get_book_by_id(book_id)

        if current_book is None : 
            raise BookNotFoundError(book_id)


        found_book = self.repository.find_by_title_and_author(book.title, book.author)

        if found_book is not None and found_book["id"] != book_id:
            raise DuplicateBookError(book.title, book.author)

        return self.repository.replace_book(book_id, book)

    def patch_book(self, book_id, update: BookUpdate):

        current_book = self.repository.get_book_by_id(book_id)

        if current_book is None : 
            raise BookNotFoundError(book_id)

        changes = update.model_dump(exclude_unset=True)

        candidate_book = {
            **current_book,
            **changes
        }

        if self.repository.has_duplicate(candidate_book):
            raise DuplicateBookError(candidate_book["title"], candidate_book["author"])
        
        return self.repository.update_book(book_id, changes)

    
    def delete_book(self, book_id):
        current_book = self.repository.get_book_by_id(book_id)

        if current_book is None : 
            raise BookNotFoundError(book_id)

        return self.repository.delete_book(book_id)
