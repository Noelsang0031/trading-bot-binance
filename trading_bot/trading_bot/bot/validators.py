from decimal import Decimal, InvalidOperation


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}


def validate_symbol(symbol: str) -> str:
    s = symbol.strip().upper()
    if not s or not s.isalnum():
        raise ValueError(f"Invalid symbol '{symbol}'. Must be alphanumeric, e.g. BTCUSDT.")
    return s


def validate_side(side: str) -> str:
    s = side.strip().upper()
    if s not in VALID_SIDES:
        raise ValueError(f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}.")
    return s


def validate_order_type(order_type: str) -> str:
    t = order_type.strip().upper()
    if t not in VALID_ORDER_TYPES:
        raise ValueError(f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}.")
    return t


def validate_quantity(quantity: str) -> Decimal:
    try:
        q = Decimal(str(quantity))
        if q <= 0:
            raise ValueError
        return q
    except (InvalidOperation, ValueError):
        raise ValueError(f"Invalid quantity '{quantity}'. Must be a positive number.")


def validate_price(price: str) -> Decimal:
    try:
        p = Decimal(str(price))
        if p <= 0:
            raise ValueError
        return p
    except (InvalidOperation, ValueError):
        raise ValueError(f"Invalid price '{price}'. Must be a positive number.")


def validate_stop_price(stop_price: str) -> Decimal:
    try:
        sp = Decimal(str(stop_price))
        if sp <= 0:
            raise ValueError
        return sp
    except (InvalidOperation, ValueError):
        raise ValueError(f"Invalid stop price '{stop_price}'. Must be a positive number.")
