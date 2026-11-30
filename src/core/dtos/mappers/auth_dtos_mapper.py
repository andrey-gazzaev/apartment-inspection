from src.core.dtos.users.login_data_dto import LoginDataDto
from src.core.dtos.users.register_data_dto import RegisterDataDto
from src.core.models.login_data import LoginData
from src.core.models.register_data import RegisterData


class AuthDtosMapper:
    """
    Auth DTOs mapper.
    """

    def __init__(self) -> None:
        pass

    def map_login_data_dto_to_login_data(
        self, login_data_dto: LoginDataDto
    ) -> LoginData:
        """
        This method maps the LoginDataDto to the LoginData model.
        """
        return LoginData(email=login_data_dto.email, password=login_data_dto.password)

    def map_register_data_dto_to_register_data(
        self, register_data_dto: RegisterDataDto
    ) -> RegisterData:
        """
        This method maps the RegisterDataDto to the RegisterData model.
        """
        return RegisterData(
            first_name=register_data_dto.first_name,
            last_name=register_data_dto.last_name,
            email=register_data_dto.email,
            password=register_data_dto.password,
        )

AUTH_DTOS_MAPPER: AuthDtosMapper = AuthDtosMapper()
"""
This is the instance of the AuthDtosMapper class.
"""