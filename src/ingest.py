from datetime import datetime

import pandas as pd

from config import RAW


def ingest(source_dir):
    load_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    counts = {}
    for csv in sorted(source_dir.glob("*.csv")):
        df = pd.read_csv(csv)
        df["load_id"] = load_id
        folder = RAW / csv.stem
        folder.mkdir(parents=True, exist_ok=True)
        df.to_parquet(folder / f"{load_id}.parquet", index=False)
        counts[csv.stem] = len(df)
    return load_id, counts


def read_raw(source, load_id):
    return pd.read_parquet(RAW / source / f"{load_id}.parquet")
