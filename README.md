# CardioGuard Simulator

## Features
- Optional patient profile: age, gender, weight.
- Python continuously generates four signal types: heart rate, blood pressure (systolic/diastolic), SpO2 and an ECG-like waveform.
- Isolation Forest detects readings that differ from a generated baseline.
- SHAP KernelExplainer attempts to explain the anomaly score.

## Run on Windows
```powershell
python -m venv venv
.\\venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open http://localhost:8501

No Docker, Kafka, MySQL or Flask is required for this simplified standalone version.

## Important
All data is synthetic. The ECG trace is stylized, not a clinically realistic ECG. The model is trained on synthetic baseline data and flags deviations from that baseline. It is not a heart-disease predictor, clinical risk score or medical device. Age/gender/weight are displayed only and are not model inputs.

If Windows Application Control blocks SHAP's native extension, predictions still run but SHAP explanations will show an error. Do not describe another explanation method as SHAP.
