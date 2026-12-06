"""Classify mental state live from the ESP32 stream, one prediction every 1.5 s.

Run train_final_model.py first.
"""
import joblib
import pandas as pd
import serial

from config import BAUD_RATE, MODEL_PATH, SERIAL_PORT, STEP_SIZE, WINDOW_SIZE
from features import band_features


def main():
    bundle = joblib.load(MODEL_PATH)
    model, feature_names = bundle["model"], bundle["features"]
    print(f"Loaded model; classes: {list(model.classes_)}")

    buffer = []
    with serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1) as ser:
        print("Streaming... (Ctrl+C to stop)")
        while True:
            parts = ser.readline().decode(errors="ignore").strip().split(",")
            if len(parts) != 2 or not parts[1].isdigit():
                continue
            buffer.append(int(parts[1]))

            if len(buffer) >= WINDOW_SIZE:
                feats = band_features(buffer[-WINDOW_SIZE:])
                x = pd.DataFrame([feats])[feature_names]
                probs = model.predict_proba(x)[0]
                best = probs.argmax()
                print(f"{model.classes_[best]:>8}  ({probs[best]:.0%})")
                buffer = buffer[STEP_SIZE:]


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped.")
