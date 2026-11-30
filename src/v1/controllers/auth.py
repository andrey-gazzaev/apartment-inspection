""" "
This module contains the AuthController class
"""

import os

import jwt
from fastapi import APIRouter, Cookie, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from starlette.responses import JSONResponse

from src.authorizatio import bearer_scheme
from src.core.dtos.mappers.auth_dtos_mapper import AUTH_DTOS_MAPPER
from src.core.dtos.mappers.users_dtos_mapper import USERS_DTOS_MAPPER
from src.core.dtos.users.login_data_dto import LoginDataDto
from src.core.dtos.users.register_data_dto import RegisterDataDto
from src.core.models.app_error import AppError
from src.core.services.auth import AuthService, get_auth_service

router = APIRouter()

auth_service_dependency = Depends(get_auth_service)
REFRESH_TOKEN_EXPIRE_MINUTES = os.getenv("REFRESH_TOKEN_EXPIRE_MINUTES")
credentials_dependency = Depends(bearer_scheme)
JWT_SECRET = os.getenv("JWT_SECRET")


@router.post("/login")
async def login(
    login_data_dto: LoginDataDto,
    auth_service: AuthService = auth_service_dependency,
) -> JSONResponse:
    """
    Login the user.
    """
    login_data = AUTH_DTOS_MAPPER.map_login_data_dto_to_login_data(login_data_dto)
    try:
        token = auth_service.login(login_data)
    except AppError as error:
        return JSONResponse(status_code=400, content={"message": error.message})

    response = JSONResponse(status_code=200, content={"token": token.access_token})
    response.set_cookie(
        key="refresh_token",
        value=token.refresh_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=int(REFRESH_TOKEN_EXPIRE_MINUTES or 0) * 60,
        path="/api/v1",
    )
    return response


@router.post("/register")
async def register(
    register_data_dto: RegisterDataDto,
    auth_service: AuthService = auth_service_dependency,
) -> JSONResponse:
    """
    Register the user.
    """
    register_data = AUTH_DTOS_MAPPER.map_register_data_dto_to_register_data(
        register_data_dto
    )
    try:
        token = auth_service.register(register_data)
    except AppError as error:
        return JSONResponse(status_code=400, content={"message": error.message})
    response = JSONResponse(status_code=200, content={"token": token.access_token})
    response.set_cookie(
        key="refresh_token",
        value=token.refresh_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=int(REFRESH_TOKEN_EXPIRE_MINUTES or 0) * 60,
        path="/api/v1",
    )
    return response


@router.post("/logout")
async def logout(
    auth_service: AuthService = auth_service_dependency,
    refresh_token_value: str | None = Cookie(default=None, alias="refresh_token"),
) -> JSONResponse:
    """
    Logout the user.
    """
    if refresh_token_value is None:
        raise HTTPException(status_code=401, detail="Unauthorized")

    try:
        auth_service.logout(refresh_token_value)
        response = JSONResponse(status_code=200, content={"message": "Logged out successfully"})
        response.delete_cookie(key="refresh_token", path="/api/v1")
        return response
    except AppError as error:
        return JSONResponse(status_code=400, content={"message": error.message})

@router.post("/refresh-token")
async def refresh_token(
    refresh_token_value: str | None = Cookie(default=None, alias="refresh_token"),
    auth_service: AuthService = auth_service_dependency,
) -> JSONResponse:
    """
    Refresh the token.
    """
    if refresh_token_value is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    try:
        token = auth_service.refresh_token(refresh_token_value)
        response = JSONResponse(status_code=200, content={"token": token.access_token})
        response.set_cookie(
            key="refresh_token",
            value=token.refresh_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=int(REFRESH_TOKEN_EXPIRE_MINUTES or 0) * 60,
            path="/api/v1",
        )
        return response
    except AppError as error:
        return JSONResponse(status_code=400, content={"message": error.message})


@router.get("/profile")
async def get_profile(
    auth_service: AuthService = auth_service_dependency,
    credentials: HTTPAuthorizationCredentials = credentials_dependency,
) -> JSONResponse:
    """
    Get the profile of the current user.
    """
    try:
        payload = jwt.decode(
            credentials.credentials,
            (JWT_SECRET or "").encode("utf-8"),
            algorithms=["HS256"],
        )
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token") from jwt.PyJWTError

    user_id = payload.get("sub")
    if payload.get("type") != "access" or user_id is None:
        raise HTTPException(status_code=401, detail="Invalid token")

    try:
        user = auth_service.get_profile(int(user_id))
        user_dto = USERS_DTOS_MAPPER.map_user_to_user_dto(user)
        return JSONResponse(status_code=200, content=user_dto.model_dump())
    except AppError as error:
        return JSONResponse(status_code=400, content={"message": error.message})
