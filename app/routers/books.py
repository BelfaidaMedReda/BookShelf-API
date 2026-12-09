from app.schemas.error import ErrorResponse
from fastapi import APIRouter, Request, Response, Depends, BackgroundTasks, Path
from app.schemas.book import BookCreate, BookUpdate, BookResponse
from app.dependencies import get_book_service
from app.service.book_service import BookService
from app.utils.logger import logger

router = APIRouter(prefix="/books", tags=["Book API"])

@router.get("/", response_model=list[BookResponse])
def read_items(service: BookService = Depends(get_book_service)):
    return service.get_all_books()

@router.get("/{book_id}",
            response_model=BookResponse,
            responses={
                404 : {"model": ErrorResponse, 
                       "description" : "Book not found in the library",
                       "content" : {
                           "application/json": {
                                "example": {
                                    "detail": "Book with ID 42 not found"
                                }
                            }
                       }
                },
                422 : {"description" : "Unprocessable Request",
                       "content" : {
                           "application/json": {
                                "example": {
                                    "detail": {
                                        "type": "greater_than",
                                        "loc": [
                                            "path",
                                            "book_id"
                                        ],
                                        "msg": "Input should be greater than 0",
                                        "input": "-6",
                                        "ctx": {
                                            "gt": 0
                                        }
                                    }
                               }
                            }
                       }
                }
            },
            response_description="Book successfully retrieved")
def read_item(book_id: int = Path(
                description="Unique identifier of the book",
                gt = 0,
                example=42
              ),
              service: BookService = Depends(get_book_service)):
    return service.get_book(book_id)

@router.post("/", 
             status_code=201, 
             response_model=BookResponse, 
             summary="Create a new book",
             description="Create a new book in the library",
             response_description="Successfully created a book")
def create_book(book: BookCreate,
                service: BookService = Depends(get_book_service)):

    created_book = service.create_book(book)

    logger.info(
        "Book successfully created",
        extra={"book_id": created_book["id"]}
    )

    return created_book

@router.put("/{book_id}", status_code=200, response_model=BookResponse)
def replace_book(book_id: int, 
                 book: BookCreate,
                 service: BookService = Depends(get_book_service)):
    return service.replace_book(book_id, book)

@router.patch("/{book_id}", status_code=200, response_model=BookResponse)
def patch_book(book_id: int, 
               book: BookUpdate,
               service: BookService = Depends(get_book_service)):
    return service.patch_book(book_id, book)

@router.delete("/{book_id}", status_code=204)
def delete_book(book_id: int,
                service: BookService = Depends(get_book_service)):
    service.delete_book(book_id)
    return Response(status_code=204)
