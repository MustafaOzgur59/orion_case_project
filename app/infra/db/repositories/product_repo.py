from __future__ import annotations
from typing import Optional, Sequence
from sqlalchemy import select
from sqlalchemy.orm import Session
from domain.models import Product
from infra.db.interfaces.product_repo import ProductRepo


class SqlAlchemyProductRepo(ProductRepo):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, product_id: str) -> Optional[Product]:
        return self.session.get(Product, product_id)

    def list(self, *, offset: int = 0, limit: int = 100) -> Sequence[Product]:
        return list(self.session.scalars(select(Product).offset(offset).limit(limit)).all())

    def add(self, product: Product) -> Product:
        self.session.add(product)
        return product
