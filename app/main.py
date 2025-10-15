from fastapi import FastAPI
from fastapi.responses import ORJSONResponse
from fastapi.routing import APIRoute
from prometheus_fastapi_instrumentator import Instrumentator
from sqlalchemy import select, func
from api.correlation import CorrelationIdMiddleware
from api.routes.customers import router as customers_router
from api.routes.orders import router as orders_router
from api.routes.products import router as products_router
from domain.models import Product
from infra.db.database import SessionLocal, engine, Base

app = FastAPI(title="Mini Shop", default_response_class=ORJSONResponse)
app.include_router(products_router)
app.include_router(orders_router)
app.include_router(customers_router)

app.add_middleware(CorrelationIdMiddleware)

instrumentator = Instrumentator()
instrumentator.instrument(app)
instrumentator.expose(app, endpoint="/metrics", include_in_schema=False)


@app.on_event("startup")
def _dump_routes_from_worker():
    print("\n=== ROUTES (worker) ===")
    for r in app.router.routes:
        if isinstance(r, APIRoute):
            print(f"{','.join(sorted(r.methods)):<12} {r.path}")
    print("=======================\n")


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # seed products if empty
        count = db.scalar(select(func.count()).select_from(Product))
        if not count:
            seed = [
                Product(
                    id="11111111-1111-1111-1111-111111111111",
                    name="Limited Edition Sneaker",
                    description="A very rare sneaker.",
                    base_price=1500.00,
                    initial_stock=100,
                    stock=100,
                ),
                Product(
                    id="22222222-2222-2222-2222-222222222222",
                    name="Pro Headphones",
                    description="Studio quality.",
                    base_price=900.00,
                    initial_stock=1000,
                    stock=1000,
                ),
                Product(
                    id="33333333-3333-3333-3333-333333333333",
                    name="Gaming Keyboard",
                    description="RGB mechanical keyboard.",
                    base_price=120.00,
                    initial_stock=5000,
                    stock=5000,
                ),
            ]
            db.add_all(seed)
            db.commit()
    finally:
        db.close()


# ---------- health ----------
@app.get("/")
def home():
    return {"message": "Mini Shop API is up"}


@app.get("/healthz")
def healthz():
    return {"status": "ok"}



