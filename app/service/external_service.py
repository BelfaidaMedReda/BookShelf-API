import httpx
from ..exceptions.external_service_exceptions import (
    ExternalServiceTimeoutError, 
    ExternalServiceResponseError, 
    ExternalServiceConnectionError
)


class ExternalService :

    def __init__(self, client: httpx.AsyncClient):
        self.client = client

    async def get_external_post(self, url: str):

        try:
            response = await self.client.get(url, timeout=5)
            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError:
            raise ExternalServiceResponseError(response.status_code)

        except httpx.TimeoutException:
            raise ExternalServiceTimeoutError()

        except httpx.RequestError:
            raise ExternalServiceConnectionError()