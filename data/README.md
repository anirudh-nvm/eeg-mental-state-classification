# Data

The EEG recordings are not included in this repository yet: they are being used in a paper that is in preparation. They will be added after publication.

Expected layout for running the pipeline on your own recordings:

```
data/raw/<subject_id>/<subject_id>_trial<n>.csv
```

Each CSV has the columns `time` (ms), `value` (12-bit ADC reading) and `state` (`relaxed`, `neutral`, `focused`, or `none` before the first label). `collect_data.py` writes files in this format.
