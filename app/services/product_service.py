from __future__ import annotations
import orjson
from sqlalchemy.orm import Session
from fastapi import HTTPException
from domain.schemas import ProductResponse
from infra.db.interfaces.product_repo import ProductRepo
from infra.cache.cache import cache_get_product_raw, cache_set_product_raw
from utils import compute_current_price

class ProductService:
    def __init__(self, db: Session, products: ProductRepo) -> None:
        self.db = db
        self.products = products

    def list(self) -> list[ProductResponse]:
        result: list[ProductResponse] = []
        for p in self.products.list(offset=0, limit=1000):
            result.append(ProductResponse(
                product_id=p.id,
                name=p.name,
                description=p.description,
                base_price=float(p.base_price),
                current_price=compute_current_price(float(p.base_price), p.stock, p.initial_stock),
                stock=p.stock,
            ))
        return result

    def get(self, product_id: str) -> ProductResponse:
        raw = cache_get_product_raw(product_id)
        if raw:
            data = orjson.loads(raw)
            return ProductResponse(**data)

        p = self.products.get(product_id)
        if not p:
            raise HTTPException(status_code=404, detail="product not found")

        model = ProductResponse(
            product_id=p.id,
            name=p.name,
            description=p.description,
            base_price=float(p.base_price),
            current_price=compute_current_price(float(p.base_price), p.stock, p.initial_stock),
            stock=p.stock,
        )
        cache_set_product_raw(product_id, orjson.dumps(model.model_dump(mode="json")), ttl=30)
        return model
