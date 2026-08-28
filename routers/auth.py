from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
# SQLAlchemy kullanıcı modelimiz
from models.user import User

# JWT üzerinden giriş yapan kullanıcıyı bulan dependency
from security.dependencies import get_current_user

from database import get_db
from repositories.user_repository import UserRepository
from schemas.auth import TokenResponse
from schemas.user import UserCreate, UserResponse
from security.token import create_access_token
from services.user_service import (
    EmailAlreadyExistsError,
    InactiveUserError,
    InvalidCredentialsError,
    UsernameAlreadyExistsError,
    UserService,
)


# Authentication endpoint'lerini /auth adresi altında toplar
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


def get_auth_service(
    database_session: Session = Depends(get_db),
) -> UserService:
    """
    Her HTTP request için database session kullanan
    UserService nesnesi oluşturur.
    """

    # Database sorgularını repository katmanı yönetir
    repository = UserRepository(database_session)

    # İş kurallarını service katmanı yönetir
    return UserService(repository)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_user(
    # Kullanıcının JSON body ile gönderdiği kayıt bilgileri
    payload: UserCreate,

    # Dependency Injection ile oluşturulan service
    user_service: UserService = Depends(get_auth_service),
):
    """
    Yeni kullanıcı kaydı oluşturur.

    Düz şifre service katmanında Argon2 ile hashlenir.
    """

    try:
        # Kayıt işlemini service katmanına gönderir
        return user_service.create_user(payload)

    except UsernameAlreadyExistsError as error:
        # Kullanıcı adı daha önce alınmışsa 409 döndürür
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error

    except EmailAlreadyExistsError as error:
        # E-posta daha önce kullanılmışsa 409 döndürür
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
)
def login_user(
    # OAuth2 standardında login bilgileri form olarak alınır
    form_data: OAuth2PasswordRequestForm = Depends(),

    # Dependency Injection ile oluşturulan service
    user_service: UserService = Depends(get_auth_service),
):
    """
    Kullanıcıyı e-posta ve şifreyle doğrular.

    Login başarılıysa JWT access token döndürür.

    Not:
    OAuth2 formundaki 'username' alanını
    e-posta adresi olarak kullanıyoruz.
    """

    try:
        # username form alanına kullanıcının e-postası yazılır
        user = user_service.authenticate_user(
            email=form_data.username,
            password=form_data.password,
        )

        # Kullanıcının ID ve rol bilgileriyle JWT oluşturur
        access_token = create_access_token(
            user_id=user.id,
            role=user.role,
        )

        # Token response DTO'suna uygun cevap döndürür
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
        )

    except InvalidCredentialsError as error:
        # E-posta veya şifre yanlışsa 401 Unauthorized döndürür
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),

            # İstemciye Bearer authentication beklendiğini bildirir
            headers={
                "WWW-Authenticate": "Bearer",
            },
        ) from error

    except InactiveUserError as error:
        # Hesap doğru bilgiler girilse bile pasifse 403 döndürür
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error),
        ) from error

@router.get(
    "/me",

    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
)
def get_authenticated_user(
    # Authorization header'ındaki JWT doğrulanır.
    # Token geçerliyse database'deki User nesnesi buraya gelir.
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Giriş yapmış olan kullanıcının bilgilerini döndürür.

    Bu endpoint'e geçerli bir Bearer access token
    olmadan erişilemez.
    """

    # UserResponse DTO'su password_hash alanını dışarıya göstermez.
    return current_user