from pydantic import BaseModel


class TokenResponse(BaseModel):
    """
    Login başarılı olduğunda API'nin döndüreceği response DTO.

    Kullanıcı bu access token'ı korumalı endpoint'lere
    erişirken Authorization header içinde gönderecek.
    """

    # Sunucunun oluşturduğu JWT access token
    access_token: str

    # Token'ın kullanım türü
    # OAuth2 Bearer authentication kullandığımız için "bearer" olacak
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    """
    JWT çözüldüğünde token içinden okumayı
    beklediğimiz verileri temsil eden DTO.

    JWT içine şifre veya password_hash koymayacağız.
    """

    # "sub" alanı token'ın hangi kullanıcıya ait olduğunu belirtir
    # Biz burada kullanıcının ID değerini string olarak saklayacağız
    sub: str

    # Kullanıcının authorization rolü
    role: str