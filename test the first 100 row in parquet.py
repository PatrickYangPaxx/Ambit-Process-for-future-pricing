import duckdb, pyarrow.parquet as pq
from pathlib import Path
import databento as db
import duckdb
import pyarrow.parquet as pq

src = Path(r"D:\Project NEMESIS\Databento Download\DataBento_Trade_AllCMEproduct_25_12_06-26_12_06\GLBX-20261206-46F3LM5UPT")
out = Path(r"D:\Project NEMESIS\trades_parquet")
dates = ["20251208", "20251209", "20251210", "20251211", "20251212", "20251214", "20251215"]

for date in dates:
    store = db.DBNStore.from_file(src / f"glbx-mdp3-{date}.trades.dbn.zst")
    n_dbn = sum(len(chunk) for chunk in store.to_ndarray(count=1_000_000))
    pq_file = f"{out.as_posix()}/glbx-mdp3-{date}.parquet"
    n_pq = duckdb.sql(f"SELECT count(*) FROM '{pq_file}'").fetchall()[0][0]
    print(date, n_dbn, n_pq, pq.read_schema(pq_file).field("ts_recv").type)

print(duckdb.sql(f"""
    SELECT count(*) AS total_rows,
           count(*) FILTER (WHERE symbol IS NULL) AS no_symbol,
           count(*) FILTER (WHERE price IS NULL OR isnan(price)) AS no_price,
           count(*) FILTER (WHERE symbol LIKE '0%') AS leading_zero,
           count(*) FILTER (WHERE ts_recv < ts_event) AS received_before_event
    FROM '{out.as_posix()}/*.parquet'
"""))

