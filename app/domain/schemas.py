from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

class CreateCustomerRequest(BaseModel):
    username: str = Field(min_length=3, max_length=128)


class CustomerResponse(BaseModel):
    customer_id: str
    username: str
    wallet_balance: float


class ProductResponse(BaseModel):
    product_id: str
    name: str
    description: str | None = None
    base_price: float
    current_price: float
    stock: int


OrderStatusType = Literal["PENDING", "COMPLETED", "FAILED", "CANCELLED"]


class CreateOrderRequest(BaseModel):
    customer_id: str
    product_id: str


class OrderResponse(BaseModel):
    order_id: str
    product_id: str
    customer_id: str
    status: OrderStatusType
    charged_amount: float | None = None
    created_at: datetime
    updated_at: datetime