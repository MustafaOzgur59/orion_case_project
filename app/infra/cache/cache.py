import os, redis

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
r = redis.Redis.from_url(REDIS_URL)


def _product_key(pid: str) -> str:
    return f"product:{pid}"


def cache_get_product_raw(pid: str) -> bytes | None:
    return r.get(_product_key(pid))  # returns bytes or None


def cache_set_product_raw(pid: str, raw_json_bytes: bytes, ttl: int = 30):
    r.setex(_product_key(pid), ttl, raw_json_bytes)


def cache_invalidate_product(pid: str):
    r.delete(_product_key(pid))


def order_mark_pending(order_id: str, ttl: int = 600):
    r.setex(f"order:pending:{order_id}", ttl, "1")


def order_clear_pending(order_id: str):
    r.delete(f"order:pending:{order_id}")


def order_is_pending(order_id: str) -> bool:
    return r.exists(f"order:pending:{order_id}") == 1
