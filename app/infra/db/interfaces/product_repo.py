from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional, Sequence
from domain.models import Product


class ProductRepo(ABC):
    @abstractmethod
    def get(self, product_id: str) -> Optional[Product]: ...

    @abstractmethod
    def list(self, *, offset: int = 0, limit: int = 100) -> Sequence[Product]: ...

    @abstractmethod
    def add(self, product: Product) -> Product: ...
