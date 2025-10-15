from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional, Sequence
from domain.models import Order, OrderStatus


class OrderRepo(ABC):
    @abstractmethod
    def get(self, order_id: str) -> Optional[Order]: ...

    @abstractmethod
    def list_by_customer(self, customer_id: str, *, offset: int = 0, limit: int = 100) -> Sequence[Order]: ...

    @abstractmethod
    def add(self, order: Order) -> Order: ...

    @abstractmethod
    def set_status(self, order_id: str, status: OrderStatus, *, charged_amount: float | None = None) -> Optional[
        Order]: ...
