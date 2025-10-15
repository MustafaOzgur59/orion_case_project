import logging
import os
import random
from datetime import datetime
from prometheus_client import start_http_server
from sqlalchemy import select, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session
from infra.cache.cache import cache_invalidate_product
from infra.messaging.celery_app import celery_app
from infra.db.database import SessionLocal
from domain.models import Product, Order, OrderStatus
from utils import compute_current_price
from infra.cache.cache import order_clear_pending
from celery.signals import worker_ready

logger = logging.getLogger(__name__)


@worker_ready.connect
def _start_worker_metrics(sender=None, **kwargs):
    port = os.getenv("WORKER_METRICS_PORT")
    if port:
        try:
            start_http_server(int(port), addr="0.0.0.0")
            logger.info(f"[metrics] worker metrics on 0.0.0.0:{port}")
        except OSError as e:
            logger.error(f"[metrics] could not start metrics server: {e}")


def _is_retryable_db_error(exc: Exception) -> bool:
    if isinstance(exc, OperationalError) and getattr(exc, "orig", None):
        code = getattr(exc.orig, "args", [None])[0]
        return code in (1213, 1205, 3572)
    return False


@celery_app.task(name="process_order_task", bind=True, max_retries=5, acks_late=True)
def process_order_task(self, order_id: str, customer_id: str, product_id: str):
    db: Session = SessionLocal()
    try:
        with db.begin():
            # 1) consume stock first
            res = db.execute(text("""
                UPDATE products
                SET stock = stock - 1, updated_at = UTC_TIMESTAMP()
                WHERE id = :pid AND stock > 0
            """), {"pid": product_id})
            if res.rowcount != 1:
                # Record failed order at the end
                db.execute(text("""
                    INSERT INTO orders (id, customer_id, product_id, status, created_at, updated_at)
                    VALUES (:oid, :cid, :pid, 'FAILED', UTC_TIMESTAMP(), UTC_TIMESTAMP())
                    ON DUPLICATE KEY UPDATE status=VALUES(status), updated_at=VALUES(updated_at)
                """), {"oid": order_id, "cid": customer_id, "pid": product_id})
                return

            # 2) read product to compute price
            p = db.execute(select(Product).where(Product.id == product_id)).scalar_one()
            price = compute_current_price(float(p.base_price), p.stock, p.initial_stock)

            # 3) debit wallet
            debit = db.execute(text("""
                UPDATE customers
                SET wallet_balance = wallet_balance - :amt
                WHERE id = :cid AND wallet_balance >= :amt
            """), {"cid": customer_id, "amt": price})
            if debit.rowcount != 1:
                # refund stock
                db.execute(text("""
                    UPDATE products SET stock = stock + 1, updated_at = UTC_TIMESTAMP()
                    WHERE id = :pid
                """), {"pid": product_id})
                db.execute(text("""
                    INSERT INTO orders (id, customer_id, product_id, status, created_at, updated_at)
                    VALUES (:oid, :cid, :pid, 'FAILED', UTC_TIMESTAMP(), UTC_TIMESTAMP())
                    ON DUPLICATE KEY UPDATE status=VALUES(status), updated_at=VALUES(updated_at)
                """), {"oid": order_id, "cid": customer_id, "pid": product_id})
                return

            # 4) write the final order
            db.execute(text("""
                INSERT INTO orders (id, customer_id, product_id, status, charged_amount, created_at, updated_at)
                VALUES (:oid, :cid, :pid, 'COMPLETED', :amt, UTC_TIMESTAMP(), UTC_TIMESTAMP())
                ON DUPLICATE KEY UPDATE status=VALUES(status), charged_amount=VALUES(charged_amount), updated_at=VALUES(updated_at)
            """), {"oid": order_id, "cid": customer_id, "pid": product_id, "amt": price})

    except OperationalError as e:
        msg = str(getattr(e, "orig", e)).lower()
        code = getattr(getattr(e, "orig", None), "args", [None])[0]
        if code in (1213, 1205, 3572) or "deadlock" in msg or "lock wait timeout" in msg:
            raise self.retry(exc=e, countdown=random.uniform(0.05, 0.15))
        raise
    finally:
        db.close()


@celery_app.task(name="process_cancel_task", bind=True, max_retries=5, acks_late=True)
def process_cancel_task(self, order_id: str):
    rid = (getattr(self.request, "headers", {}) or {}).get("X-Request-ID")
    logger.info("process_cancel_task start", extra={"request_id": rid, "order_id": order_id})
    db: Session = SessionLocal()
    try:
        with db.begin():
            o = db.get(Order, order_id)
            if not o or o.status != OrderStatus.COMPLETED:
                return

            # Lock product quickly; if unavailable, retry
            try:
                p = db.execute(
                    select(Product)
                    .where(Product.id == o.product_id)
                    .with_for_update(nowait=True)
                ).scalar_one_or_none()
            except OperationalError as e:
                if _is_retryable_db_error(e) or "could not be acquired" in str(e).lower():
                    delay = random.uniform(0.02, 0.15)
                    raise self.retry(exc=e, countdown=delay)
                raise
            if not p:
                # product missing; mark as FAILED
                o.status = OrderStatus.FAILED
                o.updated_at = datetime.utcnow()
                return

            amt = float(o.charged_amount or 0.0)

            res = db.execute(
                text(
                    "UPDATE customers "
                    "SET wallet_balance = wallet_balance + :amt "
                    "WHERE id = :cid"
                ),
                {"amt": amt, "cid": o.customer_id},
            )
            if res.rowcount != 1:
                # missing customer mark failed
                o.status = OrderStatus.FAILED
                o.updated_at = datetime.utcnow()
                return

            p.stock += 1
            o.status = OrderStatus.CANCELLED
            o.updated_at = datetime.utcnow()

        cache_invalidate_product(p.id)
    except OperationalError as e:
        if _is_retryable_db_error(e):
            delay = random.uniform(0.02, 0.15)
            raise self.retry(exc=e, countdown=delay)
        raise
    finally:
        # clear "pending" flag whether success or terminal failure
        try:
            order_clear_pending(order_id)
        except Exception:
            pass
        db.close()
        logger.info("process_cancel_task done", extra={"request_id": rid, "order_id": order_id})
