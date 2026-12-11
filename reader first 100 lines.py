import databento as db
import struct
import zstandard as zstd

PATH = ("D:\\Project NEMESIS\\Databento Download\\DataBento_Trade_AllCMEproduct_25_12_06-26_12_06\\GLBX-20261206-46F3LM5UPT\\glbx-mdp3-20251207.trades.dbn.zst")

store = db.DBNStore.from_file(PATH)
first_100 = next(store.to_df(count=100))
first_100.to_csv("first_100_trades.csv")
