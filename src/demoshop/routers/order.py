"""
Order API
"""
from typing import List, Annotated
from fastapi import APIRouter, Query, Path, status
from demoshop.deps import CacheDep, GetSessionIdDep, EnsureSessionDep
from demoshop.exceptions import ResourceNotFoundException, COMMON_RESPONSES
from demoshop.models.order import (
    OrderCreate, OrderRead, OrderCancel
)
from demoshop.models.params import QueryParams
from demoshop.crud import orders

router = APIRouter(
    prefix="/orders",
    tags=["orders"],
    dependencies=[EnsureSessionDep]
)

@router.post("",
    response_model=OrderRead,
    status_code=201,
    summary="Create a new order",
    description="Create a new order with the specified products and quantities",
    responses={
        401: COMMON_RESPONSES[401],
        404: {
            "description": "Invalid product ID",
            "content": {
                "application/json": {
                    "example": {"detail": "Invalid product id"}
                }
            }
        }
    }
)
async def create_order(
    order: OrderCreate,
    cache: CacheDep,
    session_id: GetSessionIdDep
):
    """
    Create a new order
    """
    try:
        db_order = orders.create_order(cache, session_id, order)
        db_order.items = orders.get_order_items(cache, session_id, db_order.order_id)
        return db_order
    except ValueError as exc:
        raise ResourceNotFoundException(status_code=404, detail="Invalid product id") from exc

@router.get("",
    response_model=List[OrderRead],
    summary="Get all orders",
    description="Retrieve all orders with optional filtering",
    responses={
        401: COMMON_RESPONSES[401]
    }
)
async def get_orders(
    cache: CacheDep,
    session_id: GetSessionIdDep,
    query_params: Annotated[QueryParams, Query()],
):
    """
    Get all orders
    """
    order_list = orders.get_orders(
        cache,
        session_id,
        query_params.limit,
        query_params.offset,
        query_params.order,
        order_by="order_id" if query_params.orderBy is None else query_params.orderBy
    )
    return order_list

# Declared BEFORE /{order_id}: FastAPI matches routes in definition order, so
# the reverse would capture "count" as an order_id and 422 on the int coercion.
@router.get("/count",
    summary="Get the number of orders",
    description="Return the total number of orders in the current session",
    status_code=status.HTTP_200_OK,
    responses={
        401: COMMON_RESPONSES[401]
    }
)
async def count_orders(
    cache: CacheDep,
    session_id: GetSessionIdDep,
):
    """
    Get the total number of orders
    """
    all_orders = orders.get_orders(
        cache,
        session_id,
        limit=10000,
        offset=0,
        order="asc",
        order_by="order_id"
    )
    return {"count": len(all_orders)}

@router.get("/{order_id}",
    response_model=OrderRead,
    summary="Get order by ID",
    description="Retrieve a specific order by its ID",
    responses={
        401: COMMON_RESPONSES[401],
        404: COMMON_RESPONSES[404]
    }
)
async def get_order(
    order_id: Annotated[int, Path(json_schema_extra={'example': 0})],
    cache: CacheDep,
    session_id: GetSessionIdDep
):
    """
    Get a specific order by its ID
    """
    order = orders.get_order(cache, session_id, order_id)
    if not order:
        raise ResourceNotFoundException(status_code=404, detail="Order not found")
    order.items = orders.get_order_items(cache, session_id, order_id)
    return order

@router.delete("/{order_id}",
    summary="Cancel order",
    description="Cancel an existing order",
    response_model=OrderCancel,
    responses={
        401: COMMON_RESPONSES[401],
        404: COMMON_RESPONSES[404]
    }
)
async def cancel_order(
    order_id: Annotated[int, Path(json_schema_extra={'example': 0})],
    cache: CacheDep,
    session_id: GetSessionIdDep
):
    """
    Cancel an existing order
    """
    try:
        orders.cancel_order(cache, session_id, order_id)
    except ValueError as exc:
        raise ResourceNotFoundException(status_code=404, detail="Order not found") from exc
    return OrderCancel(message="Order cancelled successfully")
