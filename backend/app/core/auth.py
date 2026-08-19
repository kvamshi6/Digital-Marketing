"""Fail-closed local bearer-token verification for development and automated tests."""

import base64
import hashlib
import hmac
import json
import time
from dataclasses import dataclass

from fastapi import HTTPException, status


@dataclass(frozen=True)
class AuthenticatedActor:
    user_id: str


def create_test_token(user_id: str, secret: str, *, expires_in_seconds: int = 3600) -> str:
    """Create a test token; the application exposes no token-issuing endpoint."""

    payload = json.dumps({"sub": user_id, "exp": int(time.time()) + expires_in_seconds}).encode()
    encoded = base64.urlsafe_b64encode(payload).rstrip(b"=")
    signature = hmac.new(secret.encode(), encoded, hashlib.sha256).digest()
    return f"{encoded.decode()}.{base64.urlsafe_b64encode(signature).rstrip(b'=').decode()}"


def verify_bearer_token(authorization: str | None, secret: str | None) -> AuthenticatedActor:
    if not secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication is not configured",
        )
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bearer authentication is required",
        )
    try:
        encoded, provided_signature = authorization.removeprefix("Bearer ").split(".", maxsplit=1)
        expected = hmac.new(secret.encode(), encoded.encode(), hashlib.sha256).digest()
        actual = base64.urlsafe_b64decode(provided_signature + "=" * (-len(provided_signature) % 4))
        if not hmac.compare_digest(expected, actual):
            raise ValueError("signature")
        payload = json.loads(base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4)))
        if not isinstance(payload.get("sub"), str) or int(payload["exp"]) <= time.time():
            raise ValueError("claims")
        return AuthenticatedActor(user_id=payload["sub"])
    except (ValueError, json.JSONDecodeError, UnicodeDecodeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired bearer token",
        ) from None
