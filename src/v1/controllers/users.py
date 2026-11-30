"""
This module contains the UsersController class.
"""

import os

import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from starlette.responses import JSONResponse

from src.authorizatio import bearer_scheme
from src.core.dtos.mappers.users_dtos_mapper import USERS_DTOS_MAPPER
from src.core.dtos.users.user_draft_dto import UserDraftDto
from src.core.dtos.users.user_dto import UserDto
from src.core.dtos.users.user_patch_dto import UserPatchDto
from src.core.models.app_error import AppError
from src.core.services.users import UsersService, get_users_service

router = APIRouter()
JWT_SECRET = os.getenv("JWT_SECRET")
users_service_dependency = Depends(get_users_service)
credentials_dependency = Depends(bearer_scheme)


@router.get("/users")
async def get_users(
    credentials: HTTPAuthorizationCredentials = credentials_dependency,
    users_service: UsersService = users_service_dependency,
) -> JSONResponse:
    """
    This method returns all users.
    """

    try:
        payload = jwt.decode(
            credentials.credentials,
            (JWT_SECRET or "").encode("utf-8"),
            algorithms=["HS256"],
        )
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token") from jwt.PyJWTError

    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid token")

    users = users_service.get_all_users()
    users_dtos = [
        USERS_DTOS_MAPPER.map_user_to_user_dto(user).model_dump() for user in users
    ]
    return JSONResponse(status_code=200, content={"users": users_dtos})


@router.get("/users/{user_id}")
async def get_user(
    user_id: int,
    credentials: HTTPAuthorizationCredentials = credentials_dependency,
    users_service: UsersService = users_service_dependency,
) -> JSONResponse:
    """
    This method returns a user by id.
    """

    try:
        payload = jwt.decode(
            credentials.credentials,
            (JWT_SECRET or "").encode("utf-8"),
            algorithms=["HS256"],
        )
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token") from jwt.PyJWTError

    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid token")

    try:
        user = users_service.get_user(user_id)
        user_dto = USERS_DTOS_MAPPER.map_user_to_user_dto(user)
        return JSONResponse(status_code=200, content=user_dto.model_dump())
    except AppError as error:
        return JSONResponse(status_code=400, content={"message": error.message})


@router.post("/users")
async def create_user(
    user: UserDraftDto,
    credentials: HTTPAuthorizationCredentials = credentials_dependency,
    users_service: UsersService = users_service_dependency,
) -> JSONResponse:
    """
    This method creates a new user.
    """

    try:
        payload = jwt.decode(
            credentials.credentials,
            (JWT_SECRET or "").encode("utf-8"),
            algorithms=["HS256"],
        )
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token") from jwt.PyJWTError

    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid token")

    user_draft = USERS_DTOS_MAPPER.map_user_draft_dto_to_user_draft(user)
    try:
        new_user = users_service.create_user(user_draft)
        new_user_dto = USERS_DTOS_MAPPER.map_user_to_user_dto(new_user)
        return JSONResponse(status_code=201, content=new_user_dto.model_dump())
    except AppError as error:
        return JSONResponse(status_code=400, content={"message": error.message})


@router.put("/users/{user_id}")
async def update_user(
    user_id: int,
    user: UserDraftDto,
    credentials: HTTPAuthorizationCredentials = credentials_dependency,
    users_service: UsersService = users_service_dependency,
) -> JSONResponse:
    """
    This method updates a user by id.
    """
    try:
        payload = jwt.decode(
            credentials.credentials,
            (JWT_SECRET or "").encode("utf-8"),
            algorithms=["HS256"],
        )
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token") from jwt.PyJWTError

    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid token")

    try:
        old_user = USERS_DTOS_MAPPER.map_user_dto_to_user(
            UserDto(
                user_id=user_id,
                first_name=user.first_name,
                last_name=user.last_name,
                email=user.email,
            )
        )
        updated_user = users_service.update_user(old_user)
        updated_user_dto = USERS_DTOS_MAPPER.map_user_to_user_dto(updated_user)
        return JSONResponse(status_code=200, content=updated_user_dto.model_dump())
    except AppError as error:
        return JSONResponse(status_code=400, content={"message": error.message})


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    credentials: HTTPAuthorizationCredentials = credentials_dependency,
    users_service: UsersService = users_service_dependency,
) -> JSONResponse:
    """
    This method deletes a user by id.
    """
    try:
        payload = jwt.decode(
            credentials.credentials,
            (JWT_SECRET or "").encode("utf-8"),
            algorithms=["HS256"],
        )
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token") from jwt.PyJWTError

    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid token")

    try:
        users_service.delete_user(user_id)
        return JSONResponse(
            status_code=204,
            content={"message": "User deleted successfully"},
        )
    except AppError as error:
        return JSONResponse(status_code=400, content={"message": error.message})


@router.patch("/users/{user_id}")
async def patch_user(
    user_id: int,
    user: UserPatchDto,
    credentials: HTTPAuthorizationCredentials = credentials_dependency,
    users_service: UsersService = users_service_dependency,
) -> JSONResponse:
    """
    This method patches a user by id.
    """
    try:
        payload = jwt.decode(
            credentials.credentials,
            (JWT_SECRET or "").encode("utf-8"),
            algorithms=["HS256"],
        )
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token") from jwt.PyJWTError

    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid token")

    try:
        old_user = USERS_DTOS_MAPPER.map_user_patch_dto_to_user_patch(user, user_id)
        updated_user = users_service.patch_user(old_user)
        updated_user_dto = USERS_DTOS_MAPPER.map_user_to_user_dto(updated_user)
        return JSONResponse(status_code=200, content=updated_user_dto.model_dump())
    except AppError as error:
        return JSONResponse(status_code=400, content={"message": error.message})
