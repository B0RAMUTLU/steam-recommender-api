from typing import TYPE_CHECKING
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base
from utils.time import utc_now
# Bu importlar yalnızca type checker içindir.
# Runtime sırasında circular import oluşmasını engeller.
if TYPE_CHECKING:
    from models.game import Game
    from models.user import User


class UserGame(Base):
    """
    Bir kullanıcı ile bir oyun arasındaki ilişkiyi temsil eder.

    Örnek:
    Kullanıcı 3 -> Counter-Strike 2 -> 820 saat

    Game tablosu oyunun genel bilgisini tutar.
    UserGame ise kullanıcıya özel oyun bilgisini tutar.
    """

    # PostgreSQL tablo adı
    __tablename__ = "user_games"

    # Aynı kullanıcı ile aynı oyun için
    # birden fazla kayıt oluşmasını engeller.
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "game_id",
            name="uq_user_games_user_game",
        ),
    )

    # UserGame kaydının kendi primary key değeri
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    # Bu oyun kaydının hangi kullanıcıya ait olduğunu belirtir.
    #
    # users.id alanına Foreign Key ile bağlıdır.
    user_id: Mapped[int] = mapped_column(
        ForeignKey(
            "users.id",
            ondelete="CASCADE",
        ),
        index=True,
        nullable=False,
    )

    # Kullanıcının hangi oyuna sahip olduğunu belirtir.
    #
    # games.id alanına Foreign Key ile bağlıdır.
    game_id: Mapped[int] = mapped_column(
        ForeignKey(
            "games.id",
            ondelete="CASCADE",
        ),
        index=True,
        nullable=False,
    )

    # Steam'den gelecek toplam oynama süresi.
    #
    # Dakika tutuyoruz çünkü Steam playtime verisini
    # dakika üzerinden yönetmek daha hassas olur.
    playtime_minutes: Mapped[int] = mapped_column(
        default=0,
        server_default="0",
        nullable=False,
    )

    # Kullanıcının oyunu en son ne zaman oynadığı.
    #
    # Henüz hiç oynanmamışsa veya veri bilinmiyorsa
    # NULL olabilir.
    last_played_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Oyunun kullanıcı hesabına ne zaman eklendiği.
    #
    # Steam API'den bu bilgi her durumda gelmeyebilir.
    # Fake data tarafında kullanabiliriz.
    owned_since: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Bu UserGame kaydının bizim sistemimize
    # eklendiği global UTC zamanı.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )

    # Bu UserGame kaydının hangi User nesnesine
    # ait olduğunu Python tarafında temsil eder.
    #
    # Örnek:
    # user_game.user.username
    user: Mapped["User"] = relationship(
        back_populates="user_games",
    )

    # Bu UserGame kaydının hangi Game nesnesine
    # ait olduğunu Python tarafında temsil eder.
    #
    # Örnek:
    # user_game.game.name
    game: Mapped["Game"] = relationship(
        back_populates="user_games",
    )