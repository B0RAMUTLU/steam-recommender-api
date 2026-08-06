from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from database import get_db
from repositories.user_repository import UserRepository
from schemas.user import UserCreate, UserResponse, UserUpdate
from services.user_service import (
    # Aynı e-posta kullanılırsa service katmanının ürettiği hata
    EmailAlreadyExistsError,

    # Kullanıcı bulunamazsa oluşan hata
    UserNotFoundError,

    # Aynı kullanıcı adı kullanılırsa oluşan hata
    UsernameAlreadyExistsError,

    # Kullanıcı işlemlerini yöneten service sınıfı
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


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_user(
    # Postman'den gelen JSON body
    payload: UserCreate,

    # Database session kullanan UserService nesnesi
    user_service: UserService = Depends(get_user_service),
):
    try:
        # Kullanıcı oluşturma işlemini service katmanına gönderir
        return user_service.create_user(payload)

    except UsernameAlreadyExistsError as error:
        # Aynı kullanıcı adı varsa 409 Conflict döndürür
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error

    except EmailAlreadyExistsError as error:
        # Aynı e-posta varsa 409 Conflict döndürür
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error


@router.get(
    "",
    response_model=list[UserResponse],
)
def get_users(
    user_service: UserService = Depends(get_user_service),
):
    return user_service.get_users()


@router.get(
    "/{user_id}",
    response_model=UserResponse,
)
def get_user(
    user_id: int,
    user_service: UserService = Depends(get_user_service),
):
    try:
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
    user_service: UserService = Depends(get_user_service),
):
    try:
        user_service.delete_user(user_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    except UserNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error