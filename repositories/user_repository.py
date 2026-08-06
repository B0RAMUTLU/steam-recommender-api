from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models.user import User


class UserRepository:
    def __init__(self, database_session: Session):
        # Bu repository'nin kullanacağı SQLAlchemy session
        self.database_session = database_session

    def create(self, user_data: dict) -> User:
        # Dictionary içindeki verilerle SQLAlchemy User nesnesi oluşturur
        user = User(**user_data)

        # Yeni kullanıcıyı session'a ekler
        self.database_session.add(user)

        # Değişiklikleri PostgreSQL'e kaydeder
        self.database_session.commit()

        # Database tarafından oluşturulan id ve default değerleri yeniler
        self.database_session.refresh(user)

        return user

    def get_all(self) -> list[User]:
        # Kullanıcıları ID sırasına göre getiren SQL sorgusu
        statement = select(User).order_by(User.id)

        return list(
            self.database_session.scalars(statement).all()
        )

    def get_by_id(self, user_id: int) -> User | None:
        # Primary key üzerinden kullanıcı arar
        return self.database_session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        """
        Kullanıcıyı e-posta adresi üzerinden bulur.

        Login sırasında kullanıcının gönderdiği e-posta
        bu metotla database içinde aranacak.
        """
        # Büyük-küçük harf farkını kaldırarak email sorgusu oluşturur
        statement = select(User).where(
            func.lower(User.email) == email.lower()
        )

        # Kullanıcı bulunduysa User nesnesi,
        # bulunamadıysa None döndürür
        return self.database_session.scalar(statement)

    def update(
        self,
        user: User,
        user_data: dict,
    ) -> User:
        # Gönderilen her alanı mevcut kullanıcı nesnesine yazar
        for field_name, field_value in user_data.items():
            setattr(user, field_name, field_value)

        # Güncellemeyi PostgreSQL'e kaydeder
        self.database_session.commit()
        self.database_session.refresh(user)

        return user

    def delete(self, user: User) -> None:
        # Kullanıcıyı silinmek üzere işaretler
        self.database_session.delete(user)

        # Silme işlemini PostgreSQL'e uygular
        self.database_session.commit()

    def username_exists(
        self,
        username: str,
        exclude_user_id: int | None = None,
    ) -> bool:
        # Büyük-küçük harf farkını kaldırarak kullanıcı adı arar
        statement = select(User.id).where(
            func.lower(User.username) == username.lower()
        )

        # Güncelleme sırasında kullanıcının kendisini kontrolden çıkarır
        if exclude_user_id is not None:
            statement = statement.where(
                User.id != exclude_user_id
            )

        # Kullanıcı adı bulunduysa True döndürür
        return self.database_session.scalar(statement) is not None

    def email_exists(self, email: str) -> bool:
        # Aynı e-posta adresiyle kayıtlı kullanıcı var mı kontrol eder
        statement = select(User.id).where(
            func.lower(User.email) == email.lower()
        )

        # E-posta bulunduysa True döndürür
        return self.database_session.scalar(statement) is not None