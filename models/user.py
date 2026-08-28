from datetime import datetime

from utils.time import utc_now

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

if TYPE_CHECKING:
    from models.user_game import UserGame

class User(Base):
    # Bu sınıfın PostgreSQL'de temsil ettiği tablo adı
    __tablename__ = "users"

    # Kullanıcının benzersiz ID değeri
    # primary_key=True: Anahtar kolon olduğunu belirtir
    # autoincrement=True: Her kullanıcı için otomatik artar
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    # Kullanıcının sistemde görünen adı
    # unique=True: Aynı kullanıcı adı iki kez kullanılamaz
    # index=True: Kullanıcı adına göre aramayı hızlandırır
    username: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        index=True,
        nullable=False,
    )

    # Kullanıcının giriş yaparken kullanacağı e-posta adresi
    # E-posta da sistemde benzersiz olacak
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )

    # Kullanıcının gerçek şifresi burada tutulmaz
    # Argon2 ile oluşturulan password hash burada saklanır
    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    # Kullanıcının yaşı
    age: Mapped[int] = mapped_column(
        nullable=False,
    )

    # Kullanıcının favori oyunu
    favorite_game: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    # Authorization sırasında kullanılacak rol
    # Şimdilik USER veya ADMIN değerlerini kullanacağız
    role: Mapped[str] = mapped_column(
        String(20),
        default="USER",
        server_default="USER",
        nullable=False,
    )

    # Kullanıcı hesabının aktif olup olmadığını belirtir
    # False yapılırsa kullanıcı sisteme giriş yapamayacak
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default="true",
        nullable=False,
    )

    # Kullanıcının oluşturulduğu global UTC zamanı
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),

        # Her yeni kullanıcı oluşturulurken güncel UTC zamanı hesaplanır
        default=utc_now,

        nullable=False,
    )

    steam_id: Mapped[str | None] = mapped_column(
        String(30),
        unique=True,
        index=True,
        nullable=True,
    )

    user_games: Mapped[list["UserGame"]] = relationship(
        back_populates="user"
    )