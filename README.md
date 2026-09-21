# PJ Mouldings ERP

A lightweight web-based ERP for PJ Mouldings to manage product master data,
production (opening stock + new production), sales, and a live stock summary.

## How it works

Every stock change - whether it's opening stock from before this system
existed, a new production batch, a sale, or a manual correction - is recorded
as a row in a single **stock ledger**. Current stock for each product is
always computed from that ledger (`quantity in - quantity out`), so the
Stock Summary page is never out of sync with Production and Sales entries.

- **Products**: master list of items (name, code/SKU, unit, category, rate,
  low-stock threshold).
- **Production**: record *Opening Stock* (once, for stock already produced
  before go-live) and *New Production* (every new batch made). Both add to
  stock.
- **Sales**: record a sale against a product/customer; deducts from stock
  automatically and blocks over-selling beyond available stock.
- **Stock Summary**: live current stock and stock value per product, low
  stock flags, and a full movement history/ledger per product.
- **Stock Adjustment**: manual correction (damage, physical count mismatch)
  with a mandatory reason.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# initialize the database (also happens automatically on first run)
flask --app run.py init-db

# optional: seed a couple of demo products with opening stock
flask --app run.py seed-demo

# run the app
python run.py
```

Then open http://127.0.0.1:5000 in your browser.

## Data model

- `Product` - name, code, unit, category, rate, low_stock_threshold, is_active
- `StockMovement` - product_id, entry_date, movement_type
  (OPENING / PRODUCTION / SALE / ADJUSTMENT), quantity_in, quantity_out,
  customer_name, rate, amount, reference, notes

## Migrating your existing Excel stock sheet

If you have an existing spreadsheet tracking stock, the cleanest way to bring
it in is:

1. Add each item to **Products** with its code/SKU, unit and rate.
2. For every item's current stock, add one **Opening Stock** entry under
   Production with today's date and the quantity from your sheet.
3. From there on, use Production for new batches and Sales for dispatches -
   the Stock Summary will stay accurate automatically.

Share the actual column layout of your spreadsheet and the Product/entry
fields here can be adjusted to match it exactly (e.g. additional fields like
size/dimension, GST rate, HSN code, godown/location, etc.).

## Notes

- Uses SQLite by default (file at `instance/pjmouldings.db`); override with
  the `DATABASE_URL` environment variable for another database.
- No authentication is included yet - add it before deploying somewhere
  accessible outside your local network.
