from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.engine.result import ScalarResult
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Product


class ProductRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def find_by_category(
        self,
        category: str | None = None,
        page: int = 1,
        page_size: int = 10,
    ) -> list[Product]:
        # 1.组装查询条件
        # 1.1.默认只查询active状态的产品
        conditions = [Product.status == "active"]
        # 1.2.如果有category，则添加category过滤
        if category:
            conditions.append(Product.category == category)

        # 2.分页偏移量
        offset = (page - 1) * page_size

        # 3.查询产品列表（ScalarResult.all() 返回 Sequence，包一层 list 对齐返回类型）
        result: ScalarResult[Product] = await self.session.scalars(
            select(Product)
            .where(*conditions)
            .order_by(Product.id.asc())
            .offset(offset)
            .limit(page_size)
        )
        return list(result.all())

    async def count_by_category(self, category: str | None = None) -> int:
        """统计符合条件的产品总数（用于分页 total）"""
        conditions = [Product.status == "active"]
        if category:
            conditions.append(Product.category == category)

        count_stmt = select(func.count()).select_from(Product).where(*conditions)
        return int(await self.session.scalar(count_stmt) or 0)

    async def find_candidates(
        self,
        categories: list[str],
        premium_min: Decimal | None = None,
        limit_per_category: int = 5,
    ) -> list[Product]:
        # 1.组装查询条件
        conditions = [
            Product.status == "active",
            Product.category.in_(categories),
        ]
        # 1.1.保额下限过滤
        if premium_min is not None:
            conditions.append(Product.min_premium >= premium_min)

        # 2.按分类分组编号，便于每个分类取前 N 条
        row_no = func.row_number().over(
            partition_by=Product.category,
            order_by=Product.id.asc(),
        ).label("row_no")

        rows = await self.session.execute(select(Product, row_no).where(*conditions))

        candidates: list[Product] = []
        for product, number in rows.all():
            if number <= limit_per_category:
                candidates.append(product)
        return candidates
