from repositories.user_repository import (
    UserRepository,
    user_repository,
)
from schemas.user import UserCreate, UserUpdate


class UserNotFoundError(Exception):
    pass


class UsernameAlreadyExistsError(Exception):
    pass


class UserService:
    def __init__(self, repository: UserRepository):
        self.repository = repository

    def create_user(self, payload: UserCreate) -> dict:
        if self.repository.username_exists(payload.username):
            raise UsernameAlreadyExistsError(
                "Bu kullanıcı adı zaten kullanılıyor."
            )

        return self.repository.create(payload.model_dump())

    def get_users(self) -> list[dict]:
        return self.repository.get_all()

    def get_user(self, user_id: int) -> dict:
        user = self.repository.get_by_id(user_id)

        if user is None:
            raise UserNotFoundError("Kullanıcı bulunamadı.")

        return user

    def update_user(
        self,
        user_id: int,
        payload: UserUpdate,
    ) -> dict:
        self.get_user(user_id)

        if self.repository.username_exists(
            payload.username,
            exclude_user_id=user_id,
        ):
            raise UsernameAlreadyExistsError(
                "Bu kullanıcı adı zaten kullanılıyor."
            )

        return self.repository.update(
            user_id=user_id,
            user_data=payload.model_dump(),
        )

    def delete_user(self, user_id: int) -> None:
        self.get_user(user_id)
        self.repository.delete(user_id)


user_service = UserService(user_repository)