from __future__ import annotations
from typing import Optional, Sequence
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.orm import Session
from domain.models import Order, OrderStatus
from infra.db.interfaces.order_repo import OrderRepo


class SqlAlchemyOrderRepo(OrderRepo):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, order_id: str) -> Optional[Order]:
        return self.session.get(Order, order_id)

    def list_by_customer(self, customer_id: str, *, offset: int = 0, limit: int = 100) -> Sequence[Order]:
        stmt = (select(Order)
                .where(Order.customer_id == customer_id)
                .order_by(Order.created_at.desc())
                .offset(offset).limit(limit))
        return list(self.session.scalars(stmt).all())

    def add(self, order: Order) -> Order:
        self.session.add(order)
        return order

    def set_status(self, order_id: str, status: OrderStatus, *, charged_amount: float | None = None) -> Optional[Order]:
        o = self.session.get(Order, order_id)
        if not o:
            return None
        o.status = status
        if charged_amount is not None:
            o.charged_amount = charged_amount
        o.updated_at = datetime.utcnow()
        return o
