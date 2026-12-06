"""Record labelled EEG from the ESP32 over serial.

Press r / n / f (then Enter) to mark the current state as relaxed / neutral / focused,
and q to stop and save. Samples recorded before the first label are saved as "none"
and dropped later by clean_and_combine.py.
"""
import csv
import threading

import serial

from config import BAUD_RATE, RAW_DIR, SERIAL_PORT

KEYS = {"r": "relaxed", "n": "neutral", "f": "focused"}


def main():
    subject = input("Subject ID (e.g. S5): ").strip()
    trial = input("Trial number: ").strip()

    out_dir = RAW_DIR / subject
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{subject}_trial{trial}.csv"

    state = {"label": "none", "running": True}

    def keyboard():
        while state["running"]:
            key = input().strip().lower()
            if key in KEYS:
                state["label"] = KEYS[key]
                print(f">>> {state['label'].upper()}")
            elif key == "q":
                state["running"] = False

    print("Controls: r = relaxed, n = neutral, f = focused, q = stop and save")
    threading.Thread(target=keyboard, daemon=True).start()

    with serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1) as ser, open(out_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["time", "value", "state"])
        while state["running"]:
            line = ser.readline().decode(errors="ignore").strip()
            parts = line.split(",")
            if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                writer.writerow([parts[0], parts[1], state["label"]])

    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
