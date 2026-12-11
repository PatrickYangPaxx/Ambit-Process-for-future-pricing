from pathlib import Path
import duckdb

roots = ["CL", "NG", "MCL", "LNE", "HO", "RB", "LO", "CLT", "NGT", "BZ", "MNG",
         "HOT", "ML1", "RBT", "QM", "WL2", "BZT", "QG", "NL2", "ON", "HH", "DC"]

day = "D:/Project NEMESIS/trades_parquet/glbx-mdp3-20251208.parquet"
out_dir = Path(r"D:\Project NEMESIS\energy_trades")
out_dir.mkdir(exist_ok=True)

duckdb.sql(f"""
    COPY (
        SELECT *,
               regexp_extract(symbol, '^([A-Z0-9]+?)[FGHJKMNQUVXZ][0-9]{{1,2}}( |-|$)', 1) AS root
        FROM '{day}'
        WHERE root IN {tuple(roots)}
        ORDER BY symbol, ts_recv
    ) TO '{out_dir.as_posix()}/glbx-mdp3-20251208.parquet' (FORMAT parquet)
""")