from dataclasses import dataclass

from app.domain.entities import BillingCycle


@dataclass(frozen=True)
class SignupCommand:
    school_name: str
    school_type: str
    full_name: str
    email: str
    password: str
    city: str | None = None
    country: str | None = None


@dataclass(frozen=True)
class LoginCommand:
    email: str
    password: str


@dataclass(frozen=True)
class RequestOtpCommand:
    email: str


@dataclass(frozen=True)
class VerifyOtpCommand:
    email: str
    code: str


@dataclass(frozen=True)
class ForgotPasswordCommand:
    email: str


@dataclass(frozen=True)
class ResetPasswordCommand:
    email: str
    token: str
    new_password: str


@dataclass(frozen=True)
class SelectPlanCommand:
    school_id: str
    plan_id: str
    billing_cycle: BillingCycle


@dataclass(frozen=True)
class ManualPaymentCommand:
    school_id: str
    payment_method: str
    provider_reference: str | None
