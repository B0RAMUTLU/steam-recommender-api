from abc import ABC, abstractmethod

from providers.steam_game import SteamGameData


class BaseGameProvider(ABC):
    """
    Oyun sağlayan provider'ların uyması gereken contract.

    Steam dışında ileride başka bir provider eklenirse
    aynı method'ları implement etmesi gerekir.
    """

    @abstractmethod
    def get_game_ids(
        self,
        limit: int = 50,
    ) -> list[int]:
        pass

    @abstractmethod
    def get_game(
        self, 
        steam_app_id: int,
    ) -> SteamGameData | None:
        pass

    @abstractmethod
    def get_owned_games(
        self,
        steam_id: str,
    ) -> list[dict]:
        pass

    @abstractmethod
    def get_owned_games(
        self,
        steam_id: str,
    ) -> list[dict]:
        pass