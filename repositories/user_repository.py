from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models.user import User


class UserRepository:
    def __init__(self, database_session: Session):
        self.database_session = database_session

    def create(self, user_data: dict) -> User:
        user = User(**user_data)

        self.database_session.add(user)
        self.database_session.commit()
        self.database_session.refresh(user)

        return user

    def get_all(self) -> list[User]:
        statement = select(User).order_by(User.id)

        return list(
            self.database_session.scalars(statement).all()
        )

    def get_by_id(self, user_id: int) -> User | None:
        return self.database_session.get(User, user_id)

    def update(
        self,
        user: User,
        user_data: dict,
    ) -> User:
        for field_name, field_value in user_data.items():
            setattr(user, field_name, field_value)

        self.database_session.commit()
        self.database_session.refresh(user)

        return user

    def delete(self, user: User) -> None:
        self.database_session.delete(user)
        self.database_session.commit()

    def username_exists(
        self,
        username: str,
        exclude_user_id: int | None = None,
    ) -> bool:
        statement = select(User.id).where(
            func.lower(User.username) == username.lower()
        )

        if exclude_user_id is not None:
            statement = statement.where(
                User.id != exclude_user_id
            )

        return self.database_session.scalar(statement) is not None