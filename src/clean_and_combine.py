"""Combine raw trial CSVs into one clean dataset with anonymised subject IDs.

Expects data/raw/<subject>/<trial>.csv with columns: time, value, state.
Subjects are renamed S1, S2, ... in alphabetical order of their folder names,
so no personal names reach the cleaned dataset.
"""
import pandas as pd

from config import CLEAN_PATH, RAW_DIR

LABEL_FIXES = {"relax": "relaxed"}


def load_trial(path):
    df = pd.read_csv(path, encoding="utf-8-sig")       # handles a hidden BOM
    df.columns = df.columns.str.strip().str.lower()
    if not {"time", "value", "state"}.issubset(df.columns):
        print(f"  skipped {path.name}: missing columns")
        return None
    df["state"] = df["state"].str.strip().str.lower().replace(LABEL_FIXES)
    return df[df["state"] != "none"]                    # drop unlabelled samples


def main():
    subject_dirs = sorted(p for p in RAW_DIR.iterdir() if p.is_dir())
    frames = []
    for i, subject_dir in enumerate(subject_dirs, start=1):
        subject_id = f"S{i}"
        for t, trial_path in enumerate(sorted(subject_dir.glob("*.csv")), start=1):
            df = load_trial(trial_path)
            if df is None:
                continue
            df["subject"] = subject_id
            df["trial"] = f"{subject_id}_T{t}"
            frames.append(df)
        print(f"{subject_id}: {sum(len(f) for f in frames if f['subject'].iat[0] == subject_id)} labelled samples")

    clean = pd.concat(frames, ignore_index=True)
    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(CLEAN_PATH, index=False)
    print(f"Saved {len(clean)} rows to {CLEAN_PATH}")


if __name__ == "__main__":
    main()
