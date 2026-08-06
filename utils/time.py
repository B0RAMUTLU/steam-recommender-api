from datetime import datetime, timezone


def utc_now() -> datetime:
    """
    Uygulamanın her yerinde kullanılacak
    timezone-aware güncel UTC zamanını döndürür.

    Örnek:
    2026-08-06T11:07:00+00:00
    """

    return datetime.now(timezone.utc)