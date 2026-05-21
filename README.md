# Binance Futures Testnet Trading Bot

A **production-style Python CLI trading bot** for placing MARKET, LIMIT, and STOP_LIMIT orders on the [Binance USDT-M Futures Testnet](https://testnet.binancefuture.com). Built with clean architecture, full input validation, structured logging, and professional error handling.

> **This bot operates exclusively on the Binance Futures Testnet.**  
> No real funds are ever at risk.

---
 Table of Contents

- [Features](#-features)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Environment Setup](#-environment-setup)
- [Binance Testnet Setup](#-binance-testnet-setup)
- [Usage](#-usage)
- [CLI Reference](#-cli-reference)
- [Output Format](#-output-format)
- [Logging](#-logging)
- [Error Handling](#-error-handling)
- [Sample Outputs](#-sample-outputs)
- [Assumptions](#-assumptions)
- [Troubleshooting](#-troubleshooting)
- [Dependencies](#-dependencies)

--- Features

| Feature | Details |
|---|---|
| **Order Types** | MARKET and LIMIT |
| **Order Sides** | BUY and SELL |
| **Input Validation** | Symbol, side, type, quantity, price â€” all validated before API call |
| **Structured Logging** | Timestamped DEBUG/INFO/ERROR logs saved to `logs/trading.log` |
| **Custom Exceptions** | `ValidationError`, `OrderPlacementError`, `ClientInitializationError` |
| **Testnet Only** | Hardcoded to `https://testnet.binancefuture.com` â€” no accidental live trading |
| **Clean Output** | Colour-coded terminal output with order summary and response |
| **Modular Code** | Separated concerns across `client`, `orders`, `validators`, `cli`, `utils` |
| **Type Hints** | Full type annotations throughout |
| **Docstrings** | Every function documented with Args/Returns/Raises |

---

## --- Project Structure

```
trading_bot/
â”‚
â”œâ”€â”€ bot/
â”‚   â”œâ”€â”€ __init__.py          # Package metadata
â”‚   â”œâ”€â”€ client.py            # Binance Futures Testnet client factory
â”‚   â”œâ”€â”€ orders.py            # place_market_order() / place_limit_order()
â”‚   â”œâ”€â”€ validators.py        # Input validation functions
â”‚   â”œâ”€â”€ logging_config.py    # Rotating file + console logger setup
â”‚   â”œâ”€â”€ cli.py               # argparse CLI â€” orchestrates the full workflow
â”‚   â”œâ”€â”€ exceptions.py        # Custom exception classes
â”‚   â””â”€â”€ utils.py             # Terminal output helpers (print_success, etc.)
â”‚
â”œâ”€â”€ logs/
â”‚   â””â”€â”€ trading.log          # All bot activity logged here
â”‚
â”œâ”€â”€ sample_logs/
â”‚   â”œâ”€â”€ market_order.log     # Example log output for a MARKET order
â”‚   â””â”€â”€ limit_order.log      # Example log output for a LIMIT order
â”‚
â”œâ”€â”€ screenshots/             # Add terminal screenshots here for your portfolio
â”‚
â”œâ”€â”€ .env                     # API credentials (never commit this)
â”œâ”€â”€ .gitignore
â”œâ”€â”€ README.md
â”œâ”€â”€ requirements.txt
â””â”€â”€ main.py                  # Entry point: python main.py ...
```

---

##   Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/binance-futures-bot.git
cd binance-futures-bot
```

### 2. Create and activate a virtual environment

```bash
# Create
python -m venv venv

# Activate â€” macOS / Linux
source venv/bin/activate

# Activate â€” Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## Environment Setup

Copy your testnet credentials into the `.env` file at the project root:

```env
API_KEY=your_testnet_api_key_here
API_SECRET=your_testnet_api_secret_here
```

> **Never share or commit your `.env` file.** It is already listed in `.gitignore`.

---

## Binance Testnet Setup

Follow these steps to obtain free testnet API credentials:

1. Visit **[https://testnet.binancefuture.com](https://testnet.binancefuture.com)**
2. Click **"Log In"** â€” sign in with your **GitHub** account (no KYC required)
3. Once logged in, click your avatar â†’ **"API Key"**
4. Your **API Key** and **Secret Key** will be displayed
5. Copy both values and paste them into your `.env` file
6. You'll also receive testnet USDT to trade with

---

## Usage

All commands are run from the project root with `python main.py`.

### MARKET BUY

```bash
python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### MARKET SELL

```bash
python main.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
```

### LIMIT BUY

```bash
python main.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000
```

### LIMIT SELL

```bash
python main.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000
```n
### STOP_LIMIT SELL

` ash
python main.py --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 75000 --stop-price 76000
```n
### Other pairs

```bash
python main.py --symbol ETHUSDT --side BUY --type MARKET --quantity 0.01
python main.py --symbol SOLUSDT --side SELL --type LIMIT --quantity 1 --price 150
```

---

##  CLI Reference

| Argument | Required | Description | Example |
|---|---|---|---|
| `--symbol` | âœ… Yes | Trading pair symbol | `BTCUSDT` |
| `--side` | âœ… Yes | Order direction | `BUY` or `SELL` |
| `--type` | âœ… Yes | Order type | `MARKET` or `LIMIT` |
| `--quantity` | âœ… Yes | Number of contracts | `0.001` |
| `--price` | LIMIT and STOP_LIMIT | Limit price in USDT | `50000` |
| `--stop-price` | STOP_LIMIT only | Trigger price in USDT | `76000` |

---

##  Output Format

### Successful MARKET order

```
==================================================
ORDER REQUEST SUMMARY
---------------------

  Symbol      : BTCUSDT
  Side        : BUY
  Order Type  : MARKET
  Quantity    : 0.001

==================================================

  Connecting to Binance Futures Testnet...
  Connection established.

==================================================
ORDER RESPONSE
--------------

  Order ID          : 3158563407
  Status            : FILLED
  Symbol            : BTCUSDT
  Side              : BUY
  Type              : MARKET
  Executed Qty      : 0.001
  Average Price     : 58432.10000
  Client Order ID   : x-HFZ3T2nh3abc123

==================================================

”  SUCCESS: Order placed successfully!
```

### Successful LIMIT order

```
  Status            : NEW       â† Limit orders sit open until price is hit
  Executed Qty      : 0         â† Not yet filled
  Average Price     : 0
```

### Validation error

```
âœ˜  ERROR: Validation Error: Price is required for LIMIT orders. Use --price <value>.
```

---

##  Logging

All activity is logged to **`logs/trading.log`** using Python's built-in `logging` module with a `RotatingFileHandler` (max 5 MB, 3 backups).

**Log format:**
```
2024-08-15 10:23:01 - INFO  - trading_bot - Placing MARKET order | Request: {...}
2024-08-15 10:23:02 - INFO  - trading_bot - MARKET order placed successfully | Response: {...}
2024-08-15 10:23:02 - ERROR - trading_bot - Binance API error: [Code 400] Invalid symbol.
```

**What is logged:**
- âœ… Every validation step (DEBUG)
- âœ… Client initialisation (INFO)
- âœ… Full API request payload (INFO)
- âœ… Full API response JSON (INFO)
- âœ… All errors with context (ERROR)
- âœ… Workflow completion (INFO)

See `sample_logs/` for example log files.

---

## Error Handling

| Error Scenario | Exception Raised | Behaviour |
|---|---|---|
| Empty symbol | `ValidationError` | Prints error, exits with code 1 |
| Invalid side | `ValidationError` | Prints error, exits with code 1 |
| Invalid order type | `ValidationError` | Prints error, exits with code 1 |
| Quantity â‰¤ 0 | `ValidationError` | Prints error, exits with code 1 |
| LIMIT order missing price | `ValidationError` | Prints error, exits with code 1 |
| Price â‰¤ 0 | `ValidationError` | Prints error, exits with code 1 |
| Missing API credentials | `ClientInitializationError` | Prints error, exits with code 1 |
| Binance API rejection | `OrderPlacementError` | Prints Binance error code/message |
| Network timeout | `OrderPlacementError` | Prints network error details |
| Unexpected exception | `OrderPlacementError` | Logged and shown to user |

---

## Sample Outputs

Sample log files are provided in `sample_logs/`:

- `sample_logs/market_order.log` â€” full log trace for a MARKET BUY
- `sample_logs/limit_order.log` â€” full log trace for a LIMIT BUY


---

## Assumptions

1. **Testnet only** ” The bot is hardcoded to `https://testnet.binancefuture.com`. No production trading.
2. **USDT-M Futures** ” Only USDT-margined perpetual futures are supported (the Binance Futures Testnet default).
3. **GTC time-in-force** ” LIMIT orders default to Good Till Cancelled. This can be changed in `orders.py`.
4. **No position management** ” The bot only *places* orders. It does not track positions, PnL, or open orders.
5. **Single order per run** ” One order is placed per CLI invocation by design.
6. **Python 3.10+** ” Required for the `str | None` union type syntax used in type hints.

---

##  Troubleshooting

### `ClientInitializationError: API_KEY and API_SECRET must be set`

- Ensure your `.env` file exists in the project root.
- Ensure the values are not placeholder text (`your_testnet_api_key_here`).
- Ensure there are no extra spaces around the `=` sign in `.env`.

### `OrderPlacementError: Binance API error: [Code 400] Invalid symbol`

- Double-check the symbol name: `BTCUSDT`, `ETHUSDT`, etc. (all uppercase, no spaces).
- Confirm the symbol is listed on the Binance Futures Testnet.

### `OrderPlacementError: [Code -2019] Margin is insufficient`

- Your testnet account is out of testnet USDT.
- Visit https://testnet.binancefuture.com and click **"Get test funds"**.

### `OrderPlacementError: Network error`

- Confirm you have an active internet connection.
- The Binance Futures Testnet may occasionally be under maintenance.

### `ModuleNotFoundError: No module named 'binance'`

- Ensure your virtual environment is activated.
- Run `pip install -r requirements.txt`.

### Log file not created

- The `logs/` directory is auto-created on first run.
- Ensure you have write permissions in the project folder.

---

##  Dependencies

```
python-binance==1.0.19    # Binance REST & WebSocket API wrapper
python-dotenv==1.0.1      # .env file loader
requests==2.31.0          # HTTP client (used by python-binance)
```

Install with:
```bash
pip install -r requirements.txt
```

---

##  License

This project is released under the MIT License. See `LICENSE` for details.

---

## Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

---

*Built for the Binance Futures Testnet Â· No real funds at risk Â· Educational purposes*



