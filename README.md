# CardioSignal AI

[← Profil GitHub / GitHub profile](https://github.com/Devil-506)

Synthetic ECG generation, bandpass filtering, QRS detection and HRV analysis.

[![Tests](https://github.com/Devil-506/CardioSignal-AI/actions/workflows/tests.yml/badge.svg)](https://github.com/Devil-506/CardioSignal-AI/actions/workflows/tests.yml)

## How much ECG do we need to distinguish two generated rhythms?

At 250 Hz, shortening the window from 20 to 8 seconds reduced balanced accuracy from 100% to 97.5% on 40 paired synthetic traces per condition. That difference represents one extra error. The separate MIT-BIH experiment evaluates beat detection on recorded ECG, a different task.

[Validation results](docs/validation.json) · [Experiment code](validation.py) · [Core implementation](main.py)

![Raw and filtered synthetic ECG with detected beats marked in amber](docs/dashboard.png)

## Run the dashboard

From the repository root, use Python 3.11 or 3.12 in a virtual environment.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dashboard.txt
python -m streamlit run dashboard.py
```

On Windows PowerShell, activate with `.\.venv\Scripts\Activate.ps1`. Open the local URL printed by Streamlit and select **Evaluate synthetic classifier**. The dashboard uses synthetic inputs and needs no credentials.

## How it works

```mermaid
flowchart LR
    N0["Synthetic ECG"]
    N1["Bandpass filter"]
    N2["QRS and RR features"]
    N3["Classifier and evidence"]
    N0 --> N1 --> N2 --> N3
```

Synthetic ECG → Butterworth bandpass → QRS peaks → RR intervals → SDNN/RMSSD → random forest. Held-out split by synthetic trace. Labels represent simulated patterns, not clinical diagnoses. Real ECG requires validated detection and patient-wise evaluation.

## Compare your run with the published results

Open **Engineering evidence** to inspect the saved measurements. Select **Run extended validation** to calculate a fresh set under the same conditions. The table shows both runs and their signed differences. Select **Export measurements CSV** to save the comparison. Measurements may vary by machine and library version.

## Reproduce the validation

Train on 120 traces, test on 40 independently seeded traces under four sampling/window conditions. Compare balanced accuracy, confusion matrices and class-wise results. Changing sampling and window length may affect beat-count features; these stress tests document that sensitivity. No real ECG or clinical validation.

```bash
python -m unittest -v
python -m unittest dashboard_checks -v
python validation.py
```

The [saved report](docs/validation.json) comes from a local run with Python 3.12.14 on x86-64 Linux. Results can vary with hardware and library versions. The screenshot shows the interactive demo, which can use different settings from the validation script.

## Public dataset benchmark: MIT-BIH Arrhythmia Database (PhysioNet)

Moody & Mark (2005), MIT-BIH Arrhythmia Database v1.0.0, https://doi.org/10.13026/C2F305 (ODC Attribution 1.0). Original publication: Moody & Mark, IEEE EMB 20(3), 45–50 (2001). Fixed 10-record exploratory beat-detection benchmark, independent of the synthetic classifier. Download through WFDB or pass --root to local records. No raw ECG is committed or uploaded.

```bash
python -m pip install -r requirements-public.txt
python public_benchmark.py
```

The separate [public benchmark workflow](https://github.com/Devil-506/CardioSignal-AI/actions/workflows/public-benchmark.yml) downloads public data as needed and publishes only aggregate metrics and dependency versions. The interactive dashboard still uses synthetic data. Raw datasets remain outside version control.

## Recorded ECG benchmark (18 December 2026)

A fixed detector was evaluated on eight 120-second MLII excerpts from MIT-BIH Arrhythmia Database 1.0.0 (PhysioNet, https://doi.org/10.13026/C2F305). One-to-one temporal matching at ±150 ms produced 1,171 true positives, 54 false positives and 53 false negatives: sensitivity **95.67%**, positive predictive value **95.59%**, F1 **95.63%**. The result covers 16 minutes and 1,224 annotated beats, not the full database. It does not assess arrhythmia classification or clinical performance.

[Per-record results](docs/recorded-ecg-2026-12-18.json) · [CI execution](https://github.com/Devil-506/CardioSignal-AI/actions/runs/50270379223)

Reproduce with `pip install -r requirements-recorded.txt` and `python recorded_benchmark.py`. Public signals are fetched at runtime and not committed.

## External ECG validation: INCART

Without adjusting the existing detector, the first 120 seconds of every fifth record (I01–I71) from [INCART 1.0.0](https://physionet.org/content/incartdb/1.0.0/) were evaluated using lead II at 257 Hz. This independent database contains recordings from a different source than MIT-BIH. The 15 selected excerpts total 30 minutes, with possible shared original Holter recordings.

Sensitivity **97.47%**, PPV **93.74%**, F1 **95.57%**; 2200 true positives, 147 false positives, 57 false negatives. This is external algorithm validation, not independent patient-level or clinical validation. No test-based parameter tuning.

[Complete report](docs/external-incart-2026-12-18.json) · [CI execution](https://github.com/Devil-506/CardioSignal-AI/actions/runs/50323906017)

## Scope and development

This educational prototype was developed with AI assistance. It has no clinical validation and should never guide patient care or safety-critical decisions. See the [security notes](SECURITY.md).

To run the dashboard in Docker, build with `docker build -f Dockerfile.dashboard -t medtech-dashboard .` and start with `docker run --rm -p 127.0.0.1:8501:8501 medtech-dashboard`. Open http://127.0.0.1:8501.
