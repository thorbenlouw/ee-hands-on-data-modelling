"""
Elfriches OMS synthetic data generator
- Produces 30 days of daily increments for orders, order_lines, shipments, returns.
- Output: Parquet files in a hive-ish layout: data/oms/<table>/dt=YYYY-MM-DD/...
- CDC-like behavior via row_op ('I'|'U') and row_ver (start at 1, increment on updates).
- No explicit PK/FK constraints declared; participants will infer relationships.
"""

import os
from pathlib import Path
import random
import string
from datetime import datetime, timedelta, date

import numpy as np
import pandas as pd
from faker import Faker

# -------------------- Config --------------------

SEED = 42
DAYS = 30
BASE_DIR = Path("data/oms")
START_DATE = date.today() - timedelta(days=DAYS)  # change if you want a fixed window

ORDERS_PER_DAY = (350, 650)  # min,max
LINES_PER_ORDER = (1, 5)
RETURN_RATE = 0.08  # share of lines returned eventually
UPDATE_RATE_ORDERS = 0.05  # % orders updated on later days
UPDATE_RATE_LINES = 0.03  # % lines updated on later days
SHIP_RATE = 0.92  # % of lines that eventually ship
CANCEL_RATE = 0.03  # % of lines cancelled (ln_sts_cd='CANC')
LATE_DELIVERY_RATE = 0.12  # probability a delivered shipment is late

CURRENCIES = ["GBP", "EUR", "USD"]
STATUS_ORDER = ["NEW", "PAID", "ALLOC", "PART_SHIP", "COMPLETE", "CANC"]
STATUS_LINE = ["OPEN", "ALLOC", "SHIP", "COMPLETE", "CANC"]
STATUS_SHIPMENT = ["CREATED", "IN_TRANSIT", "DELIVERED", "EXCP"]
RET_REASON = ["DAM", "NOSIZE", "NOLIKE", "LATE", "WRONG"]

CARRIERS = ["PARCEX", "ROCKET", "MAILFAST", "GLBEXP", "URBX"]
CARRIER_SERVICES = ["STD", "EXP", "NDD", "SAT"]
DCS = ["LON01", "MAN02", "BRI03"]
COUNTRIES = ["GB", "IE", "FR", "DE", "ES", "US"]

SKU_POOL = [f"SKU{str(i).zfill(6)}" for i in range(1000, 5000)]

# pricing/cost bands per SKU – optional realism
random.seed(SEED)
np.random.seed(SEED)
sku_price_map = {sku: round(np.random.normal(60, 25), 2) for sku in SKU_POOL}
sku_cost_map = {
    sku: round(max(5.0, p * np.random.uniform(0.35, 0.7)), 2)
    for sku, p in sku_price_map.items()
}

fake = Faker("en_GB")
fake.seed_instance(SEED)

# -------------------- Helpers --------------------


def rnd_id(prefix, n=10):
    return prefix + "".join(random.choices(string.ascii_uppercase + string.digits, k=n))


def ensuredir(path: Path):
    path.mkdir(parents=True, exist_ok=True)


def pick_weighted(items):
    return random.choice(items)


def random_promo():
    return random.choice([None, None, None, "SPRING10", "VIP20", "WELCOME", "FREESHIP"])


def random_src():
    return random.choice(["WEB", "APP", "PHONE", "STORE"])


def random_currency():
    # 80% GBP, 10% EUR, 10% USD
    return np.random.choice(CURRENCIES, p=[0.8, 0.1, 0.1])


def random_gift():
    return random.choice([None, None, None, fake.sentence(nb_words=6)])


def promised_date(order_dt):
    # next-day as default promise, sometimes +2
    return order_dt + timedelta(days=int(np.random.choice([1, 2], p=[0.8, 0.2])))


