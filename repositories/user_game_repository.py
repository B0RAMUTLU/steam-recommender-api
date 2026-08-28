from sqlalchemy import select
from sqlalchemy.orm import Session

from models.user_game import UserGame


class UserGameRepository:
    """
    UserGame tablosuyla ilgili database işlemlerini yönetir.

    Görevi:
    - kullanıcı-oyun ilişkisini oluşturmak
    - mevcut ilişkiyi bulmak
    - playtime gibi alanları güncellemek
    - kullanıcının oyunlarını listelemek
    """

    def __init__(self, database_session: Session):
        self.database_session = database_session

    def get_by_user_and_game(
        self,
        user_id: int,
        game_id: int,
    ) -> UserGame | None:
        statement = select(UserGame).where(
            UserGame.user_id == user_id,
            UserGame.game_id == game_id,
        )

        return self.database_session.scalar(statement)

    def get_by_user_id(
        self,
        user_id: int,
    ) -> list[UserGame]:
        statement = select(UserGame).where(
            UserGame.user_id == user_id
        )

        return list(
            self.database_session.scalars(statement).all()
        )

    def create(
        self,
        user_game_data: dict,
    ) -> UserGame:
        user_game = UserGame(**user_game_data)

        self.database_session.add(user_game)
        self.database_session.commit()
        self.database_session.refresh(user_game)

        return user_game

    def update(
        self,
        user_game: UserGame,
        user_game_data: dict,
    ) -> UserGame:
        for field_name, field_value in user_game_data.items():
            setattr(
                user_game,
                field_name,
                field_value,
            )

        self.database_session.commit()
        self.database_session.refresh(user_game)

        return user_game