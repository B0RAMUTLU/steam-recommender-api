from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from repositories.user_repository import UserRepository
from security.token import (
    InvalidAccessTokenError,
    TokenExpiredError,
    decode_access_token,
)
from services.user_service import (
    UserNotFoundError,
    UserService,
)


# Swagger ve FastAPI'ye Bearer token kullandığımızı bildirir.
#
# tokenUrl yeni endpoint oluşturmaz.
# Kullanıcının token almak için hangi endpoint'e
# başvuracağını OpenAPI dokümantasyonuna belirtir.
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="auth/login",
)


def get_current_user(
    # Authorization: Bearer <token> header'ındaki token
    token: str = Depends(oauth2_scheme),

    # Her request için açılan SQLAlchemy database session
    database_session: Session = Depends(get_db),
) -> User:
    """
    JWT access token üzerinden giriş yapan kullanıcıyı bulur.

    İşlem sırası:
    1. Bearer token'ı Authorization header'ından alır.
    2. Token'ın imzasını ve süresini doğrular.
    3. Token içindeki sub alanından user ID değerini okur.
    4. Kullanıcıyı PostgreSQL'den getirir.
    5. Kullanıcı aktifse User nesnesini döndürür.
    """

    try:
        # Token'ın imzasını ve expiration süresini doğrular
        token_payload = decode_access_token(token)

        # JWT içindeki sub alanını integer user ID'ye dönüştürür
        user_id = int(token_payload.sub)

    except TokenExpiredError as error:
        # Token doğru olsa bile kullanım süresi dolmuşsa 401 döndürür
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),
            headers={
                "WWW-Authenticate": "Bearer",
            },
        ) from error

    except (InvalidAccessTokenError, ValueError) as error:
        # Token bozuksa, değiştirilmişse veya sub geçersizse 401 döndürür
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Geçersiz access token.",
            headers={
                "WWW-Authenticate": "Bearer",
            },
        ) from error

    # Database işlemleri için repository oluşturur
    repository = UserRepository(database_session)

    # Kullanıcı iş kurallarını kullanmak için service oluşturur
    user_service = UserService(repository)

    try:
        # Token içindeki kullanıcı ID'sini database'de arar
        user = user_service.get_user(user_id)

    except UserNotFoundError as error:
        # Token geçerli olsa bile kullanıcı artık silinmiş olabilir
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token'a ait kullanıcı bulunamadı.",
            headers={
                "WWW-Authenticate": "Bearer",
            },
        ) from error

    # Token üretildikten sonra hesap kapatılmış olabilir
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Kullanıcı hesabı aktif değil.",
        )

    # Giriş yapan güncel database kullanıcısını döndürür
    return user

def get_current_admin(
    # Önce mevcut JWT authentication sistemi çalışır.
    # Token geçerliyse current_user elde edilir.
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Giriş yapan kullanıcının ADMIN yetkisine
    sahip olup olmadığını kontrol eder.

    USER rolündeki kullanıcı → 403 Forbidden
    ADMIN rolündeki kullanıcı → erişim izni
    """

    # Kullanıcının güncel rolünü database'den gelen
    # User nesnesi üzerinden kontrol eder.
    if current_user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu işlem için ADMIN yetkisi gerekiyor.",
        )

    # Kullanıcı ADMIN ise endpoint çalışmaya devam eder.
    return current_user

def get_current_admin_or_self(
    # URL içindeki /users/{user_id} değerini FastAPI otomatik verir
    user_id: int,

    # Önce JWT doğrulanır ve giriş yapan kullanıcı bulunur
    current_user: User = Depends(get_current_user),
) -> User:
    """
    İşlemi yapan kullanıcının:

    - kendi hesabına erişip erişmediğini
    veya
    - ADMIN olup olmadığını

    kontrol eder.

    Örnek:
    Bora'nın ID'si 5 ise:

    Bora → /users/5   ✅
    Bora → /users/8   ❌
    ADMIN → /users/8  ✅
    """

    # Kullanıcı kendi hesabı üzerinde işlem yapıyorsa izin ver
    is_own_account = current_user.id == user_id

    # Kullanıcı ADMIN rolündeyse başka hesaplarda da işlem yapabilir
    is_admin = current_user.role == "ADMIN"

    # Ne kendi hesabı ne de ADMIN ise erişimi reddet
    if not is_own_account and not is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu kullanıcı üzerinde işlem yapmaya yetkiniz yok.",
        )

    # Yetkili kullanıcıyı endpoint'e gönder
    return current_user