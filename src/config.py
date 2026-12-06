"""Shared settings for acquisition, feature extraction and real-time classification."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"          # one sub-folder per subject, one CSV per trial
CLEAN_PATH = ROOT / "data" / "clean_dataset.csv"
FEATURES_PATH = ROOT / "data" / "features_dataset.csv"
MODEL_PATH = ROOT / "models" / "eeg_model.joblib"

# Hardware: ESP32 + BioAmp EXG Pill streaming "time_ms,adc_value" lines over USB serial
SERIAL_PORT = "/dev/cu.usbserial-0001"   # change for your machine
BAUD_RATE = 115200                       # must match Serial.begin() in the ESP32 firmware

# Signal processing
FS = 100            # Hz (ESP32 samples every 10 ms)
WINDOW_SIZE = 300   # samples = 3 s
STEP_SIZE = 150     # samples = 1.5 s (50% overlap)
BANDS = {"theta": (4, 7), "alpha": (8, 12), "beta": (13, 30)}

STATES = ["relaxed", "neutral", "focused"]
