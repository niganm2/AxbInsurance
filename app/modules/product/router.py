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


@router.get(
    "",
    response_model=None,
    responses={
        200: {
            "description": (
                "未传 page/page_size 时返回产品数组 list[ProductResponse]（全量）；"
                "传了任意一个时返回分页结构 PageResponse[ProductResponse]"
            ),
            "content": {
                "application/json": {
                    "schema": {
                        "oneOf": [
                            PageResponse[ProductResponse].model_json_schema(),
                            {"type": "array", "items": ProductResponse.model_json_schema()},
                        ]
                    }
                }
            },
        }
    },
)
async def list_products(
    category: str | None = None,
    page: int | None = Query(None, ge=1),
    page_size: int | None = Query(None, ge=1, le=100),
    service: ProductService = Depends(get_product_service),
) -> PageResponse[ProductResponse] | list[ProductResponse]:
    # 1.首页场景：既没传 page 也没传 page_size → 返回裸数组（全量，不分页）
    if page is None and page_size is None:
        return await service.list_all_products(category=category)

    # 2.分页场景：任一参数出现就走分页，缺省值兜底
    return await service.list_products(
        category=category,
        page=page or 1,
        page_size=page_size or 10,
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
