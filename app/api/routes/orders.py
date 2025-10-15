from fastapi import APIRouter
from fastapi import Depends
from starlette.requests import Request
from api.dependencies import get_order_service
from domain.schemas import CreateOrderRequest, OrderResponse
from services.order_service import OrderService

router = APIRouter(tags=["orders"])


@router.post("/orders", status_code=202)
def create_order(payload: CreateOrderRequest, request: Request,
                 svc: OrderService = Depends(get_order_service)):
    rid = getattr(request.state, "request_id", None)
    return svc.create_async(payload, request_id=rid)


@router.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: str, svc: OrderService = Depends(get_order_service)):
    return svc.get(order_id)


@router.post("/orders/{order_id}/cancel", status_code=202)
def cancel_order(order_id: str, request: Request,
                 svc: OrderService = Depends(get_order_service)):
    rid = getattr(request.state, "request_id", None)
    return svc.cancel_async(order_id, request_id=rid)
