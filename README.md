# CardioSignal AI

Synthetic ECG generation, bandpass filtering, QRS detection and HRV analysis.

**Status:** Educational engineering prototype using synthetic data only. AI-assisted implementation; review before claiming independent authorship. Not clinically validated or suitable for patient care or safety-critical deployment.

## Quick start

```bash
python -m venv .venv
# Activate the environment, then:
python -m pip install -r requirements.txt
python main.py
python -m unittest -v
```

## Architecture and methods

Synthetic ECG → Butterworth bandpass → QRS peaks → RR intervals → SDNN/RMSSD → random forest. Held-out split by synthetic trace. Labels represent simulated patterns, not clinical diagnoses. Real ECG requires validated detection and patient-wise evaluation.

## Validation

Automated checks in test_main.py; CI uses Python 3.11. Synthetic experiments are not evidence of clinical performance.

## Next steps

Validate on appropriately licensed real-world data or hardware, document failure modes and verify security and performance. Never commit patient data or secrets.


## Interactive dashboard — ECG signal laboratory

Compare generated rhythms, inspect filtered ECG and detected beats, calculate RR metrics, and run a held-out synthetic classification experiment.

```bash
python -m pip install -r requirements-dashboard.txt
python -m streamlit run dashboard.py
```

Open the local URL printed by Streamlit (normally http://127.0.0.1:8501). Light/dark themes are available in Streamlit settings. No credentials or patient data are required. The dashboard uses the same computational functions as the CLI.

Run dashboard checks with `python -m unittest dashboard_checks -v`. CI runs both core and dashboard tests. No hosted deployment or clinical validation is claimed.

[![Tests](https://github.com/Devil-506/CardioSignal-AI/actions/workflows/tests.yml/badge.svg)](https://github.com/Devil-506/CardioSignal-AI/actions/workflows/tests.yml)
