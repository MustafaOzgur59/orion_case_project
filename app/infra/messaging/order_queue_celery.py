from __future__ import annotations
from typing import Mapping, Optional
from infra.messaging.interfaces.order_queue import OrderQueue
from workers.tasks import process_order_task, process_cancel_task


class CeleryOrderQueue(OrderQueue):
    def enqueue_create(self, *, order_id: str, customer_id: str, product_id: str,
                       headers: Optional[Mapping[str, str]] = None) -> None:
        process_order_task.apply_async(
            kwargs={"order_id": order_id, "customer_id": customer_id, "product_id": product_id},
            headers=headers,
        )

    def enqueue_cancel(self, *, order_id: str,
                       headers: Optional[Mapping[str, str]] = None) -> None:
        process_cancel_task.apply_async(args=[order_id], headers=headers)
