from models.game import Game
from repositories.game_repository import GameRepository
from schemas.game import GameCreate, GameUpdate


class GameNotFoundError(Exception):
    """
    İstenen oyun database'de bulunamadığında
    oluşturulan uygulama hatası.
    """

    pass


class SteamAppIdAlreadyExistsError(Exception):
    """
    Aynı Steam App ID ile ikinci kez
    oyun eklenmeye çalışıldığında oluşan hata.
    """

    pass


class GameService:
    """
    Game domain'inin business logic katmanı.

    Repository database işlemlerini yapar.
    Service ise uygulama kurallarını yönetir.
    """

    def __init__(self, repository):
        # Dışarıdan gelen repository object'inin identity'sini gösterir.
        print("[DEBUG] repository id:", id(repository))

        # Şu an oluşturulan GameService object'inin identity'sini gösterir.
        print("[DEBUG] self id:", id(self))

        self.repository = repository

        # self.repository'nin aynı object'i gösterdiğini kontrol ediyoruz.
        print("[DEBUG] self.repository id:", id(self.repository))

    def create_game(
        self,
        payload: GameCreate,
    ) -> Game:
        """
        Yeni bir oyun oluşturur.

        Aynı Steam App ID daha önce kullanılmışsa
        yeni kayıt oluşturulmasına izin vermez.
        """

        # Steam App ID database'de zaten var mı kontrol eder
        if self.repository.steam_app_id_exists(
            payload.steam_app_id
        ):
            raise SteamAppIdAlreadyExistsError(
                "Bu Steam App ID ile kayıtlı bir oyun zaten bulunuyor."
            )

        # Pydantic DTO'yu dictionary'ye dönüştürür
        game_data = payload.model_dump()

        # Repository üzerinden oyunu PostgreSQL'e kaydeder
        return self.repository.create(game_data)

    def get_games(self) -> list[Game]:
        """
        Sistemdeki bütün oyunları getirir.
        """
        print("[DEBUG get_games] self id:", id(self))
        print(
            "[DEBUG get_games] self.repository id:",
            id(self.repository),
        )

        return self.repository.get_all()

    def get_game(
        self,
        game_id: int,
    ) -> Game:
        """
        Oyunu bizim database ID değerimiz üzerinden getirir.
        """

        # Repository üzerinden oyunu arar
        game = self.repository.get_by_id(game_id)

        # Oyun yoksa business-level hata oluşturur
        if game is None:
            raise GameNotFoundError(
                "Oyun bulunamadı."
            )

        return game

    def get_game_by_steam_app_id(
        self,
        steam_app_id: int,
    ) -> Game:
        """
        Oyunu Steam App ID üzerinden getirir.
        """

        game = self.repository.get_by_steam_app_id(
            steam_app_id
        )

        if game is None:
            raise GameNotFoundError(
                "Bu Steam App ID ile kayıtlı oyun bulunamadı."
            )

        return game

    def update_game(
        self,
        game_id: int,
        payload: GameUpdate,
    ) -> Game:
        """
        Mevcut oyunun bilgilerini günceller.

        steam_app_id burada değiştirilmez.
        GameUpdate DTO zaten bu alanı kabul etmiyor.
        """

        # Önce oyunun gerçekten var olduğunu doğrular
        game = self.get_game(game_id)

        # DTO'yu dictionary'ye dönüştürüp repository'ye yollar
        return self.repository.update(
            game=game,
            game_data=payload.model_dump(),
        )

    def delete_game(
        self,
        game_id: int,
    ) -> None:
        """
        Oyunu database'den siler.
        """

        # Önce oyunun varlığını doğrular
        game = self.get_game(game_id)

        # Repository üzerinden DELETE işlemini yapar
        self.repository.delete(game)