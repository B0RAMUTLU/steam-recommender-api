from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    """
    Yeni kullanıcı oluşturulurken API'ye gönderilecek request DTO.
    Postman'deki JSON body bu modele göre doğrulanır.
    """

    # Kullanıcının sistemde görünen adı
    username: str = Field(
        min_length=3,
        max_length=30,
    )

    # EmailStr, gönderilen değerin e-posta formatında
    # olup olmadığını kontrol eder
    email: EmailStr

    # Kullanıcının gönderdiği düz şifre
    # Bu değer database'e doğrudan kaydedilmeyecek
    password: str = Field(
        min_length=8,
        max_length=128,
    )

    # Kullanıcının yaşı
    age: int = Field(
        ge=13,
        le=120,
    )

    # Kullanıcının favori oyunu
    favorite_game: str = Field(
        min_length=1,
        max_length=100,
    )


class UserUpdate(BaseModel):
    """
    Mevcut kullanıcı bilgileri güncellenirken
    kullanılacak request DTO.

    Şimdilik e-posta, şifre ve rol güncellemesini
    bu endpoint üzerinden yaptırmıyoruz.
    """

    username: str = Field(
        min_length=3,
        max_length=30,
    )

    age: int = Field(
        ge=13,
        le=120,
    )

    favorite_game: str = Field(
        min_length=1,
        max_length=100,
    )


class UserResponse(BaseModel):
    """
    API'nin kullanıcıya döndüreceği response DTO.

    password ve password_hash özellikle burada bulunmaz.
    Böylece hassas bilgiler response içinde gösterilmez.
    """

    id: int
    username: str
    email: EmailStr
    age: int
    favorite_game: str
    role: str
    is_active: bool
    created_at: datetime

    # Pydantic'in SQLAlchemy User nesnesinin
    # attribute'larını okuyabilmesini sağlar
    model_config = ConfigDict(
        from_attributes=True,
    )