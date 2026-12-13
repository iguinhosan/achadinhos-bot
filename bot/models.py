from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Offer:
    platform: str  # "shopee", "aliexpress", ...
    product_id: str
    title: str
    price: float  # preço final em R$
    original_price: Optional[float]  # preço "DE", se houver desconto
    commission_rate: float  # fração: 0.12 = 12%
    sales: int  # vendas recentes (indicador de "quente")
    image_url: str
    link: str  # link de afiliado
    coupon: Optional[str] = None
    niche: str = ""
    source_url: str = ""  # link normal do produto (para gerar link curto)
    score: float = field(default=0.0, compare=False)

    @property
    def key(self) -> str:
        return f"{self.platform}:{self.product_id}"

    @property
    def discount_pct(self) -> int:
        if not self.original_price or self.original_price <= self.price:
            return 0
        return round((1 - self.price / self.original_price) * 100)
