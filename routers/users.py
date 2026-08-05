from fastapi import APIRouter, HTTPException, Response, status

from schemas.user import UserCreate, UserResponse, UserUpdate
from services.user_service import (
    UserNotFoundError,
    UsernameAlreadyExistsError,
    user_service,
)


router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_user(payload: UserCreate):
    try:
        return user_service.create_user(payload)

    except UsernameAlreadyExistsError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error


@router.get(
    "",
    response_model=list[UserResponse],
)
def get_users():
    return user_service.get_users()


@router.get(
    "/{user_id}",
    response_model=UserResponse,
)
def get_user(user_id: int):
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
):
    try:
        return user_service.update_user(user_id, payload)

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
def delete_user(user_id: int):
    try:
        user_service.delete_user(user_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    except UserNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error