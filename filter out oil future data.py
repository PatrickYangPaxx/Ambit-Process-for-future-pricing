from pathlib import Path
import duckdb

roots = ["CL", "QM", "MCL"]

src_dir = Path(r"D:\Project NEMESIS\Databento Download\DataBento_Trade_AllCMEproduct_25_12_08-26_12_15_parquet")
out_dir = Path(r"D:\Project NEMESIS\Databento Download\DataBento_Trade_CME_Oil_25_12_08-26_12_15_parquet")
out_dir.mkdir(exist_ok=True)

root_list = ", ".join(f"'{r}'" for r in roots)

for day in sorted(src_dir.glob("glbx-mdp3-*.parquet")):
    duckdb.sql(f"""
        COPY (
            SELECT *,
                   regexp_extract(symbol, '^([A-Z0-9]+?)[FGHJKMNQUVXZ][0-9]{{1,2}}( |-|$)', 1) AS root
            FROM '{day.as_posix()}'
            WHERE root IN ({root_list})
            ORDER BY symbol, ts_recv
        ) TO '{(out_dir / day.name).as_posix()}' (FORMAT parquet)
    """)
    print(f"done {day.name}")