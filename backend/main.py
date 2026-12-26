import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from api.auth import router as auth_router
from api.analytics import router as analytics_router
from api.insights import router as insights_router
from api.market import router as market_router
from api.portfolio import router as portfolio_router
from config import settings

logger = logging.getLogger("cryptovision")
app = FastAPI(title="CryptoVision API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)

for router in ( auth_router,market_router, portfolio_router, analytics_router, insights_router):
    app.include_router(router)


@app.exception_handler(SQLAlchemyError)
def database_error(request: Request, exc: SQLAlchemyError):
    logger.error("Database error on %s: %s", request.url.path, type(exc).__name__)
    return JSONResponse(status_code=503, content={"detail": "Database unavailable"})


@app.get("/api/health")
def health():
    key = settings.coingecko_api_key.get_secret_value()
    return {"status": "ok", "coingecko_key_set": key not in ("", "paste_your_key_here")}