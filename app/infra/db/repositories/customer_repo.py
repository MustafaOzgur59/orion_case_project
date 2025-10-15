from __future__ import annotations
from typing import Optional, Sequence
from sqlalchemy import select
from sqlalchemy.orm import Session
from domain.models import Customer
from infra.db.interfaces.customer_repo import CustomerRepo


class SqlAlchemyCustomerRepo(CustomerRepo):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, customer_id: str) -> Optional[Customer]:
        return self.session.get(Customer, customer_id)

    def get_by_username(self, username: str) -> Optional[Customer]:
        return self.session.scalar(select(Customer).where(Customer.username == username))

    def list(self, *, offset: int = 0, limit: int = 100) -> Sequence[Customer]:
        return list(self.session.scalars(select(Customer).offset(offset).limit(limit)).all())

    def add(self, customer: Customer) -> Customer:
        self.session.add(customer)
        return customer
