from app.repo.order_repo import OrderRepo


class ManagerService:
    def __init__(self, session):
        self.order_repo = OrderRepo(session)

    def get_orders(self):
        return self.order_repo.list_submitted_orders()

    def confirm_order(self, order_id: int) -> None:
        if not self.order_repo.confirm_placed_order(order_id):
            raise ValueError("Подтвердить можно только существующий заказ со статусом «Оформлен».")
