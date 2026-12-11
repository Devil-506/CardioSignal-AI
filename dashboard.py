import streamlit as st
import numpy as np
import pandas as pd
from scipy.signal import butter, sosfiltfilt, find_peaks
from main import ecg, analyze, experiment
import json

st.set_page_config(page_title="CardioSignal AI", page_icon="📈", layout="wide")
st.title("CardioSignal AI")
st.caption("SIGNAL LAB / SYNTHETIC ECG")
st.warning("Research demo only. Generated signals are not patient recordings; outputs are not diagnoses.")
with st.sidebar:
    st.header("Signal configuration")
    rhythm=st.radio("Generated pattern",["Regular","Irregular"])
    seed=st.number_input("Random seed",0,10000,42)
    seconds=st.slider("Duration (s)",5,30,20)
    st.caption("Sampling frequency: 250 Hz")
x=ecg(int(seed),rhythm=="Irregular",seconds=seconds)
fs=250
filtered=sosfiltfilt(butter(3,[.5,35],fs=fs,btype="bandpass",output="sos"),x)
peaks,_=find_peaks(filtered,distance=int(.35*fs),prominence=.4)
metrics=analyze(x,fs)
cols=st.columns(4)
for c,(name,value) in zip(cols,metrics.items()):
    c.metric(name.replace("_"," ").title(),f"{value:.1f}" if isinstance(value,float) else str(value))
frame=pd.DataFrame({"time_s":np.arange(len(x))/fs,"raw":x,"filtered":filtered})
st.subheader("Signal and QRS detections")
st.line_chart(frame.set_index("time_s"))
st.dataframe(pd.DataFrame({"peak_time_s":peaks/fs,"RR_ms":np.r_[np.nan,np.diff(peaks)/fs*1000]}))
st.download_button("Export generated signal CSV",frame.to_csv(index=False),"synthetic_ecg.csv","text/csv")
@st.cache_data
def run_experiment():
    return experiment()
if st.button("Evaluate synthetic classifier",type="primary"):
    st.session_state["report"]=run_experiment()
if "report" in st.session_state:
    st.header("Results")
    report=st.session_state["report"]
    st.metric("Held-out synthetic accuracy",f"{report['accuracy']:.1%}")
    st.dataframe(pd.DataFrame({k:v for k,v in report.items() if isinstance(v,dict)}).T)
    st.download_button("Export evaluation JSON",json.dumps(report,indent=2),"evaluation.json","application/json")
