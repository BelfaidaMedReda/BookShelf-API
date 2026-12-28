import time
import uuid
import httpx
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from app.utils import logger
from app.utils.request_context import request_id_var
from app.routers.books import router as books_router
from app.routers.external import router as external_router
from app.exceptions.base import ApplicationError
from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    app.state.http_client = httpx.AsyncClient()

    yield

    # Shutdown
    await app.state.http_client.aclose()

app = FastAPI(
    lifespan=lifespan,
    title=settings.app_name,
    debug=settings.debug,
    version=settings.api_version
)

app.include_router(books_router)
app.include_router(external_router)


@app.exception_handler(ApplicationError)
async def book_exception_handler(
    request: Request,
    exc: ApplicationError
):
    
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": str(exc)}
    )

@app.exception_handler(OperationalError)
async def database_error_handler(
    request: Request,
    exc: OperationalError
):
    logger.error(
        "Database operational error",
        exc_info=exc
    )

    return JSONResponse(
        status_code=503,
        content={
            "detail": "Database service is temporarily unavailable"
        }
    )

@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_error_handler(
    request: Request,
    exc: SQLAlchemyError
):
    logger.exception("Unexpected SQLAlchemy error")

    return JSONResponse(
        status_code=500,
        content={
            "detail": "An internal database error occurred"
        }
    )

@app.middleware("http")
async def add_process_time(request: Request, call_next):

    starting_time = time.perf_counter()

    request_id = request.headers.get("X-Request-ID")

    
    if not request_id:
        request_id = str(uuid.uuid4())

    request.state.request_id = request_id
    token = request_id_var.set(request_id)


    try:
        response = await call_next(request)

        duration = time.perf_counter() - starting_time

        response.headers["X-Process-Time"] = str(duration)
        response.headers["X-Request-ID"] = request_id

        return response

    finally:
        duration = time.perf_counter() - starting_time
        print(
            f"Request ID: {request_id} | "
            f"Duration: {duration:.6f}s"
        )
        request_id_var.reset(token)

@app.get("/")
def read_root():
    return {"Hello": "world"}