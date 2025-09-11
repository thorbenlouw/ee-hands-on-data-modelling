# Elfriches: Background & Brief

## Who is Elfriches?

Elfriches is a heritage department store turned online-first retailer. Think premium brands, seasonal spikes, and a ravenous loyalty base that expects next-day delivery and free returns (they don’t read the small print). The business runs a lean ops team, a louder merchandising team, and a CDO who asked for “one truthy dashboard, please.”

## The audience for the mart

* **Primary:** Trading & Merchandising (weekly revenue, margin, returns, promo lift).
* **Secondary:** CX & Fulfilment (late shipments, WISMO drivers, re-delivery costs).
* **Tertiary:** Finance (payment success, refund leakage).

The mart will power a simple Streamlit dashboard later. Today we’ll model it so analysts can self-serve and devs can extend it.

---

## Source systems we’ll integrate (synthetic but realistic)

1. **OLTP: Order Management System (OMS)**
   PostgreSQL-ish app capturing carts → orders → shipments.

   * **Tables/feeds:** `orders`, `order_lines`, `shipments`, `returns`.
   * **CDC:** Append-only change log with `op` (`I/U/D`), `ts_ms`, and old/new columns; occasional **late-arriving updates** (address fixes, price overrides).
   * **Quirks:** Order IDs stable; line IDs sometimes re-used after cancellations (!). Gift messages hide lurking UTF-8 weirdness.

2. **PIM / Product Catalog**
   Master data for products & hierarchy.

   * **Tables:** `products`, `categories`, `brands`.
   * **SCD:** Category reorgs happen quarterly (SCD2).
   * **Quirks:** SKUs can be re-branded; same barcode across seasonal variants.

3. **CRM / Customer Profiles**
   Account-level data, preferences, and loyalty tier.

   * **Tables:** `customers`, `addresses`.
   * **SCD:** Customer name/loyalty tier tracked as SCD2; emails can change (security).
   * **Quirks:** Duplicate customer records from social sign-in; soft-deletes.

4. **Web & Marketing Events (JSON)**
   Clickstream snippets for channel attribution.

   * **Feed:** `session_events` (JSON), sampled but keeps `utm_*` and `session_id`.
   * **Quirks:** Some orders missing sessions (phone orders, cookie consent refusal).

5. **Payments Gateway**
   Authorizations, captures, refunds.

   * **Tables:** `payments`, `refunds`.
   * **Quirks:** Partial captures for split shipments; FX for non-GBP orders; chargebacks dribble in weeks later.

6. **Fulfilment / Inventory**
   DC-level stock snapshots & shipment statuses.

   * **Tables:** `inventory_snapshots`, `shipment_events`.
   * **Quirks:** Negative stock allowed (backorders); timezone drift between DCs.

7. **Reference & Mapping**

   * **Tables/files:** `country_mapping`, `currency_rates`, `promo_mapping`.
   * **Quirks:** Promo codes collide across campaigns (legacy import); country names come in multiple languages.

---

## Business questions the mart must answer

* How much **net revenue** and **gross margin** did we make, by **day/week**, **channel**, **category**, **brand**, **promo**?
* What’s the **returns rate** and **refund leakage** (mismatch between returned goods and refunded amount)?
* Which **campaigns** drove **first-order conversions** vs **repeat**?
* Where are **late shipments** concentrated (DC, carrier, region)?
* What’s the **payment success rate** (auth/capture), and how does this impact **net revenue**?

---

## Target dimensional model (Kimball style)

### Facts (grains & notes)

* **`fct_order_line`** (grain: **one row per order line** per final state)
  Measures: item\_gross, item\_discount, item\_net, tax\_amount, cost\_amount, margin\_amount, quantity.
  Keys: `order_key`, `customer_key`, `product_key`, `date_key_ordered`, `channel_key`, `promo_key`, `address_key` (shipping region).
  Notes: Handle cancellations and quantity changes; late-arriving price adjustments.

* **`fct_payment`** (grain: **one row per payment transaction**)
  Measures: auth\_amount, captured\_amount, fx\_rate, fees\_amount, chargeback\_amount.
  Keys: `order_key`, `payment_method_key`, `date_key_payment`.
  Notes: Partial captures; refunds tie to returns.

