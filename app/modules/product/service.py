from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.product.repository import ProductRepository
from app.modules.product.schemas import PageResponse, ProductResponse


class ProductService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = ProductRepository(session)

    async def list_products(
        self,
        category: str | None = None,
        page: int = 1,
        page_size: int = 10,
    ) -> PageResponse[ProductResponse]:
        products = await self.repository.find_by_category(category, page, page_size)
        total = await self.repository.count_by_category(category)
        # ORM 对象序列化为响应 DTO
        items = ProductResponse.from_list(products)
        return PageResponse[ProductResponse](
            items=items,
            total=total,
            page=page,
            page_size=page_size,
        )

    async def list_all_products(self, category: str | None = None) -> list[ProductResponse]:
        """不分页返回全部产品（供首页一次性拉取，最大 100 条）"""
        products = await self.repository.find_by_category(category, page=1, page_size=100)
        return ProductResponse.from_list(products)

    async def list_candidates(
        self,
        categories: list[str],
        premium_min: Decimal | None = None,
        limit_per_category: int = 5,
    ) -> list[ProductResponse]:
        products = await self.repository.find_candidates(
            categories=categories,
            premium_min=premium_min,
            limit_per_category=limit_per_category,
        )
        # ORM 对象序列化为响应 DTO
        return ProductResponse.from_list(products)
