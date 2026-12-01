""" "
This module contains the UsersService class.
"""

from fastapi import Depends

from src.core.models.user import User
from src.core.models.user_draft import UserDraft
from src.core.models.user_patch import UserPatch
from src.core.repositories.users import UsersRepository, get_users_repository
from src.core.schemas.mappers.users_mapper import USER_SCHEMAS_MAPPER

users_repository_dependency = Depends(get_users_repository)


class UsersService:
    """
    This class contains the methods to interact with the users.
    """

    def __init__(self, users_repository: UsersRepository):
        """
        This method initializes the UsersService.
        """
        self.users_repository = users_repository

    def get_all_users(self) -> list[User]:
        """
        This method returns all users.
        """
        users_schemas = self.users_repository.get_all_users()
        users = [
            USER_SCHEMAS_MAPPER.map_user_schema_to_user(user_schema)
            for user_schema in users_schemas
        ]
        return users

    def get_user(self, user_id: int) -> User:
        """
        This method returns a user by id.
        """
        user_schema = self.users_repository.get_user(user_id)
        return USER_SCHEMAS_MAPPER.map_user_schema_to_user(user_schema)

    def create_user(self, user: UserDraft) -> User:
        """
        This method creates a new user.
        """
        user_draft_schema = USER_SCHEMAS_MAPPER.map_user_draft_to_user_schema(user)
        new_user = self.users_repository.create_user(user_draft_schema)
        return USER_SCHEMAS_MAPPER.map_user_schema_to_user(new_user)

    def update_user(self, user: User) -> User:
        """
        This method updates a user.
        """
        user_schema = USER_SCHEMAS_MAPPER.map_user_to_user_schema(user)
        updated_user = self.users_repository.update_user(user_schema)
        return USER_SCHEMAS_MAPPER.map_user_schema_to_user(updated_user)

    def delete_user(self, user_id: int) -> None:
        """
        This method deletes a user by id.
        """

        return self.users_repository.delete_user(user_id)

    def patch_user(self, user: UserPatch) -> User:
        """
        This method patches a user.
        """
        user_schema = USER_SCHEMAS_MAPPER.map_user_patch_to_user_schema(user)
        patched_user = self.users_repository.patch_user(user_schema)
        return USER_SCHEMAS_MAPPER.map_user_schema_to_user(patched_user)


def get_users_service(
    users_repository: UsersRepository = users_repository_dependency,
) -> UsersService:
    """
    This function returns the users service.
    """
    return UsersService(users_repository)
