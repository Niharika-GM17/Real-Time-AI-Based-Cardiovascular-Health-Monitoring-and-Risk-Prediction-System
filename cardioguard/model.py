import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
FEATURES=["heart_rate","systolic_bp","diastolic_bp","spo2","ecg_mean","ecg_std","ecg_peak_to_peak"]

def features(reading):
    ecg=np.asarray(reading["ecg"],dtype=float)
    return pd.DataFrame([[reading["heart_rate"],reading["systolic_bp"],reading["diastolic_bp"],
        reading["spo2"],ecg.mean(),ecg.std(),np.ptp(ecg)]],columns=FEATURES)

def train_model():
    from cardioguard.generator import generate_ecg
    rng=np.random.default_rng(2026); rows=[]
    for _ in range(1200):
        hr=int(np.clip(rng.normal(76,9),48,115))
        sbp=int(np.clip(rng.normal(119,10),90,150))
        dbp=int(np.clip(rng.normal(78,7),55,98))
        spo2=int(np.clip(rng.normal(97.5,0.9),94,100))
        ecg=np.asarray(generate_ecg(rng,hr))
        rows.append([hr,sbp,dbp,spo2,ecg.mean(),ecg.std(),np.ptp(ecg)])
    model=IsolationForest(n_estimators=120,contamination=0.08,random_state=42)
    model.fit(pd.DataFrame(rows,columns=FEATURES))
    return model

def predict_and_explain(model,reading):
    X=features(reading)
    prediction=int(model.predict(X)[0]==-1)
    try:
        import shap
        background=pd.DataFrame([[76,119,78,97.5,0.0,0.16,1.2]],columns=FEATURES)
        def score(arr):
            return -model.decision_function(pd.DataFrame(arr,columns=FEATURES))
        explainer=shap.KernelExplainer(score,background)
        values=np.asarray(explainer.shap_values(X,nsamples=40)).reshape(-1)
        return prediction,pd.Series(values,index=FEATURES).sort_values(key=np.abs,ascending=False),""
    except Exception as e:
        return prediction,None,f"SHAP unavailable: {type(e).__name__}: {e}. Prediction still works; resolve the Windows SHAP loading restriction to enable SHAP explanations."
