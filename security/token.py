from datetime import timedelta

import jwt
from jwt.exceptions import (
    ExpiredSignatureError,
    InvalidTokenError as PyJWTInvalidTokenError,
)

from config import settings
from schemas.auth import TokenPayload
from utils.time import utc_now


class TokenExpiredError(Exception):
    """
    JWT access token'ın kullanım süresi dolduğunda
    oluşturulan uygulama hatası.
    """

    pass


class InvalidAccessTokenError(Exception):
    """
    JWT geçersiz, değiştirilmiş veya çözülemiyorsa
    oluşturulan uygulama hatası.
    """

    pass


def create_access_token(
    user_id: int,
    role: str,
) -> str:
    """
    Kullanıcı için imzalanmış JWT access token oluşturur.

    user_id:
        Token'ın ait olduğu kullanıcının database ID değeri.

    role:
        Kullanıcının authorization rolü.

    return:
        Authorization header içinde kullanılacak JWT string'i.
    """

    # Token'ın oluşturulduğu güncel global UTC zamanı
    issued_at = utc_now()

    # Token'ın geçerliliğini kaybedeceği UTC zamanı
    expires_at = issued_at + timedelta(
        minutes=settings.access_token_expire_minutes
    )

    # JWT içerisinde saklanacak veriler
    token_payload = {
        # Token'ın hangi kullanıcıya ait olduğunu belirtir
        "sub": str(user_id),

        # Kullanıcının authorization rolü
        "role": role,

        # Token'ın oluşturulduğu UTC zamanı
        "iat": issued_at,

        # Token'ın geçerliliğini kaybedeceği UTC zamanı
        "exp": expires_at,
    }

    # Payload'u gizli anahtarla imzalayıp JWT string'i oluşturur
    return jwt.encode(
        token_payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> TokenPayload:
    """
    Gelen JWT access token'ı doğrular ve içeriğini okur.

    Token'ın:
    - İmzası
    - Süresi
    - Gerekli alanları

    kontrol edilir.
    """

    try:
        # Token'ın imzasını ve expiration süresini doğrular
        decoded_payload = jwt.decode(
            token,
            settings.jwt_secret_key,

            # Yalnızca bizim belirlediğimiz algoritmayı kabul eder
            algorithms=[settings.jwt_algorithm],

            # Bu alanların token içinde bulunmasını zorunlu yapar
            options={
                "require": [
                    "sub",
                    "role",
                    "iat",
                    "exp",
                ]
            },
        )

        # Çözülen dictionary'yi Pydantic DTO ile doğrular
        return TokenPayload.model_validate(decoded_payload)

    except ExpiredSignatureError as error:
        # Token'ın exp süresi geçmişse özel hata oluşturur
        raise TokenExpiredError(
            "Access token'ın süresi dolmuş."
        ) from error

    except PyJWTInvalidTokenError as error:
        # İmza hatalıysa veya token bozuksa özel hata oluşturur
        raise InvalidAccessTokenError(
            "Geçersiz access token."
        ) from error