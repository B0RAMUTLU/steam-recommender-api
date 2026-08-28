from sqlalchemy import select
from sqlalchemy.orm import Session

from models.game import Game
from sqlalchemy.exc import IntegrityError


class GameRepository:
    """
    Game tablosuyla ilgili database işlemlerini yönetir.

    Bu katmanın görevi:
    - oyun oluşturmak
    - oyunları listelemek
    - ID ile oyun bulmak
    - Steam App ID ile oyun bulmak
    - oyun güncellemek
    - oyun silmek

    Business logic burada bulunmaz.
    """

    def __init__(self, database_session: Session):
        # Bu repository'nin kullanacağı SQLAlchemy session
        self.database_session = database_session

    def create(self, game_data: dict) -> Game:
        """
        Yeni bir oyunu PostgreSQL'e kaydeder.
        """

        # Dictionary içindeki verilerden SQLAlchemy Game nesnesi oluşturur
        game = Game(**game_data)

        # Yeni nesneyi mevcut database session'a ekler
        self.database_session.add(game)

        # INSERT işlemini database'e uygular
        self.database_session.commit()

        # Database'in oluşturduğu id ve default değerleri
        # Python nesnesine yeniden yükler
        self.database_session.refresh(game)

        return game

    def get_all(self) -> list[Game]:
        """
        Database'deki bütün oyunları getirir.
        """

        # Oyunları ID değerine göre sıralayan SELECT sorgusu
        statement = select(Game).order_by(Game.id)

        # Sorguyu çalıştırıp Game nesnelerini liste olarak döndürür
        return list(
            self.database_session.scalars(statement).all()
        )

    def get_by_id(self, game_id: int) -> Game | None:
        """
        Oyunu bizim database primary key değerimizle arar.
        """

        # Primary key üzerinden doğrudan arama yapar
        return self.database_session.get(
            Game,
            game_id,
        )

    def get_by_steam_app_id(
        self,
        steam_app_id: int,
    ) -> Game | None:
        """
        Oyunu Steam App ID üzerinden bulur.

        Örnek:
        Counter-Strike 2 -> steam_app_id = 730
        """

        # Belirli Steam App ID'ye sahip oyunu arayan sorgu
        statement = select(Game).where(
            Game.steam_app_id == steam_app_id
        )

        # Oyun bulunduysa Game nesnesi,
        # bulunamazsa None döndürür
        return self.database_session.scalar(statement)

    def update(
        self,
        game: Game,
        game_data: dict,
    ) -> Game:
        """
        Mevcut Game nesnesinin alanlarını günceller.
        """

        # DTO'dan gelen bütün alanları Game nesnesine yazar
        for field_name, field_value in game_data.items():
            setattr(
                game,
                field_name,
                field_value,
            )

        # UPDATE işlemini database'e uygular
        self.database_session.commit()

        # Güncel database değerlerini nesneye yeniden yükler
        self.database_session.refresh(game)

        return game

    def delete(self, game: Game) -> None:
        """
        Mevcut oyunu PostgreSQL'den siler.
        """

        # Nesneyi silinmek üzere işaretler
        self.database_session.delete(game)

        # DELETE işlemini database'e uygular
        self.database_session.commit()

    def steam_app_id_exists(
        self,
        steam_app_id: int,
    ) -> bool:
        """
        Verilen Steam App ID'nin daha önce
        database'e kaydedilip kaydedilmediğini kontrol eder.
        """

        # Bütün Game nesnesini çekmek yerine yalnızca ID arar
        statement = select(Game.id).where(
            Game.steam_app_id == steam_app_id
        )

        # Bir sonuç varsa True, yoksa False döndürür
        return self.database_session.scalar(statement) is not None

    def create_or_get(
        self,
        game_data: dict,
    ) -> Game:
        """
        Oyunu oluşturur.

        Aynı steam_app_id başka bir işlem tarafından
        daha önce eklenmişse mevcut oyunu döndürür.
        """

        game = Game(**game_data)

        try:
            self.database_session.add(game)
            self.database_session.commit()
            self.database_session.refresh(game)

            return game

        except IntegrityError:
            # Başarısız transaction'dan sonra Session
            # tekrar kullanılmadan önce rollback gerekir.
            self.database_session.rollback()

            existing_game = self.get_by_steam_app_id(
                game_data["steam_app_id"]
            )

        if existing_game is None:
            # Duplicate dışında beklenmeyen bir
            # integrity problemi varsa gizleme.
            raise

        return existing_game