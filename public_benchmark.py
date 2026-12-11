import argparse,json
import numpy as np
from scipy.signal import butter,sosfiltfilt,find_peaks

BEATS=set("NLRBAaJSVFrjeEnf/Q?")
RECORDS=["100","101","103","105","106","108","109","112","113","115"]
def match(reference,predicted,tolerance):
    a=sorted(map(int,reference));b=sorted(map(int,predicted));i=j=tp=0
    while i<len(a) and j<len(b):
        d=b[j]-a[i]
        if abs(d)<=tolerance:tp+=1;i+=1;j+=1
        elif d<0:j+=1
        else:i+=1
    return tp,len(b)-tp,len(a)-tp
def scores(tp,fp,fn):
    return {"tp":tp,"fp":fp,"fn":fn,"sensitivity":tp/(tp+fn) if tp+fn else None,"precision":tp/(tp+fp) if tp+fp else None,"f1":2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None}
def detect(x,fs):
    x=np.asarray(x,dtype=float)
    if x.ndim!=1 or len(x)<3*fs or not np.isfinite(x).all():raise ValueError("Invalid signal")
    filtered=sosfiltfilt(butter(3,[5,35],fs=fs,btype="bandpass",output="sos"),x)
    envelope=np.abs(filtered)
    threshold=max(.08,float(np.percentile(envelope,95))*.65)
    return find_peaks(envelope,distance=int(.25*fs),prominence=threshold)[0]
def run(root=None):
    import wfdb
    from pathlib import Path
    reports=[]
    for name in RECORDS:
        args={"pn_dir":"mitdb/1.0.0"} if root is None else {}
        path=name if root is None else str(Path(root)/name)
        rec=wfdb.rdrecord(path,**args)
        ann=wfdb.rdann(path,"atr",**args)
        fs=int(rec.fs);channel=rec.sig_name.index("MLII") if "MLII" in rec.sig_name else 0
        margin=2*fs
        reference=[int(t) for t,s in zip(ann.sample,ann.symbol) if s in BEATS and margin<=t<rec.sig_len-margin]
        peaks=detect(rec.p_signal[:,channel],fs)
        peaks=peaks[(peaks>=margin)&(peaks<rec.sig_len-margin)]
        counts=match(reference,peaks,round(.15*fs))
        reports.append({"record":name,"lead":rec.sig_name[channel],"sampling_hz":fs,**scores(*counts)})
    totals=[sum(r[k] for r in reports) for k in ("tp","fp","fn")]
    return {"dataset":"MIT-BIH 1.0.0","scope":"fixed ten-record exploratory subset, 150 ms one-to-one tolerance, first/last 2 s excluded","aggregate":scores(*totals),"records":reports,"limitation":"QRS detection only; not clinical arrhythmia classification. No tuning on this subset should be called independent validation."}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--root");a=p.parse_args()
    print(json.dumps(run(a.root),indent=2,allow_nan=False))
