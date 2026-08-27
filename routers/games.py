from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from providers.steam_provider import SteamGameProvider
from services.steam_import_service import SteamImportService

from database import get_db
from models.user import User
from repositories.game_repository import GameRepository
from schemas.game import GameCreate, GameResponse, GameUpdate
from security.dependencies import (
    get_current_admin,
    get_current_user,
)
from services.game_service import (
    GameNotFoundError,
    GameService,
    SteamAppIdAlreadyExistsError,
)


# Game endpoint'lerini /games altında toplar.
router = APIRouter(
    prefix="/games",
    tags=["Games"],
)


def get_game_service(
    database_session: Session = Depends(get_db),
) -> GameService:
    """
    Her request için GameService oluşturur.

    Akış:
    Database Session
        ↓
    GameRepository
        ↓
    GameService
    """

    # Database işlemlerini yönetecek repository
    repository = GameRepository(database_session)

    # Business logic katmanını döndürür
    return GameService(repository)

def get_steam_import_service(
    database_session: Session = Depends(get_db)) -> SteamImportService:
    """
    Steam import işlemi için gerekli dependency'leri oluşturur.

    Akış:
    Database Session
        ↓
    GameRepository ─────┐
                        ├── SteamImportService
    SteamGameProvider ──┘
    """

    repository = GameRepository(database_session)
    provider = SteamGameProvider()

    return SteamImportService(
        repository=repository,
        provider=provider,
    )


@router.post(
    "",
    response_model=GameResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_game(
    # JSON body içerisindeki oyun bilgileri
    payload: GameCreate,

    # Bu endpoint'e yalnızca ADMIN erişebilir
    current_admin: User = Depends(get_current_admin),

    # Game business logic katmanı
    game_service: GameService = Depends(get_game_service),
):
    """
    Yeni oyun oluşturur.

    Sadece ADMIN kullanıcılar oyun kataloğuna
    yeni kayıt ekleyebilir.
    """

    try:
        # Oyun oluşturma işlemini service katmanına gönderir
        return game_service.create_game(payload)

    except SteamAppIdAlreadyExistsError as error:
        # Aynı Steam App ID daha önce eklenmişse
        # 409 Conflict döndürür
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error


@router.get(
    "",
    response_model=list[GameResponse],
    status_code=status.HTTP_200_OK,
)
def get_games(
    # Geçerli JWT sahibi tüm kullanıcılar okuyabilir
    current_user: User = Depends(get_current_user),

    # Game service
    game_service: GameService = Depends(get_game_service),
):
    """
    Sistemdeki bütün oyunları listeler.

    USER ve ADMIN erişebilir.
    """

    return game_service.get_games()


@router.post(
    "/steam/import",
    status_code=status.HTTP_200_OK,
)
def import_steam_games(
    limit: int = 50,

    # Dış API'den database'e veri yazdığı için
    # yalnızca ADMIN kullanabilir.
    current_admin: User = Depends(get_current_admin),

    # Steam import business logic katmanı.
    import_service: SteamImportService = Depends(
        get_steam_import_service
    ),
):
    """
    Steam'den oyunları getirip PostgreSQL'e kaydeder.

    Aynı Steam App ID daha önce kaydedilmişse
    tekrar eklenmez.
    """

    return import_service.import_games(limit)


@router.get(
    "/{game_id}",
    response_model=GameResponse,
    status_code=status.HTTP_200_OK,
)
def get_game(
    # URL'deki database Game ID
    game_id: int,

    # Endpoint korumalıdır fakat ADMIN olmak gerekmez
    current_user: User = Depends(get_current_user),

    # Game service
    game_service: GameService = Depends(get_game_service),
):
    """
    Belirtilen ID'ye sahip oyunu getirir.
    """

    try:
        return game_service.get_game(game_id)

    except GameNotFoundError as error:
        # Database'de oyun yoksa 404 döndürür
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error


@router.put(
    "/{game_id}",
    response_model=GameResponse,
    status_code=status.HTTP_200_OK,
)
def update_game(
    # Güncellenecek oyunun database ID'si
    game_id: int,

    # Yeni oyun bilgileri
    payload: GameUpdate,

    # Oyun kataloğunu yalnızca ADMIN değiştirebilir
    current_admin: User = Depends(get_current_admin),

    # Game service
    game_service: GameService = Depends(get_game_service),
):
    """
    Mevcut oyun bilgilerini günceller.

    steam_app_id değiştirilemez.
    """

    try:
        return game_service.update_game(
            game_id=game_id,
            payload=payload,
        )

    except GameNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error


@router.delete(
    "/{game_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_game(
    # Silinecek oyunun database ID'si
    game_id: int,

    # Silme işlemi yalnızca ADMIN tarafından yapılabilir
    current_admin: User = Depends(get_current_admin),

    # Game service
    game_service: GameService = Depends(get_game_service),
):
    """
    Oyunu sistemden siler.

    user_games foreign key'inde ON DELETE CASCADE
    bulunduğu için bu oyuna bağlı UserGame kayıtları da
    database tarafından temizlenir.
    """

    try:
        game_service.delete_game(game_id)

    except GameNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error