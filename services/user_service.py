from models.user import User
from repositories.user_repository import UserRepository
from schemas.user import UserCreate, UserUpdate
from security.password import hash_password


class UserNotFoundError(Exception):
    # Kullanıcı bulunamadığında oluşturulan uygulama hatası
    pass


class UsernameAlreadyExistsError(Exception):
    # Kullanıcı adı daha önce alınmışsa oluşturulan hata
    pass


class EmailAlreadyExistsError(Exception):
    # E-posta daha önce kullanılmışsa oluşturulan hata
    pass


class UserService:
    def __init__(self, repository: UserRepository):
        # Service'in kullanacağı repository
        self.repository = repository

    def create_user(self, payload: UserCreate) -> User:
        # Aynı kullanıcı adı daha önce kullanılmış mı kontrol eder
        if self.repository.username_exists(payload.username):
            raise UsernameAlreadyExistsError(
                "Bu kullanıcı adı zaten kullanılıyor."
            )

        # Aynı e-posta daha önce kullanılmış mı kontrol eder
        if self.repository.email_exists(str(payload.email)):
            raise EmailAlreadyExistsError(
                "Bu e-posta adresi zaten kullanılıyor."
            )

        # Pydantic DTO'yu değiştirilebilir dictionary'ye dönüştürür
        user_data = payload.model_dump()

        # Düz şifreyi dictionary'den çıkarır
        # pop() hem değeri döndürür hem de password alanını siler
        plain_password = user_data.pop("password")

        # Düz şifreyi Argon2 ile hashleyip password_hash alanına yazar
        user_data["password_hash"] = hash_password(
            plain_password
        )

        # EmailStr nesnesini normal string'e dönüştürür
        user_data["email"] = str(user_data["email"])

        # Repository'ye artık password değil password_hash gönderilir
        return self.repository.create(user_data)

    def get_users(self) -> list[User]:
        # Bütün kullanıcıları repository'den getirir
        return self.repository.get_all()

    def get_user(self, user_id: int) -> User:
        # ID üzerinden kullanıcıyı arar
        user = self.repository.get_by_id(user_id)

        # Kullanıcı yoksa service hatası oluşturur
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
        # Önce kullanıcının gerçekten var olduğunu doğrular
        user = self.get_user(user_id)

        # Başka kullanıcı aynı username'i kullanıyor mu kontrol eder
        if self.repository.username_exists(
            payload.username,
            exclude_user_id=user_id,
        ):
            raise UsernameAlreadyExistsError(
                "Bu kullanıcı adı zaten kullanılıyor."
            )

        # Güncellenebilir profil alanlarını repository'ye gönderir
        return self.repository.update(
            user=user,
            user_data=payload.model_dump(),
        )

    def delete_user(self, user_id: int) -> None:
        # Silmeden önce kullanıcıyı bulur
        user = self.get_user(user_id)

        # Repository üzerinden kullanıcıyı siler
        self.repository.delete(user)