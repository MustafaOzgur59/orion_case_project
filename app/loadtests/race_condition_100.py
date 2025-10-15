
import os, asyncio, httpx, sys, time
from collections import Counter

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")
PRODUCT_ID = os.getenv("PRODUCT_ID")
CUSTOMER_ID = os.getenv("CUSTOMER_ID")
CONCURRENCY = int(os.getenv("CONCURRENCY", "100"))

if not all([PRODUCT_ID, CUSTOMER_ID]):
    print("Set PRODUCT_ID and CUSTOMER_ID"); sys.exit(1)

async def post_order(client):
    r = await client.post("/orders", json={"customer_id": CUSTOMER_ID, "product_id": PRODUCT_ID}, timeout=30.0)
    try:
        data = r.json()
    except Exception:
        data = {}
    return r.status_code, data

async def get_order(client, oid):
    r = await client.get(f"/orders/{oid}", timeout=30.0)
    r.raise_for_status()
    return r.json()

async def main():
    print(f"Sending {CONCURRENCY} concurrent CreateOrderRequest requests... (expect exactly 1 success when stock=1)")
    async with httpx.AsyncClient(base_url=BASE_URL) as client:
        posts = await asyncio.gather(*[post_order(client) for _ in range(CONCURRENCY)], return_exceptions=True)
        oids = [p[1].get("order_id") for p in posts if not isinstance(p, Exception) and p[0]==202 and p[1].get("order_id")]
        print(f"Accepted {len(oids)} orders (PENDING). Polling results...")
        deadline = time.time()+60
        final = {}
        pending = set(oids)
        while pending and time.time() < deadline:
            res = await asyncio.gather(*[get_order(client, oid) for oid in list(pending)], return_exceptions=True)
            for oid, r in zip(list(pending), res):
                if isinstance(r, Exception): 
                    continue
                st = r.get("status")
                if st in ("COMPLETED", "FAILED", "CANCELLED"):
                    final[oid]=st
                    pending.discard(oid)
            await asyncio.sleep(0.5)

        counts = Counter(final.values())
        print("Final status counts:", dict(counts))
        passed = counts.get("COMPLETED", 0) == 1
        print("REQ-3.2.1 check =>", "PASS" if passed else "FAIL")
        sys.exit(0 if passed else 3)

if __name__ == "__main__":
    asyncio.run(main())
