from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from database import get_db
from repositories.user_repository import UserRepository

# Authentication sonrası dönen database User modeli
from models.user import User

# Authentication / authorization kontrolleri
from security.dependencies import (
    get_current_admin,
    get_current_admin_or_self,
)

# Kullanıcı response ve güncelleme DTO'ları
from schemas.user import UserResponse, UserUpdate

from services.user_service import (
    # Kullanıcı bulunamazsa oluşan hata
    UserNotFoundError,

    # Güncelleme sırasında username çakışırsa oluşan hata
    UsernameAlreadyExistsError,

    # Kullanıcı işlemlerini yöneten service
    UserService,
)


router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


def get_user_service(
    database_session: Session = Depends(get_db),
) -> UserService:
    repository = UserRepository(database_session)
    return UserService(repository)


@router.get(
    "",
    response_model=list[UserResponse],
)
def get_users(
    # Kullanıcı ADMIN değilse endpoint buraya ulaşmadan
    # 403 Forbidden döndürülür.
    current_admin: User = Depends(get_current_admin),

    # Kullanıcı işlemlerini yöneten service
    user_service: UserService = Depends(get_user_service),
):
    """
    Sistemdeki bütün kullanıcıları listeler.

    Bu endpoint sadece ADMIN rolündeki
    kullanıcılar tarafından kullanılabilir.
    """

    return user_service.get_users()


@router.get(
    "/{user_id}",
    response_model=UserResponse,
)
def get_user(
    user_id: int,

    # Sadece ADMIN kullanıcı bu endpoint'e erişebilir
    current_admin: User = Depends(get_current_admin),

    user_service: UserService = Depends(get_user_service),
):
    try:
        # İstenen kullanıcıyı ID üzerinden getirir
        return user_service.get_user(user_id)

    except UserNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error


@router.put(
    "/{user_id}",
    response_model=UserResponse,
)
def update_user(
    user_id: int,
    payload: UserUpdate,

    # USER yalnızca kendi ID'sini,
    # ADMIN ise herhangi bir kullanıcıyı güncelleyebilir
    current_user: User = Depends(get_current_admin_or_self),

    user_service: UserService = Depends(get_user_service),
):
    try:
        return user_service.update_user(
            user_id=user_id,
            payload=payload,
        )

    except UserNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    except UsernameAlreadyExistsError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_user(
    user_id: int,

    # Kullanıcı silme işlemini yalnızca ADMIN yapabilir
    current_admin: User = Depends(get_current_admin),

    user_service: UserService = Depends(get_user_service),
):
    try:
        # Kullanıcıyı database'den siler
        user_service.delete_user(user_id)

    except UserNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error