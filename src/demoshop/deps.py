"""
Dependencies
"""
import logging
from typing import Annotated, Optional
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from redis import Redis
from demoshop.core.cache import pool, init_data, init_indexes
logger = logging.getLogger(__name__)
def get_cache():
    """Re-use connection pool"""
    return Redis(connection_pool=pool)

CacheDep = Annotated[Redis, Depends(get_cache)]

http_bearer = HTTPBearer(
    scheme_name="Authorize using Bearer Token",
    description="""Provide a session_id in the box below.
        Each session gets its own copy of the seed data.
        """,
)

def get_session_id(bearer_token: Annotated[HTTPAuthorizationCredentials, Depends(http_bearer)]):
    """Get session ID"""
    if bearer_token and bearer_token.credentials != "":
        logger.debug("using bearer token: %s", bearer_token.credentials)
        return bearer_token.credentials
    return None

GetSessionIdDep = Annotated[Optional[str], Depends(get_session_id)]

def ensure_session_data(
    cache: Redis = Depends(get_cache),
    session_id: str = Depends(get_session_id)
):
    """Ensure data and indexes are initialized for the session (ip)."""
    if not session_id:
        return  # No session/ip, skip
    # Check one key from each collection to confirm full initialization
    with cache.pipeline() as pipe:
        pipe.exists(f"{session_id}:products:1")
        pipe.exists(f"{session_id}:orders:1")
        results = pipe.execute()
    if all(results):
        return
    init_data(cache, session_id)
    init_indexes(cache, session_id)

EnsureSessionDep = Depends(ensure_session_data)
