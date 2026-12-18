"""Fixed-detector exploratory benchmark on annotated MIT-BIH ECG excerpts."""
import json
import numpy as np
from main import detect_peaks

RECORDS=("100","101","103","105","109","111","118","200")
BEATS=set("N L R B A a J S V r F e j n E / f Q ?".split())
SECONDS=120

def match(reference, predicted, tolerance):
    """Sorted one-to-one temporal matching; never reuse a reference beat."""
    ref=np.sort(np.asarray(reference)); pred=np.sort(np.asarray(predicted))
    i=j=0; errors=[]
    while i<len(ref) and j<len(pred):
        delta=int(pred[j])-int(ref[i])
        if delta < -tolerance: j+=1
        elif delta > tolerance: i+=1
        else:
            errors.append(abs(delta)); i+=1; j+=1
    return len(errors), len(pred)-len(errors), len(ref)-len(errors), errors

def summarize(tp,fp,fn):
    return {"tp":tp,"fp":fp,"fn":fn,"sensitivity":tp/(tp+fn) if tp+fn else None,
            "positive_predictive_value":tp/(tp+fp) if tp+fp else None,
            "f1":2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None}

def run():
    import wfdb
    results=[]
    for name in RECORDS:
        rec=wfdb.rdrecord(name,pn_dir="mitdb/1.0.0",sampto=360*SECONDS)
        ann=wfdb.rdann(name,"atr",pn_dir="mitdb/1.0.0",sampto=360*SECONDS)
        fs=rec.fs
        if fs!=360 or rec.p_signal.shape[0]!=360*SECONDS or "MLII" not in rec.sig_name:
            raise ValueError("Unexpected source record "+name)
        channel=rec.sig_name.index("MLII")
        if rec.units[channel]!="mV": raise ValueError("Unexpected ECG units")
        pred=detect_peaks(rec.p_signal[:,channel],fs)
        refs=np.array([s for s,b in zip(ann.sample,ann.symbol) if b in BEATS],dtype=int)
        tp,fp,fn,errors=match(refs,pred,int(round(.15*fs)))
        results.append({"record":name,"lead":"MLII","reference_beats":len(refs),**summarize(tp,fp,fn),
                        "mean_absolute_matched_error_ms":float(np.mean(errors)*1000/fs) if errors else None})
    total=summarize(*(sum(r[k] for r in results) for k in ("tp","fp","fn")))
    return {"dataset":"MIT-BIH Arrhythmia Database 1.0.0","record_seconds":SECONDS,
            "tolerance_ms":150,"detector":"unchanged positive-peak filter, fixed 0.4 mV prominence",
            "records":results,"aggregate":total,
            "scope":"Exploratory fixed excerpts, not full database or clinical validation; no arrhythmia diagnosis."}

if __name__=="__main__":
    print(json.dumps(run(),indent=2,allow_nan=False))
