from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class GameCreate(BaseModel):
    """
    Yeni oyun oluşturulurken API'ye gönderilecek request DTO.

    Bu veri ileride Steam API'den de gelebilir.
    Şimdilik Swagger / fake data üzerinden kullanacağız.
    """

    # Steam'in oyuna verdiği benzersiz App ID
    # Örnek:
    # Counter-Strike 2 -> 730
    steam_app_id: int = Field(
        gt=0,
    )

    # Oyunun görünen adı
    name: str = Field(
        min_length=1,
        max_length=200,
    )

    # Şimdilik tek genre string'i tutuyoruz.
    # İleride bunu ayrı Genre tablosuna çevirebiliriz.
    genre: str = Field(
        min_length=1,
        max_length=100,
    )

    # Developer bilgisi zorunlu değil
    developer: str | None = Field(
        default=None,
        max_length=200,
    )

    # Publisher bilgisi zorunlu değil
    publisher: str | None = Field(
        default=None,
        max_length=200,
    )


class GameUpdate(BaseModel):
    """
    Mevcut oyun bilgileri güncellenirken
    kullanılacak request DTO.

    steam_app_id'yi şimdilik değiştirtmiyoruz.
    Çünkü bu değer Steam tarafındaki oyunun
    benzersiz kimliği olarak kullanılacak.
    """

    name: str = Field(
        min_length=1,
        max_length=200,
    )

    genre: str = Field(
        min_length=1,
        max_length=100,
    )

    developer: str | None = Field(
        default=None,
        max_length=200,
    )

    publisher: str | None = Field(
        default=None,
        max_length=200,
    )


class GameResponse(BaseModel):
    """
    API'nin dışarıya döndüreceği Game DTO.

    SQLAlchemy Game nesnesini JSON response'a
    dönüştürmek için kullanılır.
    """

    id: int
    steam_app_id: int
    name: str
    genre: str
    developer: str | None
    publisher: str | None
    created_at: datetime

    # SQLAlchemy model attribute'larını
    # Pydantic'in okuyabilmesini sağlar.
    model_config = ConfigDict(
        from_attributes=True,
    )