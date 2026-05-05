from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.domain.entities import BillingCycle, PaymentStatus, SchoolType, SubscriptionStatus
from app.domain.entities import AuthActionResult as DomainAuthActionResult
from app.domain.entities import AuthSession as DomainAuthSession
from app.domain.entities import Payment as DomainPayment
from app.domain.entities import Plan as DomainPlan
from app.domain.entities import School as DomainSchool
from app.domain.entities import SchoolSession as DomainSchoolSession
from app.domain.entities import Subscription as DomainSubscription
from app.domain.entities import SubscriptionDetails as DomainSubscriptionDetails
from app.domain.entities import User as DomainUser


class SchoolTypeResponse(BaseModel):
    value: str
    label: str


class SignupRequest(BaseModel):
    school_name: str = Field(min_length=2)
    school_type: SchoolType = SchoolType.LYCEE
    full_name: str = Field(min_length=2)
    email: EmailStr
    password: str = Field(min_length=8)
    city: str | None = None
    country: str | None = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class OtpRequest(BaseModel):
    email: EmailStr


class OtpVerifyRequest(BaseModel):
    email: EmailStr
    code: str = Field(min_length=6, max_length=6, pattern=r"^\d{6}$")


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    email: EmailStr
    token: str = Field(min_length=6)
    new_password: str = Field(min_length=8)


class SelectPlanRequest(BaseModel):
    plan_id: str
    billing_cycle: BillingCycle = BillingCycle.MONTHLY


class ManualPaymentRequest(BaseModel):
    payment_method: str = Field(min_length=2)
    provider_reference: str | None = None


class SchoolResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    type: str
    city: str | None
    country: str | None

    @classmethod
    def from_domain(cls, school: DomainSchool) -> "SchoolResponse":
        return cls.model_validate(school)


class PublicUserResponse(BaseModel):
    id: str
    school_id: str
    full_name: str
    email: EmailStr
    role: str
    email_verified: bool

    @classmethod
    def from_domain(cls, user: DomainUser) -> "PublicUserResponse":
        return cls(
            id=user.id,
            school_id=user.school_id,
            full_name=user.full_name,
            email=user.email,
            role=user.role,
            email_verified=user.email_verified,
        )


class PlanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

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
    is_active: bool

    @classmethod
    def from_domain(cls, plan: DomainPlan) -> "PlanResponse":
        return cls.model_validate(plan)


class SubscriptionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    school_id: str
    plan_id: str
    status: SubscriptionStatus
    billing_cycle: BillingCycle
    trial_ends_at: str | None
    current_period_start: str
    current_period_end: str
    cancelled_at: str | None

    @classmethod
    def from_domain(cls, subscription: DomainSubscription) -> "SubscriptionResponse":
        return cls.model_validate(subscription)


class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    subscription_id: str
    amount: int
    currency: str
    status: PaymentStatus
    payment_method: str
    provider_reference: str | None
    paid_at: str | None
    created_at: str

    @classmethod
    def from_domain(cls, payment: DomainPayment) -> "PaymentResponse":
        return cls.model_validate(payment)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: PublicUserResponse
    school: SchoolResponse
    subscription: SubscriptionResponse

    @classmethod
    def from_domain(cls, session: DomainAuthSession) -> "AuthResponse":
        return cls(
            access_token=session.access_token,
            user=PublicUserResponse.from_domain(session.user),
            school=SchoolResponse.from_domain(session.school),
            subscription=SubscriptionResponse.from_domain(session.subscription),
        )


class SessionResponse(BaseModel):
    user: PublicUserResponse
    school: SchoolResponse
    subscription: SubscriptionResponse

    @classmethod
    def from_domain(cls, session: DomainSchoolSession) -> "SessionResponse":
        return cls(
            user=PublicUserResponse.from_domain(session.user),
            school=SchoolResponse.from_domain(session.school),
            subscription=SubscriptionResponse.from_domain(session.subscription),
        )


class AuthActionResponse(BaseModel):
    message: str
    dev_code: str | None = None
    dev_token: str | None = None

    @classmethod
    def from_domain(cls, result: DomainAuthActionResult) -> "AuthActionResponse":
        return cls(
            message=result.message,
            dev_code=result.dev_code,
            dev_token=result.dev_token,
        )


class SubscriptionDetailsResponse(BaseModel):
    subscription: SubscriptionResponse
    plan: PlanResponse
    latest_payment: PaymentResponse | None = None

    @classmethod
    def from_domain(cls, details: DomainSubscriptionDetails) -> "SubscriptionDetailsResponse":
        return cls(
            subscription=SubscriptionResponse.from_domain(details.subscription),
            plan=PlanResponse.from_domain(details.plan),
            latest_payment=PaymentResponse.from_domain(details.latest_payment) if details.latest_payment else None,
        )
