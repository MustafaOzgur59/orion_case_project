from __future__ import annotations
from sqlalchemy.orm import Session
from fastapi import HTTPException
from domain.schemas import CreateCustomerRequest, CustomerResponse
from domain.models import Customer
from infra.db.interfaces.customer_repo import CustomerRepo


class CustomerService:
    def __init__(self, db: Session, customers: CustomerRepo) -> None:
        self.db = db
        self.customers = customers

    def create(self, payload: CreateCustomerRequest) -> CustomerResponse:
        if self.customers.get_by_username(payload.username):
            raise HTTPException(status_code=409, detail="username already exists")
        c = Customer(username=payload.username, wallet_balance=5000.0)
        self.customers.add(c)
        self.db.commit()
        self.db.refresh(c)
        return CustomerResponse(customer_id=c.id, username=c.username, wallet_balance=float(c.wallet_balance))