def ship_and_delivery_times(order_ts):
    ship_delay_days = int(np.random.choice([0, 1, 2, 3], p=[0.2, 0.5, 0.25, 0.05]))
    ship_ts = order_ts + timedelta(
        days=ship_delay_days, hours=random.randint(0, 23), minutes=random.randint(0, 59)
    )
    deliv_delay_days = int(np.random.choice([0, 1, 2, 3], p=[0.4, 0.4, 0.15, 0.05]))
    deliv_ts = ship_ts + timedelta(
        days=deliv_delay_days,
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
    )
    return ship_ts, deliv_ts


def choose_country():
    # 85% GB, some EU, some US
    return np.random.choice(COUNTRIES, p=[0.85, 0.03, 0.03, 0.03, 0.03, 0.03])


def gen_orders_for_day(day: date, existing_orders):
    n_orders = random.randint(*ORDERS_PER_DAY)
    rows = []
    for _ in range(n_orders):
        ord_id = rnd_id("O")
        ord_dt = datetime.combine(day, datetime.min.time()) + timedelta(
            hours=random.randint(7, 21), minutes=random.randint(0, 59)
        )
        bill_ccy = random_currency()
        bill_base = abs(np.random.normal(120, 60))
        status = np.random.choice(STATUS_ORDER, p=[0.25, 0.35, 0.15, 0.10, 0.10, 0.05])
        row = {
            "ord_id": ord_id,
            "ord_ts": ord_dt,
            "ord_sts_cd": status,
            "cust_ref": (
                rnd_id("C", 8) if random.random() > 0.02 else None
            ),  # some missing
            "bill_ccy_cd": bill_ccy,
            "bill_amt": round(bill_base, 2),
            "ship_addr_ref": rnd_id("A", 8),
            "src_cd": random_src(),
            "promo_ref": random_promo(),
            "gft_msg_txt": random_gift(),
            "upd_ts": ord_dt,
            "row_op": "I",
            "row_ver": 1,
        }
        rows.append(row)
        existing_orders.add(ord_id)
    return pd.DataFrame(rows)


def gen_order_lines_for_orders(orders_df: pd.DataFrame, day: date):
    rows = []
    for _, o in orders_df.iterrows():
        n_lines = random.randint(*LINES_PER_ORDER)
        used_ln_ids = set()
        for _ in range(n_lines):
            ln_id = random.randint(1, 999)  # intentional reuse risk across orders
            while ln_id in used_ln_ids and random.random() < 0.7:
                ln_id = random.randint(1, 999)
            used_ln_ids.add(ln_id)
            sku = random.choice(SKU_POOL)
            qty = max(1, int(np.random.choice([1, 2, 3, 4], p=[0.7, 0.2, 0.08, 0.02])))
            unit_amt = max(5.0, round(np.random.normal(sku_price_map[sku], 5), 2))
            ln_disc = round(max(0.0, np.random.normal(0, 3)), 2)
            tax = round(
                unit_amt
                * qty
                * 0.2
                * np.random.choice([0.8, 1.0, 1.2], p=[0.2, 0.7, 0.1]),
                2,
            )
            cost = round(sku_cost_map[sku] * qty, 2)
            status = np.random.choice(STATUS_LINE, p=[0.35, 0.25, 0.2, 0.15, 0.05])
            upd_ts = o["ord_ts"] + timedelta(minutes=random.randint(1, 120))
            rows.append(
                {
                    "ord_id": o["ord_id"],
                    "ln_id": ln_id,
                    "sku_ref": sku,
                    "qty_ord": qty,
                    "unit_amt": unit_amt,
                    "ln_disc_amt": ln_disc,
                    "tax_amt": tax,
                    "cost_amt": cost,
                    "ln_sts_cd": status,
                    "upd_ts": upd_ts,
                    "row_op": "I",
                    "row_ver": 1,
                }
            )
    return pd.DataFrame(rows)


