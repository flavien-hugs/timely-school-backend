from dataclasses import replace
from datetime import UTC, datetime, timedelta
from secrets import randbelow
from uuid import uuid4

from app.domain.entities import BillingCycle, Payment, PaymentStatus, Plan, School, Subscription, SubscriptionStatus, User
from app.domain.exceptions import DuplicateEntityError, EntityNotFoundError, InvalidOperationError


def now_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


def future_iso(days: int) -> str:
    return (datetime.now(UTC) + timedelta(days=days)).replace(microsecond=0).isoformat()


class MemoryTimelyRepository:
    def __init__(self) -> None:
        self.schools: dict[str, School] = {}
        self.users: dict[str, User] = {}
        self.users_by_email: dict[str, str] = {}
        self.plans: dict[str, Plan] = {}
        self.subscriptions: dict[str, Subscription] = {}
        self.subscriptions_by_school: dict[str, str] = {}
        self.payments: dict[str, Payment] = {}
        self.email_otps: dict[str, tuple[str, datetime]] = {}
        self.password_reset_tokens: dict[str, tuple[str, datetime]] = {}
        self._seed_plans()

    def create_account(
        self,
        *,
        school_name: str,
        school_type: str,
        full_name: str,
        email: str,
        password_hash: str,
        city: str | None = None,
        country: str | None = None,
        email_verified: bool = False,
    ) -> tuple[User, School, Subscription]:
        normalized_email = email.lower()
        if normalized_email in self.users_by_email:
            raise DuplicateEntityError("Un compte existe déjà avec cet email.")

        school = School(
            id=str(uuid4()),
            name=school_name,
            type=school_type,
            city=city,
            country=country,
        )
        user = User(
            id=str(uuid4()),
            school_id=school.id,
            full_name=full_name,
            email=normalized_email,
            role="SCHOOL_ADMIN",
            password_hash=password_hash,
            email_verified=email_verified,
        )
        subscription = self._create_trial_subscription(school.id)

        self.schools[school.id] = school
        self.users[user.id] = user
        self.users_by_email[normalized_email] = user.id
        self.subscriptions[subscription.id] = subscription
        self.subscriptions_by_school[school.id] = subscription.id
        return user, school, subscription

    def find_user_by_email(self, email: str) -> User | None:
        user_id = self.users_by_email.get(email.lower())
        return self.users.get(user_id) if user_id else None

    def create_email_otp(self, email: str) -> str | None:
        normalized_email = email.lower()
        if normalized_email not in self.users_by_email:
            return None

        code = self._six_digit_code()
        self.email_otps[normalized_email] = (code, self._expires_in(minutes=15))
        return code

    def verify_email_otp(self, email: str, code: str) -> User:
        normalized_email = email.lower()
        expected = self.email_otps.get(normalized_email)
        if not expected:
            raise InvalidOperationError("Code de vérification invalide ou expiré.")

        expected_code, expires_at = expected
        if datetime.now(UTC) > expires_at or expected_code != code:
            raise InvalidOperationError("Code de vérification invalide ou expiré.")

        user = self.find_user_by_email(normalized_email)
        if not user:
            raise EntityNotFoundError("Utilisateur introuvable.")

        verified_user = replace(user, email_verified=True)
        self.users[verified_user.id] = verified_user
        del self.email_otps[normalized_email]
        return verified_user

    def create_password_reset_token(self, email: str) -> str | None:
        normalized_email = email.lower()
        if normalized_email not in self.users_by_email:
            return None

        token = self._six_digit_code()
        self.password_reset_tokens[normalized_email] = (token, self._expires_in(minutes=30))
        return token

    def update_password_with_reset_token(self, email: str, token: str, password_hash: str) -> User:
        normalized_email = email.lower()
        expected = self.password_reset_tokens.get(normalized_email)
        if not expected:
            raise InvalidOperationError("Code de réinitialisation invalide ou expiré.")

        expected_token, expires_at = expected
        if datetime.now(UTC) > expires_at or expected_token != token:
            raise InvalidOperationError("Code de réinitialisation invalide ou expiré.")

        user = self.find_user_by_email(normalized_email)
        if not user:
            raise EntityNotFoundError("Utilisateur introuvable.")

        updated_user = replace(user, password_hash=password_hash, email_verified=True)
        self.users[updated_user.id] = updated_user
        del self.password_reset_tokens[normalized_email]
        return updated_user

    def get_user(self, user_id: str) -> User:
        user = self.users.get(user_id)
        if not user:
            raise EntityNotFoundError("Utilisateur introuvable.")
        return user

    def get_school(self, school_id: str) -> School:
        school = self.schools.get(school_id)
        if not school:
            raise EntityNotFoundError("Établissement introuvable.")
        return school

    def get_subscription_for_school(self, school_id: str) -> Subscription:
        subscription_id = self.subscriptions_by_school.get(school_id)
        if not subscription_id:
            raise EntityNotFoundError("Abonnement introuvable.")
        return self.subscriptions[subscription_id]

    def list_plans(self) -> list[Plan]:
        return [plan for plan in self.plans.values() if plan.is_active]

    def get_plan(self, plan_id: str) -> Plan:
        plan = self.plans.get(plan_id)
        if not plan or not plan.is_active:
            raise EntityNotFoundError("Plan introuvable.")
        return plan

    def select_plan(self, school_id: str, plan_id: str, billing_cycle: BillingCycle) -> Subscription:
        self.get_plan(plan_id)
        current = self.get_subscription_for_school(school_id)
        updated = replace(
            current,
            plan_id=plan_id,
            billing_cycle=billing_cycle,
            status=SubscriptionStatus.PAST_DUE,
            current_period_start=now_iso(),
            current_period_end=future_iso(365 if billing_cycle == BillingCycle.YEARLY else 30),
        )
        self.subscriptions[updated.id] = updated
        return updated

    def create_manual_payment(self, school_id: str, payment_method: str, provider_reference: str | None) -> Payment:
        subscription = self.get_subscription_for_school(school_id)
        plan = self.get_plan(subscription.plan_id)
        amount = plan.price_yearly if subscription.billing_cycle == BillingCycle.YEARLY else plan.price_monthly
        payment = Payment(
            id=str(uuid4()),
            subscription_id=subscription.id,
            amount=amount,
            currency="XOF",
            status=PaymentStatus.PENDING_REVIEW,
            payment_method=payment_method,
            provider_reference=provider_reference,
            paid_at=None,
            created_at=now_iso(),
        )
        self.payments[payment.id] = payment
        self.subscriptions[subscription.id] = replace(subscription, status=SubscriptionStatus.PENDING_PAYMENT)
        return payment

    def list_payments_for_subscription(self, subscription_id: str) -> list[Payment]:
        return [payment for payment in self.payments.values() if payment.subscription_id == subscription_id]

    def get_latest_payment_for_subscription(self, subscription_id: str) -> Payment | None:
        payments = self.list_payments_for_subscription(subscription_id)
        return payments[-1] if payments else None

    def _create_trial_subscription(self, school_id: str) -> Subscription:
        return Subscription(
            id=str(uuid4()),
            school_id=school_id,
            plan_id="standard",
            status=SubscriptionStatus.TRIAL,
            billing_cycle=BillingCycle.MONTHLY,
            trial_ends_at=future_iso(14),
            current_period_start=now_iso(),
            current_period_end=future_iso(14),
        )

    def _seed_plans(self) -> None:
        plans = [
            Plan(
                id="starter",
                name="Starter",
                description="Pour un petit établissement qui démarre avec une planification simple.",
                price_monthly=25000,
                price_yearly=250000,
                max_classes=10,
                max_teachers=25,
                max_students=600,
                max_generations_per_month=10,
                can_export_pdf=True,
                can_export_excel=False,
                can_import_excel=False,
                can_use_public_links=False,
                can_use_teacher_space=False,
                can_use_student_space=False,
            ),
            Plan(
                id="standard",
                name="Standard",
                description="Pour gérer un établissement complet avec exports et génération avancée.",
                price_monthly=60000,
                price_yearly=600000,
                max_classes=40,
                max_teachers=120,
                max_students=2500,
                max_generations_per_month=50,
                can_export_pdf=True,
                can_export_excel=True,
                can_import_excel=False,
                can_use_public_links=True,
                can_use_teacher_space=True,
                can_use_student_space=False,
            ),
            Plan(
                id="pro",
                name="Pro",
                description="Pour les établissements qui veulent plusieurs scénarios et l'import Excel.",
                price_monthly=120000,
                price_yearly=1200000,
                max_classes=120,
                max_teachers=300,
                max_students=8000,
                max_generations_per_month=200,
                can_export_pdf=True,
                can_export_excel=True,
                can_import_excel=True,
                can_use_public_links=True,
                can_use_teacher_space=True,
                can_use_student_space=True,
            ),
        ]
        self.plans = {plan.id: plan for plan in plans}

    def _expires_in(self, minutes: int) -> datetime:
        return datetime.now(UTC) + timedelta(minutes=minutes)

    def _six_digit_code(self) -> str:
        return f"{randbelow(1_000_000):06d}"
