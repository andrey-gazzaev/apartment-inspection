"""
This module contains the main application.
"""

from fastapi import FastAPI

from src.v1.controllers import users

app = FastAPI()

app.include_router(users.router, prefix="/v1", tags=["users"])
