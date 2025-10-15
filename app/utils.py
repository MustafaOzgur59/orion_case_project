from decimal import Decimal

def _round2(v: Decimal | float) -> float:
    return float(Decimal(str(v)).quantize(Decimal("0.01")))

def compute_current_price(base_price: float, stock: int, initial_stock: int) -> float:
    if initial_stock <= 0:
        return _round2(base_price)
    ratio = stock / float(initial_stock)
    if ratio > 0.5:
        mult = Decimal("1.0")
    elif ratio > 0.25:
        mult = Decimal("1.2")
    else:
        mult = Decimal("1.5")
    return _round2(Decimal(str(base_price)) * mult)
