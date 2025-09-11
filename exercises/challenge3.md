# Designing a Dimensional Model with AI assistance

# Design the Elfriches Dimensional Model

Welcome to the fun part: we’re going to design a **logical dimensional schema** for Elfriches’ analytics mart. You’ve got multiple messy source systems, and you’ll be using AI tools (ChatGPT, Gemini, Cursor) as helpers.

---

## Business context

Elfriches’ trading & merchandising team wants **one place** to answer questions like:

* “What’s net revenue and margin by category, brand, week?”
* “Which campaigns are driving first-order vs repeat?”
* “Where are shipments late?”
* “What’s the payment success rate?”

Your goal is to propose a **Kimball-style star schema** that makes those queries simple and performant.

---

## Your toolkit

* **Source systems:** OMS (orders, lines, shipments, returns), CRM (customers), PIM (products/categories), Payments, Web events, Fulfilment, Reference tables.
* **AI assistants:** to brainstorm grain definitions, surrogate keys, SCD handling, and to draft DBML diagrams or markdown docs.
* **Your judgement:** validate AI’s guesses, simplify where necessary (we only have 2h!).

---

## Tasks

1. **Identify facts & grains**

   * Start with `fct_order_line` as the anchor.
   * Add supporting facts (`fct_payment`, `fct_shipment`, `fct_inventory_snapshot` optional).
   * Define the **grain** (row meaning) and key measures for each fact.
   * *AI hint:* “Propose a fact table design for order lines with grain, surrogate keys, measures, and handling of late-arriving updates.”

2. **Define dimensions**

   * Customer, Product, Category, Channel, Promo, Payment Method, Date, DC, Carrier, Address.
   * Decide which are SCD2 (track changes over time) vs SCD1.
   * *AI hint:* “Draft a dimension schema for product/category with SCD2 handling and surrogate keys.”

3. **Conformed dimensions**

   * Identify where the same dimension must be shared (e.g., `dim_date`, `dim_customer`, `dim_product`).
   * *AI hint:* “Which dimensions should be conformed across facts in a retail star schema?”

4. **Document your model**

   * Capture in Markdown or DBML:

     * Fact tables with grain + keys + measures.
     * Dimension tables with attributes and change tracking.
   * Bonus: ask AI to generate a DBML diagram.

---

## Deliverables

* A **logical star schema** (Markdown or DBML) with:

  * At least `fct_order_line` fact table fully defined.
  * 4–6 conformed dimensions fleshed out.
* A **short rationale** (a few bullets):

  * Why you picked these grains.
  * Which dims you made SCD2 and why.
  * Where AI helped / where it struggled.

---

## Stretch ideas (if time permits)

* Add `fct_payment` and `fct_shipment` with surrogate keys.
* Define slowly changing attributes for `dim_customer` and `dim_category`.
* Add data quality tests you’d run in dbt (unique keys, referential integrity, non-negative amounts).
* Consider how web sessions map to `dim_channel`.

---

⏱️ **Timebox:** \~35 min for group work + 10 min demo/discussion.
🎯 **Success =** a star schema you’d be confident handing to a BI developer.

---

Would you like me to also draft a **reference solution schema** (the “expected logical star” you can compare teams against), similar to how we did with the OMS truth doc?
