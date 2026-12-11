import duckdb

energy = "D:/Project NEMESIS/energy_trades/*.parquet"

clf6 = duckdb.sql(f"""
    SELECT * FROM '{energy}'
    WHERE symbol = 'CLF6'
    ORDER BY ts_recv
""").df()

print(duckdb.sql(f"""
    SELECT symbol, count(*) AS trades, sum(size) AS volume
    FROM '{energy}'
    WHERE root = 'CL' AND symbol NOT LIKE '%-%'
    GROUP BY symbol ORDER BY trades DESC
"""))