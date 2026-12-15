import httpx
from fastapi import Depends, Request
from collections.abc import Generator
from sqlalchemy.orm import Session

from app.database.database import SessionLocal
from app.service.external_service import ExternalService
from .repositories.book_repository import BookRepository
from .service.book_service import BookService


def get_db() -> Generator[Session, None, None] :
    db = SessionLocal()
    try : 
        yield db
    finally :
        db.close() 

def get_book_repository(session: Session = Depends(get_db)):
    return BookRepository(session)

def get_book_service(repository: BookRepository = Depends(get_book_repository)):
    return BookService(repository)

def get_http_client(request: Request):
    return request.app.state.http_client

def get_external_service(client: httpx.AsyncClient = Depends(get_http_client)):
    return ExternalService(client) 