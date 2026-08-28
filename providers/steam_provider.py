import requests

from datetime import datetime

from providers.steam_game import SteamGameData

from config import settings

from providers.base_game_provider import BaseGameProvider

class SteamGameProvider(BaseGameProvider):
    APP_LIST_URL = "https://api.steampowered.com/IStoreService/GetAppList/v1/"

    def get_game_ids(self, limit: int = 50) -> list[int]:
        params = {
            "key": settings.steam_api_key,
            "include_games": True,
            "include_dlc": False,
            "include_software": False,
            "include_videos": False,
            "include_hardware": False,
            "max_results": limit,
        }

        response = requests.get(
            self.APP_LIST_URL,
            params=params,
            timeout=10,
        )

        response.raise_for_status()

        payload = response.json()

        apps = payload["response"]["apps"]

        game_ids = [
            app["appid"]
            for app in apps
        ]

        return game_ids

    def get_game(
        self,
        steam_app_id: int,
    ) -> SteamGameData | None:
        url = "https://store.steampowered.com/api/appdetails"

        params = {
            "appids": steam_app_id,
            "l": "english",
        }

        response = requests.get(
            url,
            params=params,
            timeout=10,
        )

        response.raise_for_status()

        payload = response.json()

        app_data = payload[str(steam_app_id)]

        if not app_data["success"]:
            return None

        data = app_data["data"]

        developers = data.get("developers", [])
        publishers = data.get("publishers", [])

        genres = [
            genre["description"]
            for genre in data.get("genres", [])
        ]

        categories = [
            category["description"]
            for category in data.get("categories", [])
        ]

        platforms = data.get("platforms", {})

        return SteamGameData(
            steam_app_id=data["steam_appid"],
            name=data["name"],
            developers=developers,
            publishers=publishers,
            genres=genres,
            categories=categories,
            is_free=data.get("is_free", False),
            release_date=None,
            supports_windows=platforms.get("windows", False),
            supports_mac=platforms.get("mac", False),
            supports_linux=platforms.get("linux", False),
        )

    def get_owned_games(
        self,
        steam_id: str,
    ) -> list[dict]:
        url = "https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/"

        params = {
            "key": settings.steam_api_key,
            "steamid": steam_id,
            "include_appinfo": True,
            "include_played_free_games": True,
        }

        response = requests.get(
            url,
            params=params,
            timeout=10,
        )

        response.raise_for_status()

        payload = response.json()

        return payload.get("response", {}).get("games", [])
    

if __name__ == "__main__":
    provider = SteamGameProvider()

    games = provider.get_owned_games(
        "76561198026714140"
    )

    print("Oyun sayısı:", len(games))
    print(games[:5])