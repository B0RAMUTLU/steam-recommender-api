from dataclasses import dataclass
from datetime import date


@dataclass
class SteamGameData:
    steam_app_id: int
    name: str
    developers: list[str]
    publishers: list[str]
    genres: list[str]
    categories: list[str]
    is_free: bool
    release_date: date | None
    supports_windows: bool
    supports_mac: bool
    supports_linux: bool