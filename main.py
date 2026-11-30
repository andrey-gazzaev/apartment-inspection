"""
This module contains the main application.
"""

from fastapi import FastAPI

from src.v1.controllers import auth, users


app = FastAPI()

app.include_router(auth.router, prefix="/api/v1", tags=["auth"])
app.include_router(users.router, prefix="/api/v1", tags=["users"])
