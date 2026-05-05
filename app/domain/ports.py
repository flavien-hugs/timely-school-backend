from typing import Protocol

from app.domain.entities import BillingCycle, Payment, Plan, School, Subscription, User


class PasswordHasherPort(Protocol):
    def hash(self, password: str) -> str:
        raise NotImplementedError

    def verify(self, password: str, password_hash: str) -> bool:
        raise NotImplementedError


class TokenServicePort(Protocol):
    def create_access_token(self, user_id: str) -> str:
        raise NotImplementedError

    def decode_access_token(self, token: str) -> str | None:
        raise NotImplementedError


class TimelyRepositoryPort(Protocol):
    def create_account(
        self,
        *,
        school_name: str,
        school_type: str,
        city: str,
        country: str,
        full_name: str,
        email: str,
        password_hash: str,
        email_verified: bool = False,
    ) -> tuple[User, School, Subscription]:
        raise NotImplementedError

    def find_user_by_email(self, email: str) -> User | None:
        raise NotImplementedError

    def create_email_otp(self, email: str) -> str | None:
        raise NotImplementedError

    def verify_email_otp(self, email: str, code: str) -> User:
        raise NotImplementedError

    def create_password_reset_token(self, email: str) -> str | None:
        raise NotImplementedError

    def update_password_with_reset_token(self, email: str, token: str, password_hash: str) -> User:
        raise NotImplementedError

    def get_user(self, user_id: str) -> User:
        raise NotImplementedError

    def get_school(self, school_id: str) -> School:
        raise NotImplementedError

    def get_subscription_for_school(self, school_id: str) -> Subscription:
        raise NotImplementedError

    def list_plans(self) -> list[Plan]:
        raise NotImplementedError

    def get_plan(self, plan_id: str) -> Plan:
        raise NotImplementedError

    def select_plan(self, school_id: str, plan_id: str, billing_cycle: BillingCycle) -> Subscription:
        raise NotImplementedError

    def create_manual_payment(self, school_id: str, payment_method: str, provider_reference: str | None) -> Payment:
        raise NotImplementedError

    def list_payments_for_subscription(self, subscription_id: str) -> list[Payment]:
        raise NotImplementedError

    def get_latest_payment_for_subscription(self, subscription_id: str) -> Payment | None:
        raise NotImplementedError
