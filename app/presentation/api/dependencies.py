from typing import Annotated

from fastapi import Depends, Header

from app.application.services.auth_service import AuthService
from app.application.services.subscription_service import SubscriptionService
from app.container import auth_service, subscription_service
from app.domain.entities import User
from app.domain.exceptions import AuthenticationError


def get_auth_service() -> AuthService:
    return auth_service


def get_subscription_service() -> SubscriptionService:
    return subscription_service


def get_current_user(
    authorization: Annotated[str | None, Header()] = None,
    service: AuthService = Depends(get_auth_service),
) -> User:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise AuthenticationError()

    token = authorization.split(" ", 1)[1]
    return service.get_user_from_token(token)
