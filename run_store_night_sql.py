from pathlib import Path
import duckdb

base = Path(__file__).resolve().parent
con = duckdb.connect()
sql = (base / "sql" / "10_store_night_calendar.sql").read_text()
sql = sql.replace("read_csv('stores.csv'", f"read_csv('{base / 'stores.csv'}'")
sql = sql.replace("read_csv('data/processed/cleaned_delivered_orders.csv'", f"read_csv('{base / 'data/processed/cleaned_delivered_orders.csv'}'")
print(con.execute(sql).fetchdf().to_string(index=False))
