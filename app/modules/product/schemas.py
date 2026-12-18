from decimal import Decimal
from typing import TYPE_CHECKING, Generic, TypeVar

from pydantic import BaseModel, ConfigDict

if TYPE_CHECKING:
    from .models import Product

T = TypeVar("T")


class PageResponse(BaseModel, Generic[T]):
    """分页响应结构"""

    items: list[T]
    total: int
    page: int
    page_size: int


class ProductResponse(BaseModel):
    """保险产品响应结果"""

    # 允许从 SQLAlchemy ORM 对象读取属性
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    clause_name: str
    category: str
    insurer: str
    image_url: str | None
    description: str | None
    min_premium: Decimal | None
    max_premium: Decimal | None
    target_group: str | None
    highlights: list[str] | None
    status: str

    @classmethod
    def from_list(cls, products: list[Product]) -> list[ProductResponse]:
        """批量把 ORM 对象转为响应 DTO"""
        return [cls.model_validate(product) for product in products]
