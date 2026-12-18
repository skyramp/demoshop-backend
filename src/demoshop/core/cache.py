"""
Redis support for Caching
"""
import logging
from redis import Redis, ResponseError, ConnectionPool
from redis.commands.search.field import TextField, NumericField
from redis.commands.search.index_definition import IndexDefinition, IndexType
from demoshop.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

COLLECTIONS = ["products", "reviews", "orders", "orderitems"]

def create_pool():
    """Create redis connection pool"""
    return ConnectionPool(
        host=settings.REDIS_HOST,
        port=settings.REDIS_PORT,
        decode_responses=True,
    )

def init_data(cache: Redis, session_id: str):
    """init data"""
    default_data = "demoshop_default"

    with cache.pipeline() as pipe:
        for key in cache.scan_iter(match=f'{default_data}:*:*', count=1000):
            new_key = str.replace(key, default_data, session_id, 1)
            pipe.copy(key, new_key, replace=True)
            pipe.expire(new_key, settings.KEY_TTL_SECONDS)
        pipe.execute()

def get_or_create_products_index(cache: Redis, key):
    """Get or create product index"""
    index = cache.ft(f"idx:{key}:products")
    try:
        index.info()
        return index
    except ResponseError:
        logger.debug("index doesn't exist, creating")

    definition=IndexDefinition(prefix=[f"{key}:products:"], index_type=IndexType.JSON)
    index.create_index((
        NumericField("$.product_id", sortable=True, as_name='product_id'),
        TextField("$.name", sortable=True, as_name='name'),
        TextField("$.description", sortable=True, as_name='description'),
        NumericField("$.price", sortable=True, as_name='price'),
        TextField("$.image_url", sortable=True, as_name='image_url'),
        TextField("$.category", sortable=True, as_name='category'),
        TextField("$.created_at", sortable=True, as_name='created_at'),
        TextField("$.updated_at", sortable=True, as_name='updated_at'),
        ),
        definition=definition,
    )
    return index

def get_or_create_orders_index(cache: Redis, key):
    """Get or create orders index"""
    index = cache.ft(f"idx:{key}:orders")
    try:
        index.info()
        return index
    except ResponseError:
        logger.debug("index doesn't exist, creating")

    definition=IndexDefinition(prefix=[f"{key}:orders:"], index_type=IndexType.JSON)
    index.create_index((
        NumericField("$.order_id", sortable=True, as_name='order_id'),
        TextField("$.customer_email", sortable=True, as_name='customer_email'),
        TextField("$.status", sortable=True, as_name='status'),
        NumericField("$.total_amount", sortable=True, as_name='total_amount'),
        TextField("$.created_at", sortable=True, as_name='created_at'),
        TextField("$.updated_at", sortable=True, as_name='updated_at'),
        ),
        definition=definition,
    )
    return index

def get_or_create_order_items_index(cache: Redis, key):
    """Get or create orderitems index"""
    index = cache.ft(f"idx:{key}:orderitems")
    try:
        index.info()
        return index
    except ResponseError:
        logger.debug("index doesn't exist, creating")

    definition=IndexDefinition(prefix=[f"{key}:orderitems:"], index_type=IndexType.JSON)
    index.create_index((
        NumericField("$.order_id", as_name='order_id'),
        ),
        definition=definition,
    )
    return index

def get_or_create_reviews_index(cache: Redis, key):
    """Get or create reviews index"""
    index = cache.ft(f"idx:{key}:reviews")
    try:
        index.info()
        return index
    except ResponseError:
        logger.debug("index doesn't exist, creating")

    definition=IndexDefinition(prefix=[f"{key}:reviews:"], index_type=IndexType.JSON)
    index.create_index((
        NumericField("$.product_id", sortable=True, as_name='product_id'),
        NumericField("$.review_id", sortable=True, as_name='review_id'),
        NumericField("$.rating", sortable=True, as_name='rating'),
        TextField("$.comment", sortable=True, as_name='comment'),
        TextField("$.created_at", sortable=True, as_name='created_at'),
        TextField("$.updated_at", sortable=True, as_name='updated_at'),
        ),
        definition=definition,
    )
    return index

def init_indexes(cache: Redis, session_id: str):
    """init indexes"""
    get_or_create_products_index(cache, session_id)
    get_or_create_orders_index(cache, session_id)
    get_or_create_order_items_index(cache, session_id)
    get_or_create_reviews_index(cache, session_id)

pool = create_pool()
