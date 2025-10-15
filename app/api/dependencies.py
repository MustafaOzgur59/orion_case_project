from collections.abc import Generator
from fastapi import Depends
from sqlalchemy.orm import Session
from infra.db.database import SessionLocal
from infra.db.repositories.customer_repo import SqlAlchemyCustomerRepo
from infra.db.repositories.product_repo import SqlAlchemyProductRepo
from infra.db.repositories.order_repo import SqlAlchemyOrderRepo
from infra.messaging.order_queue_celery import CeleryOrderQueue
from services.customer_service import CustomerService
from services.product_service import ProductService
from services.order_service import OrderService


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_customer_service(db: Session = Depends(get_db)) -> CustomerService:
    return CustomerService(db, SqlAlchemyCustomerRepo(db))


def get_product_service(db: Session = Depends(get_db)) -> ProductService:
    return ProductService(db, SqlAlchemyProductRepo(db))


def get_order_service(db: Session = Depends(get_db)) -> OrderService:
    return OrderService(db, SqlAlchemyOrderRepo(db), CeleryOrderQueue())
