from fastapi import APIRouter
from fastapi import Depends
from api.dependencies import get_customer_service
from domain.schemas import CustomerResponse, CreateCustomerRequest
from services.customer_service import CustomerService

router = APIRouter(prefix="/customers", tags=["customers"])


@router.post("", response_model=CustomerResponse, status_code=201)
def create_customer(
        payload: CreateCustomerRequest,
        svc: CustomerService = Depends(get_customer_service),
):
    return svc.create(payload)