def gen_shipments_for_lines(lines_df: pd.DataFrame, day: date):
    rows = []
    for _, ln in lines_df.iterrows():
        if ln["ln_sts_cd"] == "CANC":
            continue
        if random.random() > SHIP_RATE:
            continue
        order_ts = ln["upd_ts"] - timedelta(minutes=random.randint(1, 120))
        ship_ts, deliv_ts = ship_and_delivery_times(order_ts)
        # ensure dates not before day (but may extend beyond)
        ship_ts = max(
            ship_ts, datetime.combine(day, datetime.min.time()) + timedelta(hours=8)
        )
        deliv_ts = max(deliv_ts, ship_ts + timedelta(hours=4))
        promised = promised_date(order_ts.date())
        late = (deliv_ts.date() > promised) or (random.random() < LATE_DELIVERY_RATE)
        rows.append(
            {
                "shp_id": rnd_id("S"),
                "ord_id": ln["ord_id"],
                "ln_id": ln["ln_id"],
                "dc_cd": random.choice(DCS),
                "carr_cd": random.choice(CARRIERS),
                "carr_svc_cd": random.choice(CARRIER_SERVICES),
                "ship_ctry_iso": choose_country(),
                "ship_fee_amt": round(np.random.choice([0, 0, 2.99, 4.99, 7.99]), 2),
                "shp_ts": ship_ts,
                "deliv_ts": deliv_ts if random.random() > 0.02 else pd.NaT,
                "promised_dt": promised,
                "shp_trk_id": rnd_id("T", 12),
                "shp_sts_cd": "DELIVERED" if pd.notnull(deliv_ts) else "IN_TRANSIT",
                "upd_ts": deliv_ts if pd.notnull(deliv_ts) else ship_ts,
                "row_op": "I",
                "row_ver": 1,
            }
        )
    return pd.DataFrame(rows)


def gen_returns_for_lines(
    lines_df: pd.DataFrame, shipments_df: pd.DataFrame, day: date
):
    rows = []
    # Only lines that shipped & delivered can be returned typically
    delivered = shipments_df[shipments_df["shp_sts_cd"] == "DELIVERED"]
    if delivered.empty:
        return pd.DataFrame(
            columns=[
                "rtn_id",
                "ord_id",
                "ln_id",
                "qty_rtn",
                "rtn_rs_cd",
                "rtn_amt",
                "rtn_ts",
                "upd_ts",
                "row_op",
                "row_ver",
            ]
        )
    sample = delivered.sample(frac=RETURN_RATE) if len(delivered) > 0 else delivered
    for _, shp in sample.iterrows():
        qty = int(np.random.choice([1, 1, 1, 2]))  # often partial
        rtn_ts = shp["deliv_ts"] + timedelta(
            days=int(np.random.choice([3, 5, 7, 10, 14])), hours=random.randint(9, 18)
        )
        rows.append(
            {
                "rtn_id": rnd_id("R"),
                "ord_id": shp["ord_id"],
                "ln_id": int(shp["ln_id"]),
                "qty_rtn": int(qty),
                "rtn_rs_cd": random.choice(RET_REASON),
                "rtn_amt": round(
                    qty * max(0.0, (shp.get("ship_fee_amt", 0) * 0) + 0 + 0), 2
                ),  # price not here; participants reconcile later
                "rtn_ts": rtn_ts,
                "upd_ts": rtn_ts,
                "row_op": "I",
                "row_ver": 1,
            }
        )
    return pd.DataFrame(rows)


