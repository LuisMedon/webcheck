from fastapi import FastAPI, Query
import asyncio
from app.services.http_checker import HTTPChecker
from app.services.ssl_checker import SSLChecker

app = FastAPI(
    title="WebCheck API",
    version="1",
    description="API to check website HTTP status and SSL information."
)

@app.get("/health")
async def health():
    """Simple health check endpoint."""
    return {"status": "ok", "service": "webcheck", "version": "1"}


# ---------------- HTTP Check ----------------
@app.get("/check/http")
async def check_http(
    url: str = Query(..., description="Website URL to check (HTTP/HTTPS)"),
    timeout: float = Query(10.0, description="Timeout in seconds")
):
    """
    Performs only the HTTP check.
    Example: /check/http?url=https://example.com
    """
    http_checker = HTTPChecker(url, timeout)
    result = await http_checker.check()
    return {"url": url, "http": result}


# ---------------- SSL Check ----------------
@app.get("/check/ssl")
async def check_ssl(
    url: str = Query(..., description="HTTPS URL to check SSL certificate for"),
    timeout: float = Query(10.0, description="Timeout in seconds")
):
    """
    Performs only the SSL certificate check.
    Example: /check/ssl?url=https://example.com
    """
    ssl_checker = SSLChecker(url, timeout)
    result = await ssl_checker.check()
    return {"url": url, "ssl": result}


# ---------------- Combined Check ----------------
@app.get("/check")
async def check_both(
    url: str = Query(..., description="Website URL to check"),
    timeout: float = Query(10.0, description="Timeout in seconds")
):
    """
    Performs both HTTP and SSL checks in parallel.
    Example: /check?url=https://example.com
    """
    http_checker = HTTPChecker(url, timeout)
    ssl_checker = SSLChecker(url, timeout)

    http_task = asyncio.create_task(http_checker.check())
    ssl_task = asyncio.create_task(ssl_checker.check())

    http_result, ssl_result = await asyncio.gather(http_task, ssl_task)

    return {
        "url": url,
        "http": http_result,
        "ssl": ssl_result
    }
