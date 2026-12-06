"""Slide a window over each (subject, trial, state) segment and extract band-power features."""
import pandas as pd

from config import CLEAN_PATH, FEATURES_PATH, STEP_SIZE, WINDOW_SIZE
from features import band_features


def main():
    df = pd.read_csv(CLEAN_PATH)
    rows = []
    for (subject, trial, state), group in df.groupby(["subject", "trial", "state"]):
        signal = group["value"].to_numpy()
        for start in range(0, len(signal) - WINDOW_SIZE, STEP_SIZE):
            feats = band_features(signal[start:start + WINDOW_SIZE])
            rows.append({**feats, "state": state, "subject": subject})

    features = pd.DataFrame(rows)
    features.to_csv(FEATURES_PATH, index=False)
    print(f"Saved {len(features)} windows to {FEATURES_PATH}")
    print(features.groupby(["subject", "state"]).size().unstack())


if __name__ == "__main__":
    main()
