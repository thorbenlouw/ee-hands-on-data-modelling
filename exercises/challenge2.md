# Exercise 2: Investigate the OMS (Order Management System Source)

You have:
- Daily parquet drops for: `orders`, `order_lines`, `shipments`, `returns`
- A minimal schema (names + types), no PK/FK, no descriptions.

Tasks:
1) **Profile & infer**
   - Sample recent days, inspect columns, min/max, distinct counts.
   - Infer grains and natural keys.
   - Propose human-readable names and column descriptions.

2) **Document**
   - Draft a markdown data dictionary per table.
   - Add your best guess of PK/FK (call out uncertainty).

3) **Visualise**
   - Ask an AI tool to generate DBML from your doc and render a diagram.

4) **Debrief**
   - Note 3 places AI was helpful.
   - Note 2 places AI hallucinated or needed validation.


------
What we know about the Order Management System source

## tables

### orders
- ord_id: VARCHAR
- ord_ts: TIMESTAMP
- ord_sts_cd: VARCHAR
- cust_ref: VARCHAR
- bill_ccy_cd: VARCHAR
- bill_amt: DECIMAL(12,2)
- ship_addr_ref: VARCHAR
- src_cd: VARCHAR
- promo_ref: VARCHAR
- gft_msg_txt: VARCHAR
- upd_ts: TIMESTAMP
- row_op: VARCHAR        -- 'I'|'U'|'D'
- row_ver: INTEGER

### order_lines
- ord_id: VARCHAR
- ln_id: INTEGER
- sku_ref: VARCHAR
- qty_ord: INTEGER
- unit_amt: DECIMAL(12,2)
- ln_disc_amt: DECIMAL(12,2)
- tax_amt: DECIMAL(12,2)
- cost_amt: DECIMAL(12,2)
- ln_sts_cd: VARCHAR
- upd_ts: TIMESTAMP
- row_op: VARCHAR
- row_ver: INTEGER

### shipments
- shp_id: VARCHAR
- ord_id: VARCHAR
- ln_id: INTEGER
- dc_cd: VARCHAR
- carr_cd: VARCHAR
- carr_svc_cd: VARCHAR
- ship_ctry_iso: VARCHAR
- ship_fee_amt: DECIMAL(12,2)
- shp_ts: TIMESTAMP
- deliv_ts: TIMESTAMP
- promised_dt: DATE
- shp_trk_id: VARCHAR
- shp_sts_cd: VARCHAR
- upd_ts: TIMESTAMP
- row_op: VARCHAR
- row_ver: INTEGER

### returns
- rtn_id: VARCHAR
- ord_id: VARCHAR
- ln_id: INTEGER
- qty_rtn: INTEGER
- rtn_rs_cd: VARCHAR
- rtn_amt: DECIMAL(12,2)
- rtn_ts: TIMESTAMP
- upd_ts: TIMESTAMP
- row_op: VARCHAR
- row_ver: INTEGER


