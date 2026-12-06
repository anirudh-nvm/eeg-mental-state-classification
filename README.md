# EEG Mental State Classification

Classifying **relaxed / neutral / focused** mental states from a low-cost, single-channel EEG (ESP32 + BioAmp EXG Pill). The full pipeline runs from live signal acquisition to features, model comparison and real-time prediction, and it is evaluated on **people the model has never seen**.

## Results

Leave-One-Subject-Out (LOSO) cross-validation on 4 subjects: each model is trained on 3 people and tested on the 4th, rotating through every subject.

| Task | Chance | Random Forest | SVM (RBF) | Logistic Regression |
|---|---|---|---|---|
| 3-class (relaxed / neutral / focused) | 33.3% | 43.9% | 43.5% | **45.2%** |
| 2-class (focused / relaxed) | 50.0% | 64.4% | 69.4% | **72.4%** |

![Model comparison](images/model_comparison.png)

- All models beat chance on new subjects. Telling *neutral* apart is the hardest part.
- The simplest model, Logistic Regression, generalises best across people. With little data and few features, simpler models overfit less.
- Accuracy varies a lot by person (52–94% for 2-class Logistic Regression), as expected with 4 subjects.

![Per-subject accuracy](images/per_subject_accuracy.png)

## Pipeline

```
ESP32 + BioAmp EXG Pill ──serial──▶ collect_data.py ──▶ data/raw/<subject>/<trial>.csv
                                                              │
                                    clean_and_combine.py ◀────┘  fix labels, drop unlabelled samples, anonymise IDs
                                              │
                                    build_features.py            3 s windows, 50% overlap
                                              │                  smoothing → DC removal → drift removal → FFT
                                              ▼                  relative θ/α/β power, α/β and θ/β ratios, variance
                              notebooks/model_comparison.ipynb   LOSO comparison of RF / SVM / Logistic Regression
                                              │
                                    train_final_model.py         fit chosen model on all subjects
                                              │
ESP32 ──serial──▶ realtime_classify.py                           live prediction every 1.5 s
```

`src/features.py` is shared by training and real-time code, so live signals are processed exactly as the training data was.

## Repository structure

```
├── src/
│   ├── config.py               # serial port, sampling rate, window size, frequency bands
│   ├── features.py             # preprocessing + band-power features (shared)
│   ├── collect_data.py         # record labelled EEG from the ESP32
│   ├── live_plot.py            # live signal view for checking electrode contact
│   ├── clean_and_combine.py    # merge trials, clean labels, anonymise subjects
│   ├── build_features.py       # windowing + feature extraction
│   ├── train_final_model.py    # train deployment model on all subjects
│   └── realtime_classify.py    # live classification
├── notebooks/
│   └── model_comparison.ipynb  # LOSO evaluation, charts, interpretation
├── images/
├── data/                       # not included, see data/README.md
└── requirements.txt
```

## Run it

```bash
pip install -r requirements.txt
cd src
python collect_data.py          # repeat per subject and trial
python clean_and_combine.py
python build_features.py
jupyter notebook ../notebooks/model_comparison.ipynb
python train_final_model.py --classes 2
python realtime_classify.py
```

Set `SERIAL_PORT` and `BAUD_RATE` in `src/config.py` to match your machine and ESP32 firmware.

## Limitations

- **4 subjects only.** Mean accuracies are indicative, and per-subject results vary widely.
- **Single-channel consumer hardware** at ~100 Hz, with self-labelled states.
- **No artifact rejection.** The most informative feature is signal variance, and the textbook alpha/beta pattern is weak in this data, so muscle or eye artifacts may contribute to the accuracy.
- Overlapping windows are correlated within a subject. LOSO keeps them from leaking between train and test.

## Data

The recordings are part of a paper in preparation and are not public yet. See [data/README.md](data/README.md).
