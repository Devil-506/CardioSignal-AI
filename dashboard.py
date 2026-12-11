import streamlit as st
from portfolio_ui import intro,evidence_panel
from validation import evaluate as extended_evaluate
import numpy as np
import pandas as pd
import altair as alt
from scipy.signal import butter, sosfiltfilt, find_peaks
from main import ecg, analyze, experiment
import json

st.set_page_config(page_title="CardioSignal AI", page_icon="📈", layout="wide")
st.title("CardioSignal AI")
st.caption("SIGNAL LAB / SYNTHETIC ECG")
st.warning("Research demo only. Generated signals are not patient recordings; outputs are not diagnoses.")
intro("Physiological signal workstation","Generate ECG → filter and detect beats → evaluate and export")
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
window=st.slider("Visible signal duration (s)",2,min(8,seconds),min(8,seconds))
start=st.slider("Window start (s)",0,seconds-window,0) if seconds>window else 0
visible=frame[(frame.time_s>=start)&(frame.time_s<=start+window)]
long=visible.melt("time_s",var_name="trace",value_name="amplitude")
beat_frame=pd.DataFrame({"time_s":peaks/fs,"amplitude":filtered[peaks]})
beat_frame=beat_frame[(beat_frame.time_s>=start)&(beat_frame.time_s<=start+window)]
lines=alt.Chart(long).mark_line().encode(x=alt.X("time_s:Q",title="Time (s)"),y=alt.Y("amplitude:Q",title="Generated amplitude"),color=alt.Color("trace:N",scale=alt.Scale(domain=["raw","filtered"],range=["#94a3b8","#0d9488"])),tooltip=["time_s:Q","trace:N","amplitude:Q"])
dots=alt.Chart(beat_frame).mark_point(filled=True,color="#f59e0b",size=48).encode(x="time_s:Q",y="amplitude:Q",tooltip=["time_s:Q","amplitude:Q"])
st.altair_chart((lines+dots).properties(height=330),use_container_width=True)
st.caption("Amber markers identify detected QRS peaks. Windowing changes the display only.")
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

evidence_panel(extended_evaluate)
