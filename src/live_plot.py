"""Plot the raw EEG signal live, to check electrode contact before recording."""
from collections import deque

import matplotlib.pyplot as plt
import numpy as np
import serial

from config import BAUD_RATE, FS, SERIAL_PORT

BUFFER_SIZE = 500  # 5 s on screen


def main():
    data = deque([0] * BUFFER_SIZE, maxlen=BUFFER_SIZE)
    x = np.arange(BUFFER_SIZE) / FS

    plt.ion()
    fig, ax = plt.subplots()
    (line,) = ax.plot(x, data)
    ax.set_xlim(0, BUFFER_SIZE / FS)
    ax.set_ylim(0, 4095)  # 12-bit ESP32 ADC
    ax.set_title("Live EEG signal")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("ADC value")

    with serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1) as ser:
        while plt.fignum_exists(fig.number):
            parts = ser.readline().decode(errors="ignore").strip().split(",")
            if len(parts) == 2 and parts[1].isdigit() and 0 <= int(parts[1]) <= 4095:
                data.append(int(parts[1]))
                line.set_ydata(data)
                plt.pause(0.001)


if __name__ == "__main__":
    main()
