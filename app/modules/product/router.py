from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.infra.database import get_session
from app.modules.product.schemas import PageResponse, ProductResponse
from app.modules.product.service import ProductService

router = APIRouter(prefix="/api/v1/products", tags=["产品管理相关接口"])


# 获取ProductService, 依赖注入
def get_product_service(session: AsyncSession = Depends(get_session)):
    service = ProductService(session)
    yield service


@router.get("", response_model=PageResponse[ProductResponse])
async def list_products(
    category: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    service: ProductService = Depends(get_product_service),
) -> PageResponse[ProductResponse]:
    return await service.list_products(
        category=category,
        page=page,
        page_size=page_size,
    )


@router.get("/candidates", response_model=list[ProductResponse])
async def list_candidates(
    categories: list[str] = Query(min_length=1),
    premium_min: Decimal | None = None,
    limit_per_category: int = Query(5, ge=1, le=20),
    service: ProductService = Depends(get_product_service),
) -> list[ProductResponse]:
    return await service.list_candidates(
        categories=categories,
        premium_min=premium_min,
        limit_per_category=limit_per_category,
    )
