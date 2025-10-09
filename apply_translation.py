#!/usr/bin/env python3
import argparse
import pandas as pd
from pathlib import Path

def main():
    ap = argparse.ArgumentParser(description="Apply EN translations to fullStationCode.csv")
    ap.add_argument("--full", default="fullStationCode.csv",
                    help="Path to fullStationCode.csv")
    ap.add_argument("--translations", default="translations.csv",
                    help="Path to translations.csv")
    ap.add_argument("--out", default="fullStationCode.csv",
                    help="Output CSV path")
    ap.add_argument("--strip", action="store_true",
                    help="Strip whitespace before matching (optional)")
    args = ap.parse_args()

    # 1) Load data
    full = pd.read_csv(args.full, dtype=str).fillna("")
    trans = pd.read_csv(args.translations, dtype=str).fillna("")

    # Basic column checks
    for col in ["region_code","line_code","station_code","name","name_en",
                "line","line_en","oper","oper_en","lat","lon",
                "station_id","oper_id","line_id"]:
        if col not in full.columns:
            raise ValueError(f"fullStationCode.csv missing column: {col}")
    for col in ["trans_id","lang","translation"]:
        if col not in trans.columns:
            raise ValueError(f"translations.csv missing column: {col}")

    # 1) Keep English only (delete ja)
    trans_en = trans[trans["lang"].str.lower() == "en"].copy()

    # Optional whitespace normalization
    if args.strip:
        full["name"] = full["name"].str.strip()
        full["name_en"] = full["name_en"].str.strip()
        trans_en["trans_id"] = trans_en["trans_id"].str.strip()
        trans_en["translation"] = trans_en["translation"].str.strip()

    # 2) Iterate translation rows and apply
    total_changed = 0
    for row in trans_en.itertuples(index=False):
        key = row.trans_id
        value = row.translation

        # 3) Scan entire fullStationCode for matches on 'name'
        mask = (full["name"] == key)
        changed = int(mask.sum())
        if changed > 0:
            full.loc[mask, "name_en"] = value
            total_changed += changed

        # concise log for this key
        # (even if 0, we still print to show coverage)
        print(f"{key} -> matched {changed} row(s)")

    print(f"TOTAL updated rows: {total_changed}")

    # Save out
    out_path = Path(args.out)
    full.to_csv(out_path, index=False)
    print(f"Saved: {out_path.resolve()}")

if __name__ == "__main__":
    main()
