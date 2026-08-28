from datetime import date, datetime

from sqlalchemy import Date, DateTime, String

from typing import TYPE_CHECKING

from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base
from utils.time import utc_now

if TYPE_CHECKING:
    from models.user_game import UserGame


class Game(Base):
    """
    Sistemde bulunan Steam oyunlarını temsil eder.

    Bu model oyunla ilgili genel bilgileri tutar.
    Kullanıcının oyunu kaç saat oynadığı gibi bilgiler
    burada değil, UserGame modelinde tutulacak.
    """

    # PostgreSQL tablo adı
    __tablename__ = "games"

    # Uygulama içindeki primary key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        unique= True,
        autoincrement=True,
    )

    # Steam'in oyuna verdiği benzersiz App ID
    # Örnek:
    # Counter-Strike 2 -> 730
    steam_app_id: Mapped[int] = mapped_column(
        unique=True,
        index=True,
        nullable=False,
    )

    # Oyunun görünen adı
    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    # Oyunun ana türü
    # İlk sürümde basit tutuyoruz.
    # Daha sonra ayrı Genre tablosuna dönüştürebiliriz.
    genre: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    # Oyunun geliştiricisi
    developer: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
    )

    # Oyunun yayıncısı
    publisher: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
    )

    # Bu kaydın bizim database'imize eklendiği UTC zamanı
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )

    user_games: Mapped[list["UserGame"]] = relationship(
        back_populates="game"
    )

    release_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )