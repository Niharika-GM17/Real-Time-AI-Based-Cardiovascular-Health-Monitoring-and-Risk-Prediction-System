import time
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from cardioguard.generator import generate_reading
from cardioguard.model import train_model, predict_and_explain

st.set_page_config(page_title="CardioGuard", page_icon="❤️", layout="wide")
st.title("❤️ CardioGuard")
st.caption("Synthetic vital-sign monitoring and explainable-AI academic prototype.")
st.warning("All readings are simulated by Python, not collected from a wearable or patient. Outputs are experimental anomaly flags, not medical diagnoses.")

@st.cache_resource
def load_model():
    return train_model()
model=load_model()

with st.sidebar:
    st.header("Patient profile")
    age=st.number_input("Age (years)",1,110,25)
    gender=st.selectbox("Gender",["Female","Male","Other / Prefer not to say"])
    weight=st.number_input("Weight (kg)",1.0,300.0,55.0,step=0.5)
    st.divider()
    interval=st.slider("Update interval (seconds)",1,5,2)
    running=st.toggle("Start simulated monitoring",False)
    st.caption("Age, gender and weight are profile details only; the anomaly model uses generated vital-sign features.")

if "history" not in st.session_state: st.session_state.history=[]
if running:
    st.session_state.history.append(generate_reading())
    st.session_state.history=st.session_state.history[-120:]
    time.sleep(interval)
    st.rerun()

if not st.session_state.history:
    st.info("Enter the optional profile in the sidebar and switch on Start simulated monitoring.")
    st.stop()

r=st.session_state.history[-1]
st.subheader("Patient profile")
st.write(f"Age: **{age}** years · Gender: **{gender}** · Weight: **{weight:.1f} kg**")
a,b,c=st.columns(3)
a.metric("Heart rate",f"{r['heart_rate']} BPM")
b.metric("Blood pressure",f"{r['systolic_bp']}/{r['diastolic_bp']} mmHg")
c.metric("SpO₂",f"{r['spo2']}%")
st.subheader("ECG waveform")
fig=go.Figure(go.Scatter(y=r["ecg"],mode="lines",name="Synthetic ECG"))
fig.update_layout(height=260,margin=dict(l=10,r=10,t=15,b=10),xaxis_title="Sample",yaxis_title="Amplitude (a.u.)")
st.plotly_chart(fig,use_container_width=True)
pred,shap_values,note=predict_and_explain(model,r)
st.subheader("ML anomaly monitoring")
if pred: st.error("Unusual pattern detected by the experimental anomaly model.")
else: st.success("No unusual pattern detected by the experimental anomaly model.")
st.caption("This model learns a synthetic baseline; it does not diagnose disease or calculate clinical risk.")
st.subheader("SHAP explanation")
if shap_values is not None:
    st.bar_chart(shap_values.rename("SHAP contribution"))
    st.caption("Feature contributions to the model's anomaly score for this generated reading.")
else:
    st.info(note)
st.subheader("Recent readings")
df=pd.DataFrame([{k:v for k,v in x.items() if k!="ecg"} for x in st.session_state.history])
st.line_chart(df.set_index("timestamp")[["heart_rate","systolic_bp","diastolic_bp","spo2"]])
if st.button("Clear reading history"): st.session_state.history=[]
st.caption(f"Latest generated reading: {r['timestamp']}")