* **`fct_shipment`** (grain: **one row per parcel shipment**)
  Measures: shipping\_fee\_charged, carrier\_cost\_est, is\_late, delivery\_days.
  Keys: `order_key`, `shipment_key`, `customer_key`, `dc_key`, `carrier_key`, `date_key_ship`, `date_key_deliver`.
  Notes: Derived lateness using promised vs delivered.

* **`fct_inventory_snapshot`** (grain: **DC-SKU-day**)
  Measures: on\_hand, on\_order, allocated, backorder.
  Keys: `product_key`, `dc_key`, `date_key_snapshot`.

*(If time is tight, we’ll prioritize `fct_order_line` and `fct_payment` and leave the others as stretch.)*

### Conformed dimensions (SCD notes)

* **`dim_date`** (standard calendar + fiscal week).
* **`dim_customer`** (SCD2 on name, email, loyalty\_tier; dedupe rules).
* **`dim_product`** (SCD2 on brand, category, season).
* **`dim_category`** (SCD2 hierarchy with effective dates).
* **`dim_channel`** (web, app, phone; derived from events or order source).
* **`dim_promo`** (campaign → promo\_code mapping; many-to-many handled via bridge if needed).
* **`dim_payment_method`** (card vs wallets vs PayPal; BIN family optional).
* **`dim_dc`** (fulfilment centers; timezone).
* **`dim_carrier`** (carrier/service level).
* **`dim_address`** (country/region normalization via mapping table).

---

## Data modeling challenges we’ll surface on purpose

* **CDC with late-arriving facts:** order address fix after shipment; price override after capture.
* **SCD2 dimensions:** category reorg in mid-month; customer loyalty change.
* **Deduplication:** duplicate customers & recycled line IDs.
* **JSON to structured:** sessions with `utm_*` and nested events → channel attribution.
* **Currency & fiscal calendar:** FX at capture date; Monday-start fiscal weeks.
* **Returns/refunds mismatch:** return accepted but partial refund or restocking fee.

---

## Hands-on exercises (AI-assisted prompts baked in)

1. **Grain & keys**

   * Task: Define `fct_order_line` grain, surrogate keys, and late-arriving handling.
   * AI assist: “Propose a surrogate key strategy and UPSERT pattern for SCD2 dims and late-arriving facts in DuckDB/dbt.”

2. **SCD2 for `dim_product`**

   * Task: Model category/brand changes over time; generate effective dating columns.
   * AI assist: “Generate SQL to materialize SCD2 from PIM snapshots + CDC log; include dedupe and tie-breakers.”

3. **Channel attribution**

   * Task: Derive `dim_channel` from JSON sessions, default sensible values when missing.
   * AI assist: “Write JSON extraction and classification rules; fallbacks for phone orders.”

4. **Returns & refunds**

   * Task: Build a derived metric **net revenue = item\_net – refunds – fees**; reconcile to payments.
   * AI assist: “Suggest SQL tests for refund > original charge and late refunds.”

5. **Data quality tests**

   * Task: List tests for each fact/dim (uniqueness, FKs, accepted values, non-negative metrics).
   * AI assist: “Draft YAML/dbt test snippets from a table schema.”

6. **Mini-performance tuning (optional)**

   * Task: Partition/clustering advice for large facts (even in DuckDB: file/ordering strategies).
   * AI assist: “Recommend column order and compression for Parquet to optimize common queries.”

---

## What the synthetic data will include

* **Volumes:** \~50k orders across \~90 days; 200k order lines; 3 DCs; 12 carriers; 4 currencies.
* **Noise:** 2–3% duplicate customers, 5% late address fixes, 1% chargebacks, 8% returns (skewed by category).
* **CDC:** Debezium-like logs for OMS and CRM; daily PIM snapshots; event JSON for sessions.

---

## Deliverable expectation in the workshop

By the end of the 2h, participants should have:

* A star schema (at least `fct_order_line`, `dim_product`, `dim_customer`, `dim_date`, `dim_channel`).
* Working queries answering: revenue by week/category/channel; returns rate; payment success.
* A short **demo**: 2–3 slides or a live query showcasing design choices and how AI accelerated them.

---

If this narrative works for you, I’ll generate **Python data generators** (CSV/Parquet) that produce the raw sources exactly as described (including CDC logs, JSON events, SCD2-friendly snapshots) and include lightweight README notes plus sample rows to validate the shapes.
