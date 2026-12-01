"""ASGI application entry point."""

from fastapi import FastAPI

app = FastAPI(
    title="Powerplant Production Plan API",
    description="API for calculating a power production plan.",
    version="0.1.0",
)
