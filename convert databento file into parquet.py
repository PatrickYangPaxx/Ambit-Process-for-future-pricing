from pathlib import Path
import databento as db

src = Path(r"D:\Project NEMESIS\Databento Download\DataBento_Trade_AllCMEproduct_25_12_06-26_12_06\GLBX-20261206-46F3LM5UPT")
out = Path(r"D:\Project NEMESIS\Databento Download\DataBento_Trade_AllCMEproduct_25_12_08-26_12_15_parquet")
out.mkdir(exist_ok=True)

dates = ["20251208", "20251209", "20251210", "20251211", "20251212", "20251214", "20251215"]

for date in dates:
    f = src / f"glbx-mdp3-{date}.trades.dbn.zst"
    df = db.DBNStore.from_file(f).to_df().reset_index()
    df = df.sort_values(["symbol", "ts_recv"])
    df.to_parquet(out / f"glbx-mdp3-{date}.parquet", index=False)