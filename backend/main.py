from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.portfolio import router as portfolio_router
from config import settings
from api.market import router as market_router
from api.insights import router as insights_router
from api.analytics import router as analytics_router
app = FastAPI(title="CryptoVision API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)
app.include_router(insights_router)
app.include_router(analytics_router)
app.include_router(market_router)
@app.get("/api/health")
def health():
    key = settings.coingecko_api_key.get_secret_value()
    return {
        "status": "ok",
        "coingecko_key_set": key not in ("", "paste_your_key_here"),
    }
app.include_router(portfolio_router)