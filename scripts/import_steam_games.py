from database import SessionLocal
from services.steam_import_service import SteamImportService


def main():
    database_session = SessionLocal()

    try:
        service = SteamImportService(database_session)

        result = service.import_games(50)

        print(result)

    finally:
        database_session.close()


if __name__ == "__main__":
    main()