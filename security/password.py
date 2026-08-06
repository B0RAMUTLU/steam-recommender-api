from pwdlib import PasswordHash


# Güncel ve güvenli parola hashleme ayarlarını kullanır.
# PasswordHash.recommended() Argon2 algoritmasını seçer.
password_hasher = PasswordHash.recommended()


def hash_password(plain_password: str) -> str:
    """
    Kullanıcının gönderdiği düz şifreyi hash'e dönüştürür.

    Bu fonksiyon kayıt/register sırasında kullanılacak.
    Dönen hash PostgreSQL'deki password_hash kolonuna kaydedilecek.
    """

    return password_hasher.hash(plain_password)


def verify_password(
    plain_password: str,
    stored_password_hash: str,
) -> bool:
    """
    Login sırasında gönderilen şifreyi kayıtlı hash ile doğrular.

    Hash geri çözülmez.
    Sonuç eşleşiyorsa True, eşleşmiyorsa False olur.
    """

    return password_hasher.verify(
        plain_password,
        stored_password_hash,
    )