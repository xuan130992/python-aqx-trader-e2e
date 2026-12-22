# AQX Trader E2E tests (Python)

End-to-end tests for the AQX Trader web platform, written with Playwright and pytest.

## Run

Requires Python 3.10 or newer.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux

pip install -r requirements.txt
playwright install chromium
```

Create a file named `.env` in the project root with your demo account. Never commit it.

```ini
AQX_ACCOUNT_ID=your-account-id
# Keep the single quotes: the password may contain $ or #
AQX_PASSWORD='your-password'

# Optional, shown with their defaults
BASE_URL=https://aqxtrader.aquariux.com
SYMBOL=EURUSD
VOLUME=0.1
# Set to true to run even when the FX market is expected to be closed (weekend)
IGNORE_MARKET_HOURS=false
```

Then run `pytest`.

| Command                                             | Purpose                         |
| --------------------------------------------------- | ------------------------------- |
| `pytest`                                            | Run everything                  |
| `pytest -m smoke`                                   | Run only the main trading flow  |
| `pytest --headed --slowmo 300`                      | Run with a visible browser      |
| `playwright show-trace test-results/<test>/trace.zip` | Inspect a failed test         |
| `ruff check .` and `mypy`                           | Lint and type check             |

**Use a demo account reserved for these tests.** The bulk tests close every open position and delete
every pending order in the account. The tests refuse to run if the page does not show the `DEMO`
badge. Do not run them at the same time as another suite on the same account.

## Structure

```
aqx/
  config.py       settings from .env
  models.py       order types
  data.py         order builders and test cases
  market.py       trading hours and price rules
  assertions.py   shared assertions
  confirmation.py check of the order confirmation dialog
  components/     parts of the trade page: order form, tables, dialogs, header
  pages/          page objects (login, trade)
tests/
  conftest.py     login once per run, `trade_page` fixture with clean-up
  test_*.py       tests
```

## Coverage

| Requirement                                   | Test file                                            |
| --------------------------------------------- | ---------------------------------------------------- |
| 1. Market orders with stop loss / take profit | `test_market_orders.py`                              |
| 2. One-Click Trading                          | `test_one_click_trading.py`                          |
| 3. Pending orders, order types and expiries   | `test_pending_orders.py`                             |
| 4. View, modify, partially close, close       | `test_positions.py`                                  |
| 5. Bulk close and bulk delete                 | `test_bulk_operations.py`                            |
| 6. Transactions, notifications, history       | `test_trading_records.py`                            |
| 7. Order details across trading records       | `test_trading_records.py`, `test_market_orders.py`   |

Pending orders cover Limit, Stop and Stop Limit on both sides, and all four expiry options, in six
cases instead of the full 24 combinations.

## Design decisions

- **Prices come from the live quote.** Pending orders are placed 400 points from the market, so they
  do not fill during a run. Nothing depends on a fixed price.
- **Table cells are read by column title**, because columns differ between tabs and can be hidden.
- **Clean-up only removes what the test created**, including when the test fails.
- **Locators use roles and visible text.** The form labels are not linked to their inputs, so fields
  are found as "the input after this caption" (`components/form_fields.py`).

## Assumptions

- The default instrument is EURUSD with 0.1 lot. Change `SYMBOL` and `VOLUME` in `.env`. The volume
  must allow a 40 % partial close.
- Tests are skipped at the weekend, when the FX market is closed. Public holidays are not detected.
- The interface language is English.

## Known limitations

- **One-Click Trading:** no switch was found on the demo account used (checked on 22 Dec 2026), and
  Aquariux states that brokers enable it per user group. Both tests skip with a reason if it is
  missing. The terms-of-use step on first activation is not automated, because it could not be seen.
- **Header icons** (gear, bell) have no accessible name, so they are clicked by position in
  `components/header.py`.
- **Dialog titles and the "Specified Date" picker** use the same locators as the TypeScript suite. If
  a test fails in one of these places, check the locator first.
