from fastapi import FastAPI

from app.api.errors import register_exception_handlers
from app.api.router import api_router

app = FastAPI()
register_exception_handlers(app)
app.include_router(api_router)
