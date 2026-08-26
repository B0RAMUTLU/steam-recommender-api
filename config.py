from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Uygulamanın environment variable ayarlarını yönetir.

    Değerler doğrudan kod içine yazılmaz.
    Proje kökündeki .env dosyasından okunur.
    """

    # PostgreSQL bağlantı adresi
    database_url: str


    steam_api_key: str


    # JWT token'larını imzalamak ve doğrulamak için kullanılan gizli anahtar
    jwt_secret_key: str

    # JWT imzalama algoritması
    jwt_algorithm: str = "HS256"

    # Access token'ın dakika cinsinden geçerlilik süresi
    access_token_expire_minutes: int = 30

    # Ayarların proje kökündeki .env dosyasından okunmasını sağlar
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


# Uygulamanın farklı dosyalarında kullanılacak tek ayar nesnesi
settings = Settings()