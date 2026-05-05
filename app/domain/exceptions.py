class DomainError(Exception):
    default_message = "Une erreur est survenue."

    def __init__(self, message: str | None = None) -> None:
        super().__init__(message or self.default_message)
        self.message = message or self.default_message


class AuthenticationError(DomainError):
    default_message = "Authentification requise."


class InvalidCredentialsError(AuthenticationError):
    default_message = "Identifiants invalides."


class DuplicateEntityError(DomainError):
    default_message = "Cette ressource existe déjà."


class EntityNotFoundError(DomainError):
    default_message = "Ressource introuvable."


class InvalidOperationError(DomainError):
    default_message = "Opération invalide."
