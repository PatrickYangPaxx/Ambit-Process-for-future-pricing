from pathlib import Path
import databento as db
import pandas as pd

src = Path(r"D:\Project NEMESIS\Databento Download\DataBento_Trade_AllCMEproduct_25_12_06-26_12_06\GLBX-20261206-46F3LM5UPT")
out = Path(r"D:\Project NEMESIS\Databento Download\DataBento_Trade_CME_Oil_25_12_06-26_12_06_clean")
out.mkdir(exist_ok=True)

# outrights only: calendar spreads (CLF6-CLG6) and options (with a space) are dropped
OUTRIGHT = r"^(CL|QM|MCL)([FGHJKMNQUVXZ])(\d)$"
MONTHS = {c: i + 1 for i, c in enumerate("FGHJKMNQUVXZ")}
F_BAD_TS_RECV = 1 << 3
MAX_JUMP = 0.03


def clean(df):
    n_raw = len(df)
    parts = df["symbol"].str.extract(OUTRIGHT)
    df = df[parts[0].notna()].copy()
    parts = parts.loc[df.index]

    df["root"] = parts[0]
    # single year digit: fine while every listed contract is 2020-2029
    df["expiry"] = (2020 + parts[2].astype(int)) * 100 + parts[1].map(MONTHS)

    df = df[(df["price"] > 0) & (df["size"] > 0)]
    df = df[(df["flags"] & F_BAD_TS_RECV) == 0]
    df = df[df["ts_recv"] >= df["ts_event"]]
    df = df.drop_duplicates()
    df = df.sort_values(["symbol", "ts_event", "sequence"])

    # fat-finger / bad ticks: compare each trade to the symbol's local median
    median = df.groupby("symbol")["price"].transform(
        lambda p: p.rolling(51, center=True, min_periods=1).median()
    )
    df = df[(df["price"] / median - 1).abs() <= MAX_JUMP]

    # 1 = front month, 2 = second month, ... among contracts that traded that day
    df["nearby"] = df.groupby("root")["expiry"].rank(method="dense").astype(int)

    return df.reset_index(drop=True), n_raw


for f in sorted(src.glob("glbx-mdp3-*.trades.dbn.zst")):
    date = f.name.split("-")[2].split(".")[0]
    target = out / f"oil-{date}.parquet"
    if target.exists():
        continue

    chunks = []
    n_raw = 0
    for chunk in db.DBNStore.from_file(f).to_df(count=2_000_000):
        chunk = chunk.reset_index()
        n_raw += len(chunk)
        chunks.append(chunk[chunk["symbol"].str.match(r"^(CL|QM|MCL)", na=False)])

    if not chunks:
        continue
    oil, n_oil_raw = clean(pd.concat(chunks, ignore_index=True))
    oil.to_parquet(target, index=False)
    print(f"{date}  all CME {n_raw:>10,}  oil raw {n_oil_raw:>8,}  oil clean {len(oil):>8,}")
