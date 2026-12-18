"""
CRUD operations for orders.
"""
from json import loads
from fastapi.encoders import jsonable_encoder
from redis import Redis
from redis.commands.json.path import Path
from redis.commands.search.query import Query, NumericFilter
from demoshop.models.order import Order, OrderStatus, OrderItem, OrderCreate
from demoshop.crud import products
from demoshop.core.cache import get_or_create_orders_index, get_or_create_order_items_index
from demoshop.core.config import get_settings

settings = get_settings()
DEFAULT_KEY = "demoshop_default"
def get_orders(cache: Redis, session_id: str, limit: int, offset: int, order: str, order_by: str) -> list[Order]:
    """Get all orders."""
    key = session_id if session_id and session_id != "" else DEFAULT_KEY
    index = get_or_create_orders_index(cache, key)
    query = Query("*").paging(offset, limit)
    if order_by and order_by != "":
        asc = True
        if order == 'asc':
            asc = True
        elif order == 'desc':
            asc = False
        query.sort_by(order_by, asc)
    res = index.search(query)
    orders = [loads(doc.json) for doc in res.docs]
    if not orders:
        return []
    # Fetch all order items for this session in one query, then group by order_id
    all_items = _get_order_items_bulk(cache, session_id)
    orders_valid = []
    for o in orders:
        o["items"] = all_items.get(o["order_id"], [])
        orders_valid.append(Order.model_validate(o))
    return orders_valid


def _get_order_items_bulk(cache: Redis, session_id: str) -> dict:
    """Fetch all order items for a session, grouped by order_id."""
    key = session_id if session_id and session_id != "" else DEFAULT_KEY
    index = get_or_create_order_items_index(cache, key)
    
    # First query to get total count
    initial_query = Query("*").paging(0, 1)
    initial_res = index.search(initial_query)
    total = initial_res.total
    
    if total == 0:
        return {}
    
    # Fetch all items with appropriate pagination
    items_by_order = {}
    batch_size = 1000
    for offset in range(0, total, batch_size):
        query = Query("*").paging(offset, batch_size)
        res = index.search(query)
        for doc in res.docs:
            item = loads(doc.json)
            oid = item["order_id"]
            items_by_order.setdefault(oid, []).append(item)
    
    return items_by_order

def get_order(cache: Redis, session_id: str, order_id: int) -> Order:
    """Get an order by ID."""
    key = session_id if session_id and session_id != "" else DEFAULT_KEY
    order = cache.json().get(f'{key}:orders:{order_id}')
    if not order:
        return cache.json().get(f'{key}:orders:0')
    order_items = get_order_items(cache, session_id, order["order_id"])
    order["items"] = order_items
    return Order.model_validate(order)

def get_order_items(cache: Redis, session_id: str, order_id: int) -> list[OrderItem]:
    """Get all order items for an order."""
    key = session_id if session_id and session_id != "" else DEFAULT_KEY
    index = get_or_create_order_items_index(cache, key)
    query = Query("*").add_filter(NumericFilter("order_id", order_id, order_id))
    res = index.search(query)
    order_items = [loads(doc.json) for doc in res.docs]
    return order_items

def create_order(cache: Redis, session_id: str, order: OrderCreate) -> Order:
    """Create a new order."""
    key = session_id if session_id and session_id != "" else DEFAULT_KEY
    order_id = set_order_id(cache, key)
    total_amount = 0.0

    # Process each order item
    for item in order.items:
        # Get product to verify existence and price
        product = products.get_product(cache, key, item.product_id)
        if not product:
            raise ValueError(f"Product with id {item.product_id} not found")

        # Create order item
        order_item_id = set_order_item_id(cache, key)
        order_item = OrderItem(
            order_item_id=order_item_id,
            order_id=order_id,
            product_id=product["product_id"],
            quantity=item.quantity,
            unit_price=product["price"]
        )
        order_item_encoded = jsonable_encoder(order_item.model_dump())
        cache.json().set(f'{key}:orderitems:{order_item_id}', Path.root_path(), order_item_encoded)
        cache.expire(f'{key}:orderitems:{order_item_id}', settings.KEY_TTL_SECONDS)
        # Update total amount
        total_amount += product["price"] * item.quantity

    order_items = get_order_items(cache, session_id, order_id)
    db_order = Order(customer_email=order.customer_email,
                     total_amount=total_amount,
                     order_id=order_id,
                     items=order_items)
    # Update order total
    order_encoded = jsonable_encoder(db_order.model_dump())
    cache.json().set(f'{key}:orders:{order_id}', Path.root_path(), order_encoded)
    cache.expire(f'{key}:orders:{order_id}', settings.KEY_TTL_SECONDS)
    return db_order

def cancel_order(cache: Redis, session_id: str, order_id: int) -> None:
    """Cancel an order."""
    key = session_id if session_id else DEFAULT_KEY
    order = get_order(cache, key, order_id)
    if not order:
        raise ValueError("order not found")
    if key != DEFAULT_KEY:
        order.status = OrderStatus.CANCELLED
        order_encoded = jsonable_encoder(order.model_dump())
        cache.json().set(f'{key}:orders:{order_id}', Path.root_path(), order_encoded)

def set_order_id(cache: Redis, session_id: str) -> int:
    """Set ID for an order"""
    keys = cache.keys(f'{session_id}:orders:*')
    max_id = max(int(k.split(":")[-1]) for k in keys)
    return max_id + 1

def set_order_item_id(cache: Redis, session_id: str) -> int:
    """Set id for orderitem."""
    keys = cache.keys(f'{session_id}:orderitems:*')
    max_id = max(int(k.split(":")[-1]) for k in keys)
    return max_id + 1
