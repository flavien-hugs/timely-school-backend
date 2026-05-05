import hashlib
import hmac
from secrets import token_hex


class PBKDF2PasswordHasher:
    def hash(self, password: str, salt: str | None = None) -> str:
        password_salt = salt or token_hex(16)
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            password_salt.encode("utf-8"),
            120_000,
        ).hex()
        return f"{password_salt}${digest}"

    def verify(self, password: str, password_hash: str) -> bool:
        salt, expected_digest = password_hash.split("$", 1)
        candidate = self.hash(password, salt).split("$", 1)[1]
        return hmac.compare_digest(candidate, expected_digest)
