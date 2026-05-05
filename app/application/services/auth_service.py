from app.application.commands import ForgotPasswordCommand, LoginCommand, RequestOtpCommand, ResetPasswordCommand, SignupCommand, VerifyOtpCommand
from app.domain.entities import AuthActionResult, AuthSession, SchoolSession, User
from app.domain.exceptions import AuthenticationError, EntityNotFoundError, InvalidCredentialsError
from app.domain.ports import PasswordHasherPort, TimelyRepositoryPort, TokenServicePort


class AuthService:
    def __init__(
        self,
        repository: TimelyRepositoryPort,
        password_hasher: PasswordHasherPort,
        token_service: TokenServicePort,
    ) -> None:
        self.repository = repository
        self.password_hasher = password_hasher
        self.token_service = token_service

    def signup(self, command: SignupCommand) -> AuthSession:
        user, school, subscription = self.repository.create_account(
            school_name=command.school_name,
            school_type=command.school_type,
            city=command.city,
            country=command.country,
            full_name=command.full_name,
            email=command.email,
            password_hash=self.password_hasher.hash(command.password),
        )
        self.repository.create_email_otp(user.email)
        return AuthSession(
            access_token=self.token_service.create_access_token(user.id),
            user=user,
            school=school,
            subscription=subscription,
        )

    def login(self, command: LoginCommand) -> AuthSession:
        user = self.repository.find_user_by_email(command.email)
        if not user or not self.password_hasher.verify(command.password, user.password_hash):
            raise InvalidCredentialsError()

        school = self.repository.get_school(user.school_id)
        subscription = self.repository.get_subscription_for_school(user.school_id)
        return AuthSession(
            access_token=self.token_service.create_access_token(user.id),
            user=user,
            school=school,
            subscription=subscription,
        )

    def request_otp(self, command: RequestOtpCommand) -> AuthActionResult:
        code = self.repository.create_email_otp(command.email)
        return AuthActionResult(
            message="Si ce compte existe, un code de vérification vient d'être généré.",
            dev_code=code,
        )

    def verify_otp(self, command: VerifyOtpCommand) -> SchoolSession:
        user = self.repository.verify_email_otp(command.email, command.code)
        return self.get_session(user)

    def forgot_password(self, command: ForgotPasswordCommand) -> AuthActionResult:
        token = self.repository.create_password_reset_token(command.email)
        return AuthActionResult(
            message="Si ce compte existe, un code de réinitialisation vient d'être généré.",
            dev_token=token,
        )

    def reset_password(self, command: ResetPasswordCommand) -> AuthActionResult:
        self.repository.update_password_with_reset_token(
            command.email,
            command.token,
            self.password_hasher.hash(command.new_password),
        )
        return AuthActionResult(message="Le mot de passe a été mis à jour.")

    def get_user_from_token(self, token: str) -> User:
        user_id = self.token_service.decode_access_token(token)
        if not user_id:
            raise AuthenticationError("Session invalide ou expirée.")
        try:
            return self.repository.get_user(user_id)
        except EntityNotFoundError as exc:
            raise AuthenticationError("Session invalide ou expirée.") from exc

    def get_session(self, user: User) -> SchoolSession:
        return SchoolSession(
            user=user,
            school=self.repository.get_school(user.school_id),
            subscription=self.repository.get_subscription_for_school(user.school_id),
        )
