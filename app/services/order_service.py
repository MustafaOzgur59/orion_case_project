from __future__ import annotations
import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException
from domain.schemas import CreateOrderRequest, OrderResponse
from infra.db.interfaces.order_repo import OrderRepo
from infra.cache.cache import order_is_pending, order_mark_pending
from infra.messaging.interfaces.order_queue import OrderQueue

class OrderService:
    def __init__(self, db: Session, orders: OrderRepo, queue: OrderQueue) -> None:
        self.db = db
        self.orders = orders
        self.queue = queue

    def create_async(self, payload: CreateOrderRequest, *, request_id: Optional[str] = None) -> dict:
        order_id = str(uuid.uuid4())

        headers = {"X-Request-ID": request_id} if request_id else None
        self.queue.enqueue_create(
            order_id=order_id,
            customer_id=payload.customer_id,
            product_id=payload.product_id,
            headers=headers,
        )
        return {"order_id": order_id, "status": "PENDING"}

    def get(self, order_id: str) -> OrderResponse:
        o = self.orders.get(order_id)
        if o:
            return OrderResponse(
                order_id=o.id,
                product_id=o.product_id,
                customer_id=o.customer_id,
                status=o.status.value,
                charged_amount=float(o.charged_amount) if o.charged_amount is not None else None,
                created_at=o.created_at,
                updated_at=o.updated_at,
            )
        if order_is_pending(order_id):
            now = datetime.utcnow()
            return OrderResponse(
                order_id=order_id, product_id="", customer_id="",
                status="PENDING", charged_amount=None,
                created_at=now, updated_at=now
            )
        raise HTTPException(status_code=404, detail="order not found")

    def cancel_async(self, order_id: str, *, request_id: Optional[str] = None) -> dict:
        if not self.orders.get(order_id):
            raise HTTPException(status_code=404, detail="order not found")
        headers = {"X-Request-ID": request_id} if request_id else None
        self.queue.enqueue_cancel(order_id=order_id, headers=headers)
        return {"message": f"Cancellation request for order {order_id} accepted."}
