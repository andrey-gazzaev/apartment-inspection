"""
This module contains the UsersDtosMapper class.
"""

from src.core.dtos.users.user_draft_dto import UserDraftDto
from src.core.dtos.users.user_dto import UserDto
from src.core.dtos.users.user_patch_dto import UserPatchDto
from src.core.models.user import User
from src.core.models.user_draft import UserDraft
from src.core.models.user_patch import UserPatch


class UsersDtosMapper:
    """
    This class contains the methods to map the UsersDtos to the User models.
    """

    def __init__(self) -> None:
        pass

    def map_user_draft_dto_to_user_draft(
        self, user_draft_dto: UserDraftDto
    ) -> UserDraft:
        """
        This method maps the UserDraftDto to the UserDraft model.
        """
        return UserDraft(
            first_name=user_draft_dto.first_name,
            last_name=user_draft_dto.last_name,
            email=user_draft_dto.email,
        )

    def map_user_dto_to_user(self, user_dto: UserDto) -> User:
        """
        This method maps the UserDto to the User model.
        """
        return User(
            first_name=user_dto.first_name,
            last_name=user_dto.last_name,
            email=user_dto.email,
            user_id=user_dto.user_id,
        )

    def map_user_to_user_dto(self, user: User) -> UserDto:
        """
        This method maps the User to the UserDto model.
        """
        return UserDto(
            user_id=user.user_id,
            first_name=user.first_name,
            last_name=user.last_name,
            email=user.email,
        )

    def map_user_patch_dto_to_user_patch(
        self, user_patch_dto: UserPatchDto, user_id: int
    ) -> UserPatch:
        """
        This method maps the UserPatchDto to the UserPatch model.
        """
        return UserPatch(
            user_id=user_id,
            first_name=user_patch_dto.first_name,
            last_name=user_patch_dto.last_name,
            email=user_patch_dto.email,
        )


USERS_DTOS_MAPPER: UsersDtosMapper = UsersDtosMapper()
"""
This is the instance of the UsersDtosMapper class.
"""
