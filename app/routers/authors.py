from typing import Annotated
from fastapi import APIRouter, Depends, Path
from app.schemas.error import ErrorResponse
from app.utils.logger import logger
from app.dependencies import get_author_service
from app.schemas.author import AuthorCreate, AuthorReplace, AuthorResponse, AuthorUpdate
from app.service.author_service import AuthorService

AUTHOR_NOT_FOUND_RESPONSE = {
    404 : {"model": ErrorResponse, 
            "description" : "Author not found in the library",
            "content" : {
                "application/json": {
                    "example": {
                        "detail": "Author with ID 42 not found"
                    }
                }
            }
    }
}

AUTHOR_DENIED_DELETION_RESPONSE = {
    409 : {"model": ErrorResponse,
           "description" : "Cannot delete this author because one or more books are associated with it"
    }
}


AuthorId = Annotated[int, Path(description="Unique identifier of the author", gt=0)]
router = APIRouter(prefix="/authors", tags=["Author API"])

@router.get("/", response_model=list[AuthorResponse])
def read_authors(service: AuthorService = Depends(get_author_service)):
    return service.get_all_authors()

@router.get("/{author_id}",
            response_model=AuthorResponse,
            responses={
                **AUTHOR_NOT_FOUND_RESPONSE,
            },
            response_description="Author successfully retrieved")
def read_author(author_id: AuthorId,
                service: AuthorService = Depends(get_author_service)):
    return service.get_author(author_id)

@router.post("/", 
             status_code=201, 
             response_model=AuthorResponse,
             responses= {**AUTHOR_NOT_FOUND_RESPONSE},
             summary="Create a new author",
             description="Create a new author in the library",
             response_description="Successfully created an author")
def create_author(author: AuthorCreate,
                  service: AuthorService = Depends(get_author_service)):
    created_author = service.create_author(author)
    logger.info(
        "Author successfully created",
        extra={"author_id": created_author.id}
    )
    return created_author

@router.put("/{author_id}",
            status_code=200,
            responses= {**AUTHOR_NOT_FOUND_RESPONSE},
            response_model=AuthorResponse)
def replace_author(author_id: AuthorId, 
                 author: AuthorReplace,
                 service: AuthorService = Depends(get_author_service)):
    return service.replace_author(author_id, author)

@router.patch("/{author_id}",
              status_code=200,
              responses= {**AUTHOR_NOT_FOUND_RESPONSE,
                          422: {
                                "model": ErrorResponse,
                                "description": "Empty update payload is not allowed"
                            }
              },
              response_model=AuthorResponse)
def patch_author(author_id: AuthorId, 
               author: AuthorUpdate,
               service: AuthorService = Depends(get_author_service)):
    return service.patch_author(author_id, author)

@router.delete("/{author_id}",
               status_code=204,
               responses={**AUTHOR_NOT_FOUND_RESPONSE, **AUTHOR_DENIED_DELETION_RESPONSE})
def delete_author(author_id: AuthorId,
                service: AuthorService = Depends(get_author_service)):
    service.delete_author(author_id)