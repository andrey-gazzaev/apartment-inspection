"""
This module contains the UsersController class.
"""

from fastapi import APIRouter, Depends
from starlette.responses import JSONResponse

from src.core.dtos.mappers.users_dtos_mapper import USERS_DTOS_MAPPER
from src.core.dtos.users.user_draft_dto import UserDraftDto
from src.core.dtos.users.user_dto import UserDto
from src.core.dtos.users.user_patch_dto import UserPatchDto
from src.core.models.app_error import AppError
from src.core.services.users import UsersService, get_users_service

router = APIRouter()

users_service_dependency = Depends(get_users_service)


@router.get("/users")
async def get_users(
    users_service: UsersService = users_service_dependency,
) -> JSONResponse:
    """
    This method returns all users.
    """

    users = users_service.get_all_users()
    users_dtos = [USERS_DTOS_MAPPER.map_user_to_user_dto(user).model_dump() for user in users]
    return JSONResponse(status_code=200, content={"users": users_dtos})


@router.get("/users/{user_id}")
async def get_user(
    user_id: int, users_service: UsersService = users_service_dependency
) -> JSONResponse:
    """
    This method returns a user by id.
    """

    try:
        user = users_service.get_user(user_id)
        user_dto = USERS_DTOS_MAPPER.map_user_to_user_dto(user)
        return JSONResponse(status_code=200, content=user_dto.model_dump())
    except AppError as error:
        return JSONResponse(
            status_code=400, content={"message": error.message}
        )


@router.post("/users")
async def create_user(
    user: UserDraftDto, users_service: UsersService = users_service_dependency
) -> JSONResponse:
    """
    This method creates a new user.
    """

    user_draft = USERS_DTOS_MAPPER.map_user_draft_dto_to_user_draft(user)
    try:
        new_user = users_service.create_user(user_draft)
        new_user_dto = USERS_DTOS_MAPPER.map_user_to_user_dto(new_user)
        return JSONResponse(status_code=201, content=new_user_dto.model_dump())
    except AppError as error:
        return JSONResponse(
            status_code=400, content={"message": error.message}
        )


@router.put("/users/{user_id}")
async def update_user(
    user_id: int, user: UserDraftDto, users_service: UsersService = users_service_dependency
) -> JSONResponse:
    """
    This method updates a user by id.
    """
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
        return JSONResponse(
            status_code=400, content={"message": error.message}
        )


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int, users_service: UsersService = users_service_dependency
) -> JSONResponse:
    """
    This method deletes a user by id.
    """
    try:
        users_service.delete_user(user_id)
        return JSONResponse(
            status_code=204,
            content={"message": "User deleted successfully"},
        )
    except AppError as error:
        return JSONResponse(
            status_code=400, content={"message": error.message}
        )


@router.patch("/users/{user_id}")
async def patch_user(
   user_id: int, user: UserPatchDto, users_service: UsersService = users_service_dependency
) -> JSONResponse:
    """
    This method patches a user by id.
    """
    try:
        old_user = USERS_DTOS_MAPPER.map_user_patch_dto_to_user_patch(user, user_id)
        updated_user = users_service.patch_user(old_user)
        updated_user_dto = USERS_DTOS_MAPPER.map_user_to_user_dto(updated_user)
        return JSONResponse(status_code=200, content=updated_user_dto.model_dump())
    except AppError as error:
        return JSONResponse(
            status_code=400, content={"message": error.message}
        )
