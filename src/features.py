"""Signal preprocessing and band-power features.

Used by both offline feature building and real-time classification, so training
and live prediction always process signals the same way.
"""
import numpy as np

from config import BANDS, FS

FEATURE_NAMES = [
    "alpha_rel",
    "beta_rel",
    "alpha_beta",
    "theta_beta",
    "variance",
    "alpha_minus_beta",
]
# theta_rel is also computed and saved, but it is left out of FEATURE_NAMES because
# theta_rel = 1 - alpha_rel - beta_rel: it adds no new information to the models.
ALL_FEATURES = ["theta_rel"] + FEATURE_NAMES


def preprocess(window):
    """Smooth, remove DC offset, then remove slow drift."""
    window = np.convolve(window, np.ones(5) / 5, mode="same")
    window = window - np.mean(window)
    window = window - np.convolve(window, np.ones(50) / 50, mode="same")
    return window


def band_features(window, fs=FS):
    """Return a dict of relative band powers and ratios for one window of raw samples."""
    window = preprocess(np.asarray(window, dtype=float))

    fft_vals = np.abs(np.fft.fft(window))
    freqs = np.fft.fftfreq(len(window), d=1 / fs)
    positive = freqs > 0
    freqs, fft_vals = freqs[positive], fft_vals[positive]

    power = {
        name: np.sum(fft_vals[(freqs >= lo) & (freqs <= hi)])
        for name, (lo, hi) in BANDS.items()
    }
    total = sum(power.values()) + 1e-6
    theta, alpha, beta = power["theta"], power["alpha"], power["beta"]

    return {
        "theta_rel": theta / total,
        "alpha_rel": alpha / total,
        "beta_rel": beta / total,
        "alpha_beta": alpha / (beta + 1e-6),
        "theta_beta": theta / (beta + 1e-6),
        "variance": np.var(window),
        "alpha_minus_beta": (alpha - beta) / total,
    }
