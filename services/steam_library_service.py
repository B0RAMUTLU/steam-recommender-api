from datetime import datetime, timezone

from providers.base_game_provider import BaseGameProvider
from repositories.game_repository import GameRepository
from repositories.user_game_repository import UserGameRepository


class SteamLibraryService:
    """
    Kullanıcının Steam kütüphanesini
    bizim database yapımızla senkronize eder.
    """

    def __init__(
        self,
        game_repository: GameRepository,
        user_game_repository: UserGameRepository,
        provider: BaseGameProvider,
    ):
        self.game_repository = game_repository
        self.user_game_repository = user_game_repository
        self.provider = provider

    def sync_library(
        self,
        user_id: int,
        steam_id: str,
    ) -> dict:
        owned_games = self.provider.get_owned_games(steam_id)

        created_games = 0
        created_user_games = 0
        updated_user_games = 0
        skipped = 0

        for owned_game in owned_games:
            steam_app_id = owned_game["appid"]

            # Önce oyun bizim katalogda var mı kontrol et.
            game = self.game_repository.get_by_steam_app_id(
                steam_app_id
            )

            # Oyun katalogda yoksa Steam'den detaylarını getir.
            if game is None:
                steam_game = self.provider.get_game(
                    steam_app_id
                )

                if steam_game is None:
                    skipped += 1
                    continue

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

                game = self.game_repository.create_or_get(
                    game_data
                )

                created_games += 1

            playtime_minutes = owned_game.get(
                "playtime_forever",
                0,
            )

            last_played_timestamp = owned_game.get(
                "rtime_last_played",
                0,
            )

            if last_played_timestamp > 0:
                last_played_at = datetime.fromtimestamp(
                    last_played_timestamp,
                    tz=timezone.utc,
                )
            else:
                last_played_at = None

            user_game = (
                self.user_game_repository.get_by_user_and_game(
                    user_id=user_id,
                    game_id=game.id,
                )
            )

            user_game_data = {
                "playtime_minutes": playtime_minutes,
                "last_played_at": last_played_at,
            }

            # Kullanıcı-oyun ilişkisi daha önce yoksa oluştur.
            if user_game is None:
                user_game_data["user_id"] = user_id
                user_game_data["game_id"] = game.id

                self.user_game_repository.create(
                    user_game_data
                )

                created_user_games += 1

            # Varsa mevcut playtime ve last played değerlerini güncelle.
            else:
                self.user_game_repository.update(
                    user_game=user_game,
                    user_game_data=user_game_data,
                )

                updated_user_games += 1

        return {
            "steam_games_found": len(owned_games),
            "created_games": created_games,
            "created_user_games": created_user_games,
            "updated_user_games": updated_user_games,
            "skipped": skipped,
        }