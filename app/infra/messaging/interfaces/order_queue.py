from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Mapping, Optional


class OrderQueue(ABC):
    @abstractmethod
    def enqueue_create(self, *, order_id: str, customer_id: str, product_id: str,
                       headers: Optional[Mapping[str, str]] = None) -> None: ...

    @abstractmethod
    def enqueue_cancel(self, *, order_id: str,
                       headers: Optional[Mapping[str, str]] = None) -> None: ...
