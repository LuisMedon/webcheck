import httpx
from datetime import datetime
from typing import Dict, Any

class HTTPChecker:

    def __init__(self, url: str, timeout: float = 10.0):
        self.url = url
        self.timeout = timeout

    async def check(self) -> Dict[str, Any]:
        
        async with httpx.AsyncClient(follow_redirects=True, timeout=self.timeout) as client:
            try:
                start_time = datetime.utcnow()
                response = await client.get(self.url)
                elapsed = (datetime.utcnow() - start_time).total_seconds()

                return {
                    "status_code": response.status_code,
                    "final_url": str(response.url),
                    "elapsed_seconds": elapsed,
                    "headers": dict(response.headers),
                }

            except httpx.RequestError as e:
                return {"error": "http_request_error", "message": str(e)}

            except Exception as e:
                return {"error": "unexpected_error", "message": str(e)}
