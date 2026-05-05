from fastapi import APIRouter, Depends, Request, status
from fastapi_pagination import Page, paginate

from app.application.commands import ManualPaymentCommand, SelectPlanCommand
from app.application.services.subscription_service import SubscriptionService
from app.domain.entities import User
from app.presentation.api.dependencies import get_current_user, get_subscription_service
from app.presentation.api.rate_limit import limiter
from app.presentation.api.schemas import (
    ManualPaymentRequest,
    PaymentResponse,
    PlanResponse,
    SelectPlanRequest,
    SubscriptionDetailsResponse,
)


router = APIRouter(tags=["subscription"])


@router.get("/plans", response_model=Page[PlanResponse])
@limiter.limit("60/minute")
def list_plans(
    request: Request,
    service: SubscriptionService = Depends(get_subscription_service),
) -> Page[PlanResponse]:
    _ = request
    return paginate([PlanResponse.from_domain(plan) for plan in service.list_plans()])


@router.get("/subscription", response_model=SubscriptionDetailsResponse)
@limiter.limit("60/minute")
def get_subscription(
    request: Request,
    current_user: User = Depends(get_current_user),
    service: SubscriptionService = Depends(get_subscription_service),
) -> SubscriptionDetailsResponse:
    _ = request
    return SubscriptionDetailsResponse.from_domain(service.get_subscription_details(current_user.school_id))


@router.post("/subscription/select-plan", response_model=SubscriptionDetailsResponse)
@limiter.limit("20/minute")
def select_plan(
    request: Request,
    payload: SelectPlanRequest,
    current_user: User = Depends(get_current_user),
    service: SubscriptionService = Depends(get_subscription_service),
) -> SubscriptionDetailsResponse:
    _ = request
    details = service.select_plan(
        SelectPlanCommand(
            school_id=current_user.school_id,
            plan_id=payload.plan_id,
            billing_cycle=payload.billing_cycle,
        )
    )
    return SubscriptionDetailsResponse.from_domain(details)


@router.post("/subscription/manual-payment", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
def create_manual_payment(
    request: Request,
    payload: ManualPaymentRequest,
    current_user: User = Depends(get_current_user),
    service: SubscriptionService = Depends(get_subscription_service),
) -> PaymentResponse:
    _ = request
    payment = service.create_manual_payment(
        ManualPaymentCommand(
            school_id=current_user.school_id,
            payment_method=payload.payment_method,
            provider_reference=payload.provider_reference,
        )
    )
    return PaymentResponse.from_domain(payment)


@router.get("/subscription/payments", response_model=Page[PaymentResponse])
@limiter.limit("30/minute")
def list_payments(
    request: Request,
    current_user: User = Depends(get_current_user),
    service: SubscriptionService = Depends(get_subscription_service),
) -> Page[PaymentResponse]:
    _ = request
    payments = service.list_payments(current_user.school_id)
    return paginate([PaymentResponse.from_domain(payment) for payment in payments])
