from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db.mongodb import (
    close_mongodb_connection,
    connect_to_mongodb,
)
from app.routers.cart_router import router as cart_router
from app.routers.order_router import router as order_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_mongodb()
    yield
    await close_mongodb_connection()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(
    cart_router,
    prefix=settings.API_PREFIX,
)

app.include_router(
    order_router,
    prefix=settings.API_PREFIX,
)


@app.get("/")
async def root():
    return {"message": "Order Service is running"}

@app.get("/health")
async def health_check():
    return {
        "status": "UP",
        "service": "Order Service",
    }