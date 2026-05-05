from fastapi import APIRouter, Depends, Request, status

from app.application.commands import ForgotPasswordCommand, LoginCommand, RequestOtpCommand, ResetPasswordCommand, SignupCommand, VerifyOtpCommand
from app.application.services.auth_service import AuthService
from app.domain.entities import User
from app.presentation.api.dependencies import get_auth_service, get_current_user
from app.presentation.api.rate_limit import limiter
from app.presentation.api.schemas import (
    AuthActionResponse,
    AuthResponse,
    ForgotPasswordRequest,
    LoginRequest,
    OtpRequest,
    OtpVerifyRequest,
    ResetPasswordRequest,
    SessionResponse,
    SignupRequest,
)


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("5/minute")
def signup(
    request: Request,
    payload: SignupRequest,
    service: AuthService = Depends(get_auth_service),
) -> AuthResponse:
    _ = request
    session = service.signup(SignupCommand(**payload.model_dump()))
    return AuthResponse.from_domain(session)


@router.post("/login", response_model=AuthResponse)
@limiter.limit("10/minute")
def login(
    request: Request,
    payload: LoginRequest,
    service: AuthService = Depends(get_auth_service),
) -> AuthResponse:
    _ = request
    session = service.login(LoginCommand(**payload.model_dump()))
    return AuthResponse.from_domain(session)


@router.post("/otp/request", response_model=AuthActionResponse)
@limiter.limit("5/minute")
def request_otp(
    request: Request,
    payload: OtpRequest,
    service: AuthService = Depends(get_auth_service),
) -> AuthActionResponse:
    _ = request
    result = service.request_otp(RequestOtpCommand(**payload.model_dump()))
    return AuthActionResponse.from_domain(result)


@router.post("/otp/verify", response_model=SessionResponse)
@limiter.limit("10/minute")
def verify_otp(
    request: Request,
    payload: OtpVerifyRequest,
    service: AuthService = Depends(get_auth_service),
) -> SessionResponse:
    _ = request
    session = service.verify_otp(VerifyOtpCommand(**payload.model_dump()))
    return SessionResponse.from_domain(session)


@router.post("/password/forgot", response_model=AuthActionResponse)
@limiter.limit("5/minute")
def forgot_password(
    request: Request,
    payload: ForgotPasswordRequest,
    service: AuthService = Depends(get_auth_service),
) -> AuthActionResponse:
    _ = request
    result = service.forgot_password(ForgotPasswordCommand(**payload.model_dump()))
    return AuthActionResponse.from_domain(result)


@router.post("/password/reset", response_model=AuthActionResponse)
@limiter.limit("5/minute")
def reset_password(
    request: Request,
    payload: ResetPasswordRequest,
    service: AuthService = Depends(get_auth_service),
) -> AuthActionResponse:
    _ = request
    result = service.reset_password(ResetPasswordCommand(**payload.model_dump()))
    return AuthActionResponse.from_domain(result)


@router.get("/me", response_model=SessionResponse)
@limiter.limit("60/minute")
def me(
    request: Request,
    current_user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service),
) -> SessionResponse:
    _ = request
    return SessionResponse.from_domain(service.get_session(current_user))
