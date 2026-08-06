from pwdlib import PasswordHash


# Güncel ve güvenli parola hashleme ayarlarını kullanır.
# PasswordHash.recommended() Argon2 algoritmasını seçer.
password_hasher = PasswordHash.recommended()


# Sistemde bulunmayan kullanıcılar için kullanılacak sahte hash.
# Kullanıcı bulunamadığında da parola kontrolü yaparak
# login cevap sürelerini birbirine yaklaştırmaya yardımcı olur.
DUMMY_PASSWORD_HASH = password_hasher.hash(
    "this-is-not-a-real-user-password"
)


def hash_password(plain_password: str) -> str:
    """
    Kullanıcının gönderdiği düz şifreyi
    Argon2 hash değerine dönüştürür.

    Bu fonksiyon register sırasında kullanılır.
    """

    return password_hasher.hash(plain_password)


def verify_password(
    plain_password: str,
    stored_password_hash: str,
) -> bool:
    """
    Kullanıcının girdiği düz şifreyi
    database'deki kayıtlı hash ile karşılaştırır.

    Şifre doğruysa True,
    yanlışsa False döndürür.
    """

    return password_hasher.verify(
        plain_password,
        stored_password_hash,
    )