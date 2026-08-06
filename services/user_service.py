from models.user import User
from repositories.user_repository import UserRepository
from schemas.user import UserCreate, UserUpdate
from security.password import (
    # Bulunmayan kullanıcılar için kullanılacak sahte hash
    DUMMY_PASSWORD_HASH,

    # Kayıt sırasında düz şifreyi hashler
    hash_password,

    # Login sırasında şifreyi doğrular
    verify_password,
)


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

    def authenticate_user(
    self,
    email: str,
    password: str,
) -> User:
        """
        Kullanıcıyı e-posta ve şifresiyle doğrular.

        İşlem sırası:
        1. Kullanıcıyı e-posta ile database'de arar.
        2. Girilen şifreyi kayıtlı password_hash ile karşılaştırır.
        3. Hesabın aktif olup olmadığını kontrol eder.
        4. Bilgiler doğruysa User nesnesini döndürür.
        """

        # Kullanıcıyı büyük-küçük harf duyarsız biçimde arar
        user = self.repository.get_by_email(email)

        if user is None:
            # Kullanıcı bulunmasa bile sahte bir hash doğrulaması yapar.
            # Böylece mevcut ve mevcut olmayan e-postaların cevap
            # süreleri arasındaki farkı azaltmaya yardımcı olur.
            verify_password(
                password,
                DUMMY_PASSWORD_HASH,
            )

            raise InvalidCredentialsError(
                "E-posta veya şifre hatalı."
            )

        # Girilen düz şifreyi database'deki Argon2 hash ile doğrular
        password_is_correct = verify_password(
            password,
            user.password_hash,
        )

        if not password_is_correct:
            raise InvalidCredentialsError(
                "E-posta veya şifre hatalı."
            )

        # Kullanıcı doğru bilgi girse bile hesabı kapalı olabilir
        if not user.is_active:
            raise InactiveUserError(
                "Kullanıcı hesabı aktif değil."
            )

        # Bütün kontroller başarılıysa kullanıcıyı döndürür
        return user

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

class InvalidCredentialsError(Exception):
    """
    Login sırasında e-posta veya şifre hatalıysa oluşur.

    Güvenlik nedeniyle hangi bilginin hatalı olduğunu
    kullanıcıya ayrı ayrı söylemiyoruz.
    """

    pass


class InactiveUserError(Exception):
    """
    Doğru bilgileri girse bile hesabı aktif olmayan
    kullanıcılar için oluşan hata.
    """

    pass