def maybe_generate_updates(
    df,
    id_cols,
    update_rate,
    timestamp_col="upd_ts",
    status_col=None,
    status_values=None,
):
    """Create a small set of 'U' rows: pick subset, bump row_ver, tweak one/two columns, advance upd_ts."""
    if df.empty or update_rate <= 0:
        return pd.DataFrame(columns=df.columns)
    n = int(len(df) * update_rate)
    sample = df.sample(n) if n > 0 else df.head(0)
    updates = sample.copy()
    updates["row_op"] = "U"
    if "row_ver" in updates.columns:
        updates["row_ver"] = updates["row_ver"] + 1
    # Tweak some values
    if status_col and status_values is not None and status_col in updates.columns:
        updates[status_col] = np.random.choice(status_values, size=len(updates))
    if "gft_msg_txt" in updates.columns:
        updates["gft_msg_txt"] = updates["gft_msg_txt"].apply(
            lambda x: (x or "") + (" 🎁" if random.random() < 0.4 else "")
        )
    if "ln_disc_amt" in updates.columns:
        updates["ln_disc_amt"] = updates["ln_disc_amt"].apply(
            lambda x: round(max(0.0, (x or 0) + np.random.normal(1.0, 0.5)), 2)
        )
    if "ship_fee_amt" in updates.columns:
        updates["ship_fee_amt"] = updates["ship_fee_amt"].apply(
            lambda x: round(max(0.0, (x or 0) + np.random.choice([-1, 0, 1])), 2)
        )
    # Advance upd_ts by 1-48 hours
    updates[timestamp_col] = updates[timestamp_col] + pd.to_timedelta(
        np.random.randint(1, 48, size=len(updates)), unit="h"
    )
    return updates


def write_parquet(df: pd.DataFrame, table: str, day: date):
    outdir = BASE_DIR / table / f"dt={day.isoformat()}"
    ensuredir(outdir)
    df.to_parquet(outdir / f"{table}_{day.isoformat()}.parquet", index=False)


# -------------------- Main generation --------------------


def main():
    random.seed(SEED)
    np.random.seed(SEED)
    Faker.seed(SEED)

    existing_orders = set()

    for d in range(DAYS):
        day = START_DATE + timedelta(days=d)
        print(f"Generating day {day}...")

        # Orders
        orders = gen_orders_for_day(day, existing_orders)
        orders_u = maybe_generate_updates(
            orders.sample(frac=0.3) if not orders.empty else orders,
            id_cols=["ord_id"],
            update_rate=UPDATE_RATE_ORDERS,
            timestamp_col="upd_ts",
            status_col="ord_sts_cd",
            status_values=STATUS_ORDER,
        )
        orders_all = pd.concat([orders, orders_u], ignore_index=True)
        write_parquet(orders_all, "orders", day)

        # Lines
        lines = gen_order_lines_for_orders(orders, day)
        lines_u = maybe_generate_updates(
            lines.sample(frac=0.25) if not lines.empty else lines,
            id_cols=["ord_id", "ln_id"],
            update_rate=UPDATE_RATE_LINES,
            timestamp_col="upd_ts",
            status_col="ln_sts_cd",
            status_values=STATUS_LINE,
        )
        lines_all = pd.concat([lines, lines_u], ignore_index=True)
        write_parquet(lines_all, "order_lines", day)

        # Shipments (based on *inserted* lines; updates to lines don't spawn shipments again)
        shipments = gen_shipments_for_lines(lines, day)
        # occasional shipment status updates
        ship_u = maybe_generate_updates(
            shipments.sample(frac=0.2) if not shipments.empty else shipments,
            id_cols=["shp_id"],
            update_rate=0.4,
            timestamp_col="upd_ts",
            status_col="shp_sts_cd",
            status_values=STATUS_SHIPMENT,
        )
        shipments_all = pd.concat([shipments, ship_u], ignore_index=True)
        write_parquet(shipments_all, "shipments", day)

        # Returns (some delivered lines return later; generated here to keep it simple)
        returns = gen_returns_for_lines(lines, shipments, day)
        # occasional updates to returns (e.g., amount adjusted)
        ret_u = maybe_generate_updates(
            returns, id_cols=["rtn_id"], update_rate=0.15, timestamp_col="upd_ts"
        )
        returns_all = pd.concat([returns, ret_u], ignore_index=True)
        write_parquet(returns_all, "returns", day)

    print(f"Done. Parquet written under {BASE_DIR.resolve()}")


if __name__ == "__main__":
    main()
