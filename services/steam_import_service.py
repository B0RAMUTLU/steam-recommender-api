from sqlalchemy.orm import Session

from providers.base_game_provider import BaseGameProvider
from repositories.game_repository import GameRepository


class SteamImportService:
    def __init__(
        self,
        repository: GameRepository,
        provider: BaseGameProvider,
    ):
        self.repository = repository
        self.provider = provider

    def import_games(self, limit: int = 50) -> dict:
        app_ids = self.provider.get_game_ids(limit)

        imported = 0
        skipped = 0

        for app_id in app_ids:
            existing_game = self.repository.get_by_steam_app_id(
                app_id
            )

            steam_game = self.provider.get_game(app_id)

            if steam_game is None:
                skipped += 1
                continue

            # Steam'den detaylı oyun bilgisini getir.
            steam_game = self.provider.get_game(app_id)

            # Steam bu App ID için kullanılabilir data döndürmediyse geç.
            if steam_game is None:
                skipped += 1
                continue

            # SteamGameData -> bizim Game modelimizin beklediği dictionary.
            game_data = {
                "steam_app_id": steam_game.steam_app_id,
                "name": steam_game.name,
                "genre": (
                    steam_game.genres[0]
                    if steam_game.genres
                    else "Unknown"
                ),
                "developer": (
                    steam_game.developers[0]
                    if steam_game.developers
                    else None
                ),
                "publisher": (
                    steam_game.publishers[0]
                    if steam_game.publishers
                    else None
                ),
                "release_date": steam_game.release_date,
            }
            if existing_game is not None:
                self.repository.update(
                    game=existing_game,
                    game_data={
                        "release_date": steam_game.release_date,
                    },
                )

                skipped += 1
                continue

            self.repository.create(game_data)

            imported += 1

        return {
            "requested": limit,
            "imported": imported,
            "skipped": skipped,
        }