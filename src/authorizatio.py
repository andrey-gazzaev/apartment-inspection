"""
This module contains the authorization.
"""
from fastapi.security import HTTPBearer

bearer_scheme = HTTPBearer()
