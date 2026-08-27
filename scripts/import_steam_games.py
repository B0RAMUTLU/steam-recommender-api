from database import SessionLocal
from services.steam_import_service import SteamImportService

from providers.steam_provider import SteamGameProvider
from repositories.game_repository import GameRepository


def main():
    database_session = SessionLocal()

    try:
        repository = GameRepository(database_session)
        provider = SteamGameProvider()

        service = SteamImportService(
            repository=repository,
            provider=provider,
        )

        result = service.import_games(50)

        print(result)

    finally:
        database_session.close()


if __name__ == "__main__":
    main()