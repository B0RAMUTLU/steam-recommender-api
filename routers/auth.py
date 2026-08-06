from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from repositories.user_repository import UserRepository
from schemas.user import UserCreate, UserResponse
from services.user_service import (
    EmailAlreadyExistsError,
    UsernameAlreadyExistsError,
    UserService,
)


# Authentication endpoint'lerini /auth altında toplar.
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


def get_auth_service(
    database_session: Session = Depends(get_db),
) -> UserService:
    """
    Her HTTP request için database session kullanan
    bir UserService nesnesi oluşturur.
    """

    # Repository database işlemlerini yönetir.
    repository = UserRepository(database_session)

    # Service iş kurallarını yönetir.
    return UserService(repository)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_user(
    # Kullanıcının JSON body ile gönderdiği kayıt bilgileri
    payload: UserCreate,

    # FastAPI dependency sistemiyle oluşturulan service
    user_service: UserService = Depends(get_auth_service),
):
    """
    Yeni kullanıcı kaydı oluşturur.

    Düz şifre service katmanında Argon2 ile hashlenir.
    Response içinde password veya password_hash gösterilmez.
    """

    try:
        # Kullanıcı oluşturma iş kuralını service katmanına gönderir.
        return user_service.create_user(payload)

    except UsernameAlreadyExistsError as error:
        # Kullanıcı adı alınmışsa 409 Conflict döndürür.
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error

    except EmailAlreadyExistsError as error:
        # E-posta daha önce kullanılmışsa 409 Conflict döndürür.
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error