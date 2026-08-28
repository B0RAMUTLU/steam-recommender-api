from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from providers.steam_provider import SteamGameProvider
from repositories.game_repository import GameRepository
from repositories.user_game_repository import UserGameRepository
from security.dependencies import get_current_user
from services.steam_library_service import SteamLibraryService


router = APIRouter(
    prefix="/steam",
    tags=["Steam"],
)


def get_steam_library_service(
    database_session: Session = Depends(get_db),
) -> SteamLibraryService:
    """
    Steam library sync için gerekli dependency'leri oluşturur.
    """

    game_repository = GameRepository(database_session)

    user_game_repository = UserGameRepository(
        database_session
    )

    provider = SteamGameProvider()

    return SteamLibraryService(
        game_repository=game_repository,
        user_game_repository=user_game_repository,
        provider=provider,
    )


@router.post(
    "/library/sync",
    status_code=status.HTTP_200_OK,
)
def sync_steam_library(
    current_user: User = Depends(get_current_user),
    steam_library_service: SteamLibraryService = Depends(
        get_steam_library_service
    ),
):
    """
    Giriş yapan kullanıcının Steam kütüphanesini
    database ile senkronize eder.
    """

    if current_user.steam_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Steam ID kullanıcı hesabına bağlı değil.",
        )

    return steam_library_service.sync_library(
        user_id=current_user.id,
        steam_id=current_user.steam_id,
    )