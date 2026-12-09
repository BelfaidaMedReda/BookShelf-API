import httpx
from fastapi import Depends, Request
from app.service.external_service import ExternalService
from .repositories.book_repository import BookRepository
from .service.book_service import BookService


def get_book_repository():
    return BookRepository()

def get_book_service(repository: BookRepository = Depends(get_book_repository)):
    return BookService(repository)

def get_http_client(request: Request):
    return request.app.state.http_client

def get_external_service(client: httpx.AsyncClient = Depends(get_http_client)):
    return ExternalService(client)