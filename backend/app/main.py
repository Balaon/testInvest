from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.analysis import router as analysis_router
from app.api.routes.auth import router as auth_router
from app.api.routes.cabinet import router as cabinet_router
from app.api.routes.system import router as system_router
from app.api.routes.trading import router as trading_router
from app.core.config import settings
from app.db.session import Base, engine
from app.services.order_orchestrator import OrderOrchestrator

app = FastAPI(title=settings.app_name, version="0.1.0")
orchestrator = OrderOrchestrator(
    mode=settings.trading_mode,
    token=settings.tinkoff_api_token,
    broker_account_id=settings.tinkoff_broker_account_id,
    allow_margin=settings.allow_margin_trading,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(system_router)
app.include_router(auth_router)
app.include_router(cabinet_router)
app.include_router(trading_router)
app.include_router(analysis_router)


@app.on_event("startup")
async def on_startup() -> None:
    Base.metadata.create_all(bind=engine)
    await orchestrator.start()


@app.on_event("shutdown")
async def on_shutdown() -> None:
    await orchestrator.stop()
