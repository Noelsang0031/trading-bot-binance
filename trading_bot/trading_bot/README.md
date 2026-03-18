# Trading Bot — Binance Futures Testnet (USDT-M)

A clean, minimal Python CLI application for placing orders on the Binance Futures Testnet.  
Supports **MARKET**, **LIMIT**, and **STOP_MARKET** order types with structured logging and robust error handling.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST client (signing, requests, error handling)
│   ├── orders.py          # Order placement logic + output formatting
│   ├── validators.py      # Input validation helpers
│   └── logging_config.py  # File + console logging setup
├── logs/                  # Auto-created; one log file per day
├── cli.py                 # CLI entry point (argparse)
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Get Testnet Credentials

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with GitHub
3. Go to **API Key** tab → generate a key pair
4. Copy your **API Key** and **Secret Key**

### 2. Install Dependencies

```bash
# Python 3.8+ required
pip install -r requirements.txt
```

### 3. Set Credentials

**Option A — Environment variables (recommended):**
```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_secret_here"
```

**Option B — Pass as CLI flags** (see examples below)

---

## Usage

```
python cli.py --symbol SYMBOL --side BUY|SELL --type MARKET|LIMIT|STOP_MARKET --quantity QTY [--price PRICE] [--stop-price STOP_PRICE]
```

### Arguments

| Flag            | Required | Description                              |
|-----------------|----------|------------------------------------------|
| `--symbol`      | ✅       | Trading pair, e.g. `BTCUSDT`            |
| `--side`        | ✅       | `BUY` or `SELL`                         |
| `--type`        | ✅       | `MARKET`, `LIMIT`, or `STOP_MARKET`     |
| `--quantity`    | ✅       | Order quantity                           |
| `--price`       | LIMIT    | Limit price (required for LIMIT orders) |
| `--stop-price`  | STOP_MKT | Stop trigger price                      |
| `--api-key`     | ❌       | Override `BINANCE_API_KEY` env var       |
| `--api-secret`  | ❌       | Override `BINANCE_API_SECRET` env var    |

---

## Examples

### Market BUY
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**Output:**
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  ORDER REQUEST
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  ORDER RESPONSE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Order ID   : 4002158
  Status     : FILLED
  Exec Qty   : 0.001
  Avg Price  : 97542.10
  Client OID : x-xcKtGiEu28abc12345
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  ✅  Order placed successfully!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Limit SELL
```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.05 --price 3400
```

### Stop-Market BUY (Bonus order type)
```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 95000
```

### Using inline credentials
```bash
python cli.py --api-key YOUR_KEY --api-secret YOUR_SECRET \
  --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

---

## Logging

Logs are written to `logs/trading_bot_YYYYMMDD.log`.

- **Console**: INFO level (clean, human-readable)
- **File**: DEBUG level (full request/response details for auditing)

Sample log entry:
```
2025-01-15 10:23:41 | DEBUG | client | REQUEST  POST /fapi/v1/order | params={...}
2025-01-15 10:23:42 | INFO  | orders | Order placed successfully | orderId=4002158 status=FILLED
```

---

## Error Handling

| Scenario              | Behaviour                                      |
|-----------------------|------------------------------------------------|
| Invalid symbol/side   | Validation error printed; process exits 1      |
| Missing required flag | Argparse prints usage hint; process exits 1    |
| API error (e.g. -1121)| Error code + message printed and logged        |
| Network failure       | Clear network error message + logged           |
| Unexpected exception  | Full traceback logged to file; clean msg shown |

---

## Assumptions

- Targets **USDT-M Futures Testnet** only (`https://testnet.binancefuture.com`)
- `timeInForce` for LIMIT orders defaults to `GTC` (Good Till Cancelled)
- Quantity precision must match the symbol's lot size rules on the testnet — if you get a `-1111` filter error, reduce decimal places
- No `.env` file loading is included; set env vars manually or pass CLI flags

---

## Dependencies

| Package    | Version  | Purpose               |
|------------|----------|-----------------------|
| `requests` | ≥ 2.31.0 | HTTP client for REST  |

Only the standard library + `requests` — no heavy SDK required.
