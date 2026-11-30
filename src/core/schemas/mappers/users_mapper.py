"""
This module contains the UsersSchemasMapper class.
"""
from src.core.models.register_data import RegisterData
from src.core.models.user import User
from src.core.models.user_draft import UserDraft
from src.core.models.user_patch import UserPatch
from src.core.schemas.user import UserSchema


class UsersSchemasMapper:
    """
    UsersSchemasMapper class.
    """

    def __init__(self) -> None:
        pass

    def map_user_schema_to_user(self, user_schema: UserSchema) -> User:
        """
        This method maps the UserSchema to the User model.
        """
        return User(
            user_id=user_schema.user_id,
            first_name=user_schema.first_name,
            last_name=user_schema.last_name,
            email=user_schema.email
        )

    def map_user_draft_to_user_schema(self, user_draft: UserDraft) -> UserSchema:
        """
        This method maps the UserDraft to the UserSchema model.
        """
        return UserSchema(
            first_name=user_draft.first_name,
            last_name=user_draft.last_name,
            email=user_draft.email
        )

    def map_user_to_user_schema(self, user: User) -> UserSchema:
        """
        This method maps the User to the UserSchema model.
        """
        return UserSchema(
            user_id=user.user_id,
            first_name=user.first_name,
            last_name=user.last_name,
            email=user.email
        )

    def map_user_patch_to_user_schema(self, user: UserPatch) -> UserSchema:
        """
        This method maps the UserPatch to the UserSchema model.
        """
        return UserSchema(
            user_id=user.user_id,
            first_name=user.first_name,
            last_name=user.last_name,
            email=user.email
        )
        
USER_SCHEMAS_MAPPER = UsersSchemasMapper()
"""
This is the instance of the UsersSchemasMapper class.
"""