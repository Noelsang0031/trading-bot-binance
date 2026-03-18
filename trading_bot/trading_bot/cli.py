#!/usr/bin/env python3
"""
Trading Bot CLI — Binance Futures Testnet
"""
import argparse
import os
import sys

from bot.client import BinanceClient, BinanceAPIError, NetworkError
from bot.logging_config import setup_logger
from bot.orders import format_order_summary, place_order, _build_order_params
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

logger = setup_logger("cli")


# ------------------------------------------------------------------ #
#  Argument parser                                                     #
# ------------------------------------------------------------------ #

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="""
Examples:
  Market BUY:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  Limit SELL:
    python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500

  Stop-Market BUY:
    python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 95000

Environment variables (override flags):
  BINANCE_API_KEY    — your testnet API key
  BINANCE_API_SECRET — your testnet API secret
""",
    )

    # Credentials
    parser.add_argument("--api-key",    default=os.getenv("BINANCE_API_KEY"),    help="Binance testnet API key (or set BINANCE_API_KEY env var)")
    parser.add_argument("--api-secret", default=os.getenv("BINANCE_API_SECRET"), help="Binance testnet API secret (or set BINANCE_API_SECRET env var)")

    # Order params
    parser.add_argument("--symbol",     required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side",       required=True, choices=["BUY", "SELL"], help="Order side")
    parser.add_argument("--type",       required=True, dest="order_type", choices=["MARKET", "LIMIT", "STOP_MARKET"], help="Order type")
    parser.add_argument("--quantity",   required=True, help="Order quantity")
    parser.add_argument("--price",      default=None,  help="Limit price (required for LIMIT orders)")
    parser.add_argument("--stop-price", default=None,  dest="stop_price", help="Stop price (required for STOP_MARKET orders)")

    return parser


# ------------------------------------------------------------------ #
#  Main                                                                #
# ------------------------------------------------------------------ #

def main():
    parser = build_parser()
    args = parser.parse_args()

    # Credential check
    if not args.api_key or not args.api_secret:
        parser.error(
            "API credentials missing.\n"
            "Pass --api-key / --api-secret, or export BINANCE_API_KEY and BINANCE_API_SECRET."
        )

    # ── Validate inputs ────────────────────────────────────────────
    try:
        symbol     = validate_symbol(args.symbol)
        side       = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity   = validate_quantity(args.quantity)
        price      = validate_price(args.price) if args.price else None
        stop_price = validate_stop_price(args.stop_price) if args.stop_price else None
    except ValueError as exc:
        logger.error("Validation error: %s", exc)
        print(f"\n❌  Validation error: {exc}\n")
        sys.exit(1)

    # Logical validation
    if order_type == "LIMIT" and price is None:
        print("\n❌  --price is required for LIMIT orders.\n")
        sys.exit(1)
    if order_type == "STOP_MARKET" and stop_price is None:
        print("\n❌  --stop-price is required for STOP_MARKET orders.\n")
        sys.exit(1)

    # ── Place order ────────────────────────────────────────────────
    client = BinanceClient(args.api_key, args.api_secret)

    try:
        response = place_order(
            client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )

        params = _build_order_params(symbol, side, order_type, quantity, price, stop_price)
        print(format_order_summary(params, response))

    except BinanceAPIError as exc:
        logger.error("API error during order placement: %s", exc)
        print(f"\n❌  Binance API error [{exc.code}]: {exc.msg}\n")
        sys.exit(1)
    except NetworkError as exc:
        logger.error("Network error: %s", exc)
        print(f"\n❌  Network error: {exc}\n")
        sys.exit(1)
    except ValueError as exc:
        logger.error("Order param error: %s", exc)
        print(f"\n❌  Order error: {exc}\n")
        sys.exit(1)
    except Exception as exc:
        logger.exception("Unexpected error: %s", exc)
        print(f"\n❌  Unexpected error: {exc}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
