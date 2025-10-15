from fastapi import APIRouter
from fastapi import Depends

from api.dependencies import get_product_service
from domain.schemas import ProductResponse
from services.product_service import ProductService

router = APIRouter(tags=["products"])

@router.get("/products", response_model=list[ProductResponse])
def list_products(
    svc: ProductService = Depends(get_product_service),
):
    return svc.list()

@router.get("/products/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: str,
    svc: ProductService = Depends(get_product_service),
):
    return svc.get(product_id)