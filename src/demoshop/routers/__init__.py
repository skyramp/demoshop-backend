"""
Router package initialization.
Import all routers here to make them available from the routers package.
"""
from demoshop.routers.product import router as products_router
from demoshop.routers.order import router as orders_router
from demoshop.routers.review import router as reviews_router
from demoshop.routers.reset import router as reset_router

__all__ = ['products_router', 'orders_router', 'reviews_router', 'reset_router']
