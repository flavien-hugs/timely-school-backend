import base64
import hashlib
import hmac
import json
import os
import time


class HMACTokenService:
    def __init__(self, secret_key: str | None = None, ttl_seconds: int = 60 * 60 * 24) -> None:
        self.secret_key = secret_key or os.getenv("TIMELY_SECRET_KEY", "dev-secret-change-me")
        self.ttl_seconds = ttl_seconds

    def create_access_token(self, user_id: str) -> str:
        payload = {
            "sub": user_id,
            "exp": int(time.time()) + self.ttl_seconds,
        }
        encoded_payload = self._b64(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
        signature = self._sign(encoded_payload)
        return f"{encoded_payload}.{signature}"

    def decode_access_token(self, token: str) -> str | None:
        try:
            encoded_payload, signature = token.split(".", 1)
        except ValueError:
            return None

        if not hmac.compare_digest(self._sign(encoded_payload), signature):
            return None

        try:
            payload = json.loads(self._unb64(encoded_payload))
        except (ValueError, json.JSONDecodeError):
            return None

        if int(payload.get("exp", 0)) < int(time.time()):
            return None

        subject = payload.get("sub")
        return subject if isinstance(subject, str) else None

    def _sign(self, encoded_payload: str) -> str:
        digest = hmac.new(
            self.secret_key.encode("utf-8"),
            encoded_payload.encode("utf-8"),
            hashlib.sha256,
        ).digest()
        return self._b64(digest)

    @staticmethod
    def _b64(value: bytes) -> str:
        return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")

    @staticmethod
    def _unb64(value: str) -> bytes:
        padding = "=" * (-len(value) % 4)
        return base64.urlsafe_b64decode(value + padding)
