from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.order import OrderStatus

class OrderRepo:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, order_id: int) -> Order | None:
        return self.db.get(Order, order_id)

    def get_by_user(self, user_id: int) -> list[Order]:
        stmt = (
            select(Order)
            .where(Order.user_id == user_id)
            .where(Order.status != OrderStatus.PENDING)
            .order_by(Order.created_at.desc())
        )
        return list(self.db.execute(stmt).scalars())

    def create(self, user_id: int) -> Order:
        order = Order(user_id=user_id)
        self.db.add(order)
        self.db.flush()
        return order

    def get_pending(self, user_id: int, *, for_update: bool = False) -> Order | None:
        stmt = (
            select(Order)
            .where(Order.user_id == user_id)
            .where(Order.status == OrderStatus.PENDING)
        )
        if for_update:
            stmt = stmt.with_for_update()
        return self.db.execute(stmt).scalar_one_or_none()

    def list_submitted_orders(self) -> list[Order]:
        statuses = (OrderStatus.PLACED, OrderStatus.CONFIRMED, OrderStatus.CANCELLED)
        stmt = (
            select(Order)
            .where(Order.status.in_(statuses))
            .order_by(Order.created_at.desc(), Order.order_id.desc())
        )

        return list(self.db.execute(stmt).scalars())

    def confirm_placed_order(self, order_id: int) -> bool:
        stmt = (
            update(Order)
            .where(Order.order_id == order_id, Order.status == OrderStatus.PLACED)
            .values(status=OrderStatus.CONFIRMED)
            .returning(Order.order_id)
        )
        return self.db.execute(stmt).scalar_one_or_none() is not None
