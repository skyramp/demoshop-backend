"""Router for Review API Endpoints"""
from typing import List, Annotated
from fastapi import APIRouter, Query, status, Path
from demoshop.deps import CacheDep, GetSessionIdDep, EnsureSessionDep
from demoshop.models.review import (
    ReviewResponse, ReviewCreate
)
from demoshop.models import QueryParams
from demoshop.crud import reviews
from demoshop.exceptions import ResourceNotFoundException, COMMON_RESPONSES

router = APIRouter(
    prefix="/reviews",
    dependencies=[EnsureSessionDep]
)

@router.get("",
    response_model=List[ReviewResponse],
    summary="Get all reviews for selected product",
    description="Get all reviews for selected product",
    responses={
        401: COMMON_RESPONSES[401],
        404: COMMON_RESPONSES[404]
    }
)
async def get_reviews(
    product_id: Annotated[int, Path(json_schema_extra={'example': 0})],
    cache: CacheDep,
    session_id: GetSessionIdDep, query_params: Annotated[QueryParams, Query()]
    ):
    """
    Get all reviews
    """
    try:
        reviews_list = reviews.get_reviews(
            product_id,
            cache,
            session_id,
            query_params.limit,
            query_params.offset,
            query_params.order,
            order_by="review_id" if query_params.orderBy is None else query_params.orderBy
        )
    except ValueError as exc:
        raise ResourceNotFoundException(status_code=404, detail="Product not found") from exc
    return reviews_list

@router.get("/summary",
            summary="Get a rating summary for the selected product",
            description="Return the review count and average rating for a product",
            status_code=status.HTTP_200_OK)
async def get_review_summary(
    product_id: Annotated[int, Path(json_schema_extra={'example': 1})],
    cache: CacheDep,
    session_id: GetSessionIdDep
    ):
    """
    Get the review count and average rating for a product.

    averageRating is None when the product has no reviews -- callers should not
    have to distinguish "no reviews" from "an average of zero".
    """
    try:
        reviews_list = reviews.get_reviews(
            product_id,
            cache,
            session_id,
            limit=10000,
            offset=0,
            order="asc",
            order_by="review_id"
        )
    except ValueError as exc:
        raise ResourceNotFoundException(status_code=404, detail="Product not found") from exc
    ratings = [r["rating"] for r in reviews_list]
    return {
        "productId": product_id,
        "count": len(ratings),
        "averageRating": round(sum(ratings) / len(ratings), 2) if ratings else None,
    }

@router.post("",
    response_model=ReviewResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a review",
    description="Create a review for a product",
    responses={
        401: COMMON_RESPONSES[401],
        404: COMMON_RESPONSES[404]
    }
)
async def create_review(review: ReviewCreate, cache: CacheDep, session_id: GetSessionIdDep,
                        product_id: Annotated[int, Path(json_schema_extra={'example': 0})]):
    """
    Create a review
    """
    try:
        db_review = reviews.create_review(review, cache, session_id, product_id)
    except ValueError as exc:
        raise ResourceNotFoundException(status_code=404, detail="Product not found") from exc
    return db_review
