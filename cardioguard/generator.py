from datetime import datetime
import numpy as np

def generate_ecg(rng, heart_rate, n=250):
    # Stylized ECG-like trace for software demonstration, not a clinical ECG.
    t=np.linspace(0,5,n,endpoint=False)
    y=0.02*rng.normal(size=n)
    period=60.0/max(heart_rate,35)
    for beat in np.arange(0.5,5,period):
        y+=0.10*np.exp(-0.5*((t-(beat-0.16))/0.035)**2)
        y+=-0.12*np.exp(-0.5*((t-(beat-0.035))/0.012)**2)
        y+=1.0*np.exp(-0.5*((t-beat)/0.010)**2)
        y+=-0.25*np.exp(-0.5*((t-(beat+0.035))/0.015)**2)
        y+=0.28*np.exp(-0.5*((t-(beat+0.22))/0.065)**2)
    return np.round(y,4).tolist()

def generate_reading():
    rng=np.random.default_rng()
    hr=int(np.clip(rng.normal(76,9),48,125))
    sbp=int(np.clip(rng.normal(119,11),88,165))
    dbp=int(np.clip(rng.normal(78,8),52,105))
    spo2=int(np.clip(rng.normal(97.5,1.2),88,100))
    if rng.random()<0.08:
        k=rng.integers(0,4)
        if k==0: hr=int(rng.integers(125,151))
        elif k==1: sbp=int(rng.integers(165,191))
        elif k==2: dbp=int(rng.integers(105,121))
        else: spo2=int(rng.integers(85,91))
    return {"timestamp":datetime.now().strftime("%H:%M:%S"),"heart_rate":hr,
            "systolic_bp":sbp,"diastolic_bp":dbp,"spo2":spo2,
            "ecg":generate_ecg(rng,hr)}
