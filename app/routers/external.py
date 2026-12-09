from fastapi import APIRouter, Depends
from ..utils.logger import logger
from app.dependencies import get_external_service
from app.service.external_service import ExternalService

router = APIRouter(prefix="/external", tags=["External APIs"])

@router.get("/posts/{post_id}")
async def get_post(post_id: int,
                   external_service: ExternalService = Depends(get_external_service)):
    target_url = f"https://jsonplaceholder.typicode.com/posts/{post_id}"
    logger.info("Calling external API")
    return await external_service.get_external_post(target_url)