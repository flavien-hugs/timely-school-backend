from app.application.commands import ManualPaymentCommand, SelectPlanCommand
from app.domain.entities import Payment, Plan, SubscriptionDetails
from app.domain.ports import TimelyRepositoryPort


class SubscriptionService:
    def __init__(self, repository: TimelyRepositoryPort) -> None:
        self.repository = repository

    def list_plans(self) -> list[Plan]:
        return self.repository.list_plans()

    def get_subscription_details(self, school_id: str) -> SubscriptionDetails:
        subscription = self.repository.get_subscription_for_school(school_id)
        return SubscriptionDetails(
            subscription=subscription,
            plan=self.repository.get_plan(subscription.plan_id),
            latest_payment=self.repository.get_latest_payment_for_subscription(subscription.id),
        )

    def select_plan(self, command: SelectPlanCommand) -> SubscriptionDetails:
        subscription = self.repository.select_plan(command.school_id, command.plan_id, command.billing_cycle)
        return SubscriptionDetails(
            subscription=subscription,
            plan=self.repository.get_plan(subscription.plan_id),
            latest_payment=self.repository.get_latest_payment_for_subscription(subscription.id),
        )

    def create_manual_payment(self, command: ManualPaymentCommand) -> Payment:
        return self.repository.create_manual_payment(
            command.school_id,
            command.payment_method,
            command.provider_reference,
        )

    def list_payments(self, school_id: str) -> list[Payment]:
        subscription = self.repository.get_subscription_for_school(school_id)
        return self.repository.list_payments_for_subscription(subscription.id)
