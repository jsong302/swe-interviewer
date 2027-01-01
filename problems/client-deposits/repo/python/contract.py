from dataclasses import dataclass

from product import Product


@dataclass(eq=False)
class Contract:
    """One contract and its latest price."""

    product: Product
    price: int
