"""Train the deployment model on ALL subjects and save it for real-time use.

Model choice comes from the leave-one-subject-out comparison in
notebooks/model_comparison.ipynb. This script does no evaluation: LOSO
accuracy is the honest estimate of how it performs on a new person.

Usage: python train_final_model.py [--classes 2|3]
"""
import argparse

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from config import FEATURES_PATH, MODEL_PATH
from features import FEATURE_NAMES


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--classes", type=int, choices=[2, 3], default=2)
    args = parser.parse_args()

    df = pd.read_csv(FEATURES_PATH)
    if args.classes == 2:
        df = df[df["state"].isin(["focused", "relaxed"])]

    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    model.fit(df[FEATURE_NAMES], df["state"])

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "features": FEATURE_NAMES}, MODEL_PATH)
    print(f"Trained {args.classes}-class model on {len(df)} windows from "
          f"{df['subject'].nunique()} subjects -> {MODEL_PATH}")


if __name__ == "__main__":
    main()
