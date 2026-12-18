"""Core package: settings and Redis helpers."""
from demoshop.core.config import get_settings
from demoshop.core.cache import (
    pool, init_data, init_indexes,
    get_or_create_products_index,
    get_or_create_order_items_index,
    get_or_create_orders_index,
    get_or_create_reviews_index
)
__all__ = ['get_settings',
           'pool',
           'init_data',
           'init_indexes',
           'get_or_create_products_index',
           'get_or_create_orders_index',
           'get_or_create_order_items_index',
           'get_or_create_reviews_index'
           ]
