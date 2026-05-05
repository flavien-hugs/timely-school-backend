from app.application.services.auth_service import AuthService
from app.application.services.subscription_service import SubscriptionService
from app.infrastructure.repositories.memory import MemoryTimelyRepository
from app.infrastructure.security.password_hasher import PBKDF2PasswordHasher
from app.infrastructure.security.token_service import HMACTokenService
from app.domain.exceptions import DuplicateEntityError


repository = MemoryTimelyRepository()
password_hasher = PBKDF2PasswordHasher()
token_service = HMACTokenService()
auth_service = AuthService(repository, password_hasher, token_service)
subscription_service = SubscriptionService(repository)


def seed_demo_account() -> None:
    try:
        _, school, _ = repository.create_account(
            school_name="Lycée Démo Timely",
            school_type="lycée",
            city="Abidjan",
            country="Côte d'Ivoire",
            full_name="Admin Démo",
            email="admin@demo.timelyschool.ci",
            password_hash=password_hasher.hash("password123"),
            email_verified=True,
        )
        repository.create_manual_payment(
            school_id=school.id,
            payment_method="demo",
            provider_reference="DEMO-ACCOUNT",
        )
    except DuplicateEntityError:
        pass


seed_demo_account()
