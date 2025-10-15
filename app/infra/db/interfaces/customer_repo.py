from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional, Sequence
from domain.models import Customer


class CustomerRepo(ABC):

    @abstractmethod
    def get(self, customer_id: str) -> Optional[Customer]: ...

    @abstractmethod
    def get_by_username(self, username: str) -> Optional[Customer]: ...

    @abstractmethod
    def list(self, *, offset: int = 0, limit: int = 100) -> Sequence[Customer]: ...

    @abstractmethod
    def add(self, customer: Customer) -> Customer: ...
