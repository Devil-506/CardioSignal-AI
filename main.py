import numpy as np
from scipy.signal import butter, sosfiltfilt, find_peaks
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import json

def ecg(seed=0, irregular=False, fs=250, seconds=20):
    rng=np.random.default_rng(seed); t=np.arange(fs*seconds)/fs
    signal=.08*np.sin(2*np.pi*.3*t)+rng.normal(0,.025,len(t))
    beat=.6
    while beat<seconds-.4:
        for offset,amp,width in [(-.2,.12,.035),(-.045,-.12,.012),(0,1,.018),(.04,-.22,.014),(.25,.28,.065)]:
            signal+=amp*np.exp(-.5*((t-beat-offset)/width)**2)
        beat+=float(np.clip(rng.normal(.8,.19 if irregular else .025),.42,1.3))
    return signal

def detect_peaks(signal,fs=250):
    signal=np.asarray(signal,dtype=float)
    if not np.isfinite(fs) or fs<=80 or signal.ndim!=1 or len(signal)<fs*3:
        raise ValueError('Need a one-dimensional signal, at least 3 seconds, fs > 80 Hz')
    if not np.isfinite(signal).all(): raise ValueError('Signal contains missing or non-finite samples')
    filtered=sosfiltfilt(butter(3,[.5,35],fs=fs,btype='bandpass',output='sos'),signal)
    if not np.isfinite(filtered).all(): raise ValueError('Non-finite filtered signal')
    peaks,_=find_peaks(filtered,distance=int(.35*fs),prominence=.4)
    return peaks

def analyze(signal,fs=250):
    peaks=detect_peaks(signal,fs)
    rr=np.diff(peaks)/fs
    if len(rr)<2: raise ValueError('Not enough detected beats')
    return {'heart_rate_bpm':float(60/rr.mean()),'sdnn_ms':float(rr.std(ddof=1)*1000),'rmssd_ms':float(np.sqrt(np.mean(np.diff(rr)**2))*1000),'beat_count':len(peaks)}

def experiment():
    X=[];y=[]
    for seed in range(120):
        v=analyze(ecg(seed,seed%2==1));X.append(list(v.values()));y.append(seed%2)
    a,b,c,d=train_test_split(X,y,test_size=.25,random_state=42,stratify=y)
    model=RandomForestClassifier(n_estimators=80,random_state=42).fit(a,c)
    return classification_report(d,model.predict(b),target_names=['regular synthetic','irregular synthetic'],output_dict=True,zero_division=0)
if __name__=='__main__':
    print(json.dumps({'sample':analyze(ecg()),'synthetic_test':experiment()},indent=2))
