"""Build a tidy DuckDB warehouse from the raw RetailRocket CSVs.

Creates analytics-ready tables:
  - events            : one row per visitor event, with a real timestamp
  - item_category     : latest categoryid observed per item (from item_properties)
  - category_tree     : category -> parent hierarchy

The DuckDB file (data/retailrocket.duckdb) is rebuilt idempotently.
"""
from __future__ import annotations

from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DB_PATH = ROOT / "data" / "retailrocket.duckdb"


def build() -> None:
    con = duckdb.connect(str(DB_PATH))

    con.execute(
        f"""
        CREATE OR REPLACE TABLE events AS
        SELECT
            visitorid,
            event,
            itemid,
            transactionid,
            timestamp                       AS event_ms,
            to_timestamp(timestamp / 1000)  AS event_ts
        FROM read_csv_auto('{RAW / "events.csv"}');
        """
    )

    con.execute(
        f"""
        CREATE OR REPLACE TABLE category_tree AS
        SELECT categoryid, parentid
        FROM read_csv_auto('{RAW / "category_tree.csv"}');
        """
    )

    # item -> category: item_properties is a slowly-changing log; keep the most
    # recent categoryid per item. Only build it if the property files exist.
    has_props = (RAW / "item_properties_part1.csv").exists()
    if has_props:
        con.execute(
            f"""
            CREATE OR REPLACE TABLE item_category AS
            WITH props AS (
                SELECT itemid, value AS categoryid, timestamp,
                       row_number() OVER (
                           PARTITION BY itemid ORDER BY timestamp DESC
                       ) AS rn
                FROM read_csv_auto([
                    '{RAW / "item_properties_part1.csv"}',
                    '{RAW / "item_properties_part2.csv"}'
                ])
                WHERE property = 'categoryid'
            )
            SELECT itemid, TRY_CAST(categoryid AS BIGINT) AS categoryid
            FROM props WHERE rn = 1;
            """
        )
    else:
        con.execute(
            "CREATE OR REPLACE TABLE item_category(itemid BIGINT, categoryid BIGINT);"
        )

    summary = con.sql(
        """
        SELECT 'events' AS tbl, count(*) AS rows FROM events
        UNION ALL SELECT 'item_category', count(*) FROM item_category
        UNION ALL SELECT 'category_tree', count(*) FROM category_tree
        """
    ).df()
    print(summary.to_string(index=False))
    print("\nDB written to", DB_PATH)
    con.close()


if __name__ == "__main__":
    build()
