from app.schemas.book import BookCreate, BookUpdate
from ..exceptions.book_exceptions import DuplicateBookError


# Library books

ALL_BOOKS = {
    10 : {"id": 10, "title": "Clean Code", "author": "Robert C. Martin", "year": 2008},
    25 : {"id": 25, "title": "Clean Code", "author": "Robert C. Martin", "year": 2008},
}



class BookRepository:

    def get_all_books(self):
        return list(ALL_BOOKS.values())

    def contains_book(self, book_id: int):
        return book_id in ALL_BOOKS

    def get_new_id(self):
        new_id = max(ALL_BOOKS.keys()) + 1
        return new_id


    def has_duplicate(self, book):
        for other_book in ALL_BOOKS.values():
            if other_book["title"] == book["title"] and other_book["author"] == book["author"] and other_book["id"] != book["id"] :
                return True
        return False

    def get_book_by_id(self, book_id: int):
        return ALL_BOOKS.get(book_id)

    def find_by_title_and_author(self, title: str, author: str):
        for book in ALL_BOOKS.values():
            if book["title"] == title and book["author"] == author:
                return book
        return None


    def create_book(self, book:BookCreate):
        new_id = self.get_new_id()
        new_book = book.model_dump() 
        new_book["id"] = new_id
        ALL_BOOKS[new_id] = new_book
        return ALL_BOOKS[new_id]

    def update_book(self, book_id: int, book: BookUpdate):
        ALL_BOOKS[book_id].update(book)
        return ALL_BOOKS[book_id]

    def replace_book(self, book_id: int, book: BookCreate):
        new_book = book.model_dump()
        new_book["id"] = book_id
        ALL_BOOKS[book_id] = new_book
        return ALL_BOOKS[book_id]

    def delete_book(self, book_id):
        ALL_BOOKS.pop(book_id)