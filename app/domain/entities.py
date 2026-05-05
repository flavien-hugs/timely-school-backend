from dataclasses import dataclass
from enum import StrEnum, unique
from typing import Literal


@unique
class SubscriptionStatus(StrEnum):
    TRIAL = "TRIAL"
    PENDING_PAYMENT = "PENDING_PAYMENT"
    ACTIVE = "ACTIVE"
    PAST_DUE = "PAST_DUE"
    GRACE_PERIOD = "GRACE_PERIOD"
    SUSPENDED = "SUSPENDED"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"


@unique
class BillingCycle(StrEnum):
    MONTHLY = "MONTHLY"
    YEARLY = "YEARLY"


@unique
class SchoolType(StrEnum):
    COLLEGE = "collège"
    LYCEE = "lycée"
    GROUPE_SCOLAIRE = "groupe scolaire"


@unique
class PaymentStatus(StrEnum):
    PENDING_REVIEW = "PENDING_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


@dataclass(frozen=True)
class School:
    id: str
    name: str
    type: str
    city: str | None = None
    country: str | None = None


@dataclass(frozen=True)
class User:
    id: str
    school_id: str
    full_name: str
    email: str
    role: Literal["SCHOOL_ADMIN", "PEDAGOGICAL_MANAGER", "SCHOOL_SECRETARY", "TEACHER"]
    password_hash: str
    email_verified: bool = False


@dataclass(frozen=True)
class Plan:
    id: str
    name: str
    description: str
    price_monthly: int
    price_yearly: int
    max_classes: int
    max_teachers: int
    max_students: int
    max_generations_per_month: int
    can_export_pdf: bool
    can_export_excel: bool
    can_import_excel: bool
    can_use_public_links: bool
    can_use_teacher_space: bool
    can_use_student_space: bool
    is_active: bool = True


@dataclass(frozen=True)
class Subscription:
    id: str
    school_id: str
    plan_id: str
    status: SubscriptionStatus
    billing_cycle: BillingCycle
    trial_ends_at: str | None
    current_period_start: str
    current_period_end: str
    cancelled_at: str | None = None


@dataclass(frozen=True)
class Payment:
    id: str
    subscription_id: str
    amount: int
    currency: str
    status: PaymentStatus
    payment_method: str
    provider_reference: str | None
    paid_at: str | None
    created_at: str


@dataclass(frozen=True)
class AuthSession:
    access_token: str
    user: User
    school: School
    subscription: Subscription


@dataclass(frozen=True)
class SchoolSession:
    user: User
    school: School
    subscription: Subscription


@dataclass(frozen=True)
class SubscriptionDetails:
    subscription: Subscription
    plan: Plan
    latest_payment: Payment | None


@dataclass(frozen=True)
class AuthActionResult:
    message: str
    dev_code: str | None = None
    dev_token: str | None = None
