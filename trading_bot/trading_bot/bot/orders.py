from decimal import Decimal
from typing import Optional

from .client import BinanceClient
from .logging_config import setup_logger

logger = setup_logger("orders")


def _build_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: Decimal,
    price: Optional[Decimal] = None,
    stop_price: Optional[Decimal] = None,
) -> dict:
    params = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": str(quantity),
    }

    if order_type == "LIMIT":
        if price is None:
            raise ValueError("Price is required for LIMIT orders.")
        params["price"] = str(price)
        params["timeInForce"] = "GTC"

    elif order_type == "STOP_MARKET":
        if stop_price is None:
            raise ValueError("Stop price is required for STOP_MARKET orders.")
        params["stopPrice"] = str(stop_price)

    return params


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: Decimal,
    price: Optional[Decimal] = None,
    stop_price: Optional[Decimal] = None,
) -> dict:
    params = _build_order_params(symbol, side, order_type, quantity, price, stop_price)

    logger.info(
        "Placing %s %s order | symbol=%s qty=%s price=%s stopPrice=%s",
        side, order_type, symbol, quantity, price, stop_price,
    )

    response = client.place_order(**params)

    logger.info(
        "Order placed successfully | orderId=%s status=%s executedQty=%s avgPrice=%s",
        response.get("orderId"),
        response.get("status"),
        response.get("executedQty"),
        response.get("avgPrice"),
    )

    return response


def format_order_summary(params: dict, response: dict) -> str:
    lines = [
        "",
        "━" * 52,
        "  ORDER REQUEST",
        "━" * 52,
        f"  Symbol     : {params.get('symbol')}",
        f"  Side       : {params.get('side')}",
        f"  Type       : {params.get('type')}",
        f"  Quantity   : {params.get('quantity')}",
    ]
    if "price" in params:
        lines.append(f"  Price      : {params.get('price')}")
    if "stopPrice" in params:
        lines.append(f"  Stop Price : {params.get('stopPrice')}")

    lines += [
        "",
        "━" * 52,
        "  ORDER RESPONSE",
        "━" * 52,
        f"  Order ID   : {response.get('orderId')}",
        f"  Status     : {response.get('status')}",
        f"  Exec Qty   : {response.get('executedQty')}",
        f"  Avg Price  : {response.get('avgPrice', 'N/A')}",
        f"  Client OID : {response.get('clientOrderId', 'N/A')}",
        "━" * 52,
        "  ✅  Order placed successfully!",
        "━" * 52,
        "",
    ]
    return "\n".join(lines)
