from models.user import User
from repositories.user_repository import UserRepository
from schemas.user import UserCreate, UserUpdate


class UserNotFoundError(Exception):
    pass


class UsernameAlreadyExistsError(Exception):
    pass


class UserService:
    def __init__(self, repository: UserRepository):
        self.repository = repository

    def create_user(self, payload: UserCreate) -> User:
        if self.repository.username_exists(payload.username):
            raise UsernameAlreadyExistsError(
                "Bu kullanıcı adı zaten kullanılıyor."
            )

        return self.repository.create(
            payload.model_dump()
        )

    def get_users(self) -> list[User]:
        return self.repository.get_all()

    def get_user(self, user_id: int) -> User:
        user = self.repository.get_by_id(user_id)

        if user is None:
            raise UserNotFoundError(
                "Kullanıcı bulunamadı."
            )

        return user

    def update_user(
        self,
        user_id: int,
        payload: UserUpdate,
    ) -> User:
        user = self.get_user(user_id)

        if self.repository.username_exists(
            payload.username,
            exclude_user_id=user_id,
        ):
            raise UsernameAlreadyExistsError(
                "Bu kullanıcı adı zaten kullanılıyor."
            )

        return self.repository.update(
            user=user,
            user_data=payload.model_dump(),
        )

    def delete_user(self, user_id: int) -> None:
        user = self.get_user(user_id)
        self.repository.delete(user)