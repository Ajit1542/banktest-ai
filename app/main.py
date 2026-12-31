import time
from uuid import uuid4

from fastapi import FastAPI, Request

from app.core.logger import get_logger
from app.core.request_context import request_id_context

from app.api.routes import health, banking, accounts
from app.api.routes import test_cases

app = FastAPI(title="BankTest AI")

logger = get_logger(__name__)


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):

    request_id = str(uuid4())
    token = request_id_context.set(request_id)
    start_time = time.perf_counter()

    logger.info(
        "Request started | method=%s | path=%s",
        request.method,
        request.url.path
    )

    try:
        response = await call_next(request)

        execution_time = time.perf_counter() - start_time

        response.headers["X-Request-ID"] = request_id

        logger.info(
            "Request completed | status_code=%s | duration=%.4fs",
            response.status_code,
            execution_time
        )

        return response

    except Exception:
        logger.exception(
            "Request failed | method=%s | path=%s",
            request.method,
            request.url.path
        )
        raise

    finally:
        request_id_context.reset(token)


# Register API routers
app.include_router(health.router)
app.include_router(banking.router)
app.include_router(accounts.router)
app.include_router(test_cases.router)