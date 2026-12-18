"""
Main FastAPI application module.
Handles application initialization, middleware setup, and route configuration.
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.datastructures import MutableHeaders
from demoshop.core.config import get_settings
from demoshop.routers.product import router as products_router
from demoshop.routers.order import router as orders_router
from demoshop.routers.review import router as reviews_router
from demoshop.routers.reset import router as reset_router
from demoshop.exceptions import custom_request_validation_exception_handler
from demoshop.exceptions import resource_not_found_exception_handler
from demoshop.exceptions import ResourceNotFoundException

settings = get_settings()

# Initialize FastAPI app
app = FastAPI(
    title="Demo Shop API",
    version="1.0.0",
    description="""The Skyramp Demo Shop mimics a very simple e-commerce setup where \
            users can create, update, and manage a catalog of products and handle orders.""",
    servers=[
        {
            "url": f"http://{settings.API_HOST}:{settings.API_PORT}",
            "description": "Demoshop server"
        },
    ],
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/openapi.json"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SessionHeaderMiddleware(BaseHTTPMiddleware):
    """Accept the session ID as an X-Session-Id header by copying it into the
    Authorization header as a Bearer value."""
    async def dispatch(self, request: Request, call_next):
        session_id = request.headers.get("x-session-id")

        if session_id:
            # request.headers is immutable, so we create a MutableHeaders
            new_headers = MutableHeaders(request._headers)
            new_headers["Authorization"] = f"Bearer {session_id}"
            request._headers = new_headers
            request.scope.update(headers=request.headers.raw)

        response = await call_next(request)
        return response

app.add_middleware(SessionHeaderMiddleware)
app.add_exception_handler(RequestValidationError, custom_request_validation_exception_handler)
app.add_exception_handler(ResourceNotFoundException, resource_not_found_exception_handler)

# API version prefix
api_prefix = f"/api/{settings.API_VERSION}"

# Include routers
products_router.include_router(
    reviews_router,
    prefix="/{product_id}",
)

app.include_router(
    products_router,
    prefix=api_prefix,
)

app.include_router(
    orders_router,
    prefix=api_prefix,
)

app.include_router(
    reset_router,
    prefix=api_prefix,
)

# Root endpoint
@app.get("/",
         summary="Root endpoint",
         description="Returns basic API information",
         tags=["status"])
async def root():
    """
    Root endpoint returning basic API information.
    
    Returns:
        dict: API metadata including version
    """
    return {
        "message": "Demo Shop API",
        "version": settings.API_VERSION,
        "api-docs": "/api/docs"
    }

# Health check endpoint
@app.get("/health",
         summary="Health check",
         description="Returns the health status of the API",
         tags=["status"])
async def health_check():
    """
    Health check endpoint for monitoring API status.
    
    Returns:
        dict: Health status information
    """
    return {
        "status": "healthy",
        "version": settings.API_VERSION
    }

# Run the application
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.API_HOST, port=settings.API_PORT)
