"""External fixed-detector validation on an independent annotated database.
No parameter tuning, no raw signal publication, no diagnostic classification.
"""
import json
import numpy as np
from main import detect_peaks
from recorded_benchmark import BEATS, match, summarize

RECORDS=tuple(f"I{i:02d}" for i in range(1,76,5))
SECONDS=120

def run():
    import wfdb
    rows=[]
    for name in RECORDS:
        rec=wfdb.rdrecord(name,pn_dir="incartdb/1.0.0",sampto=257*SECONDS)
        ann=wfdb.rdann(name,"atr",pn_dir="incartdb/1.0.0",sampto=257*SECONDS)
        if rec.fs!=257 or len(rec.p_signal)!=257*SECONDS or "II" not in rec.sig_name:
            raise ValueError("Unexpected record format: "+name)
        channel=rec.sig_name.index("II")
        if rec.units[channel]!="mV":raise ValueError("Unexpected signal units: "+name)
        pred=detect_peaks(rec.p_signal[:,channel],rec.fs)
        refs=np.array([s for s,b in zip(ann.sample,ann.symbol) if b in BEATS],dtype=int)
        tp,fp,fn,err=match(refs,pred,round(.15*rec.fs))
        rows.append({"record":name,"reference_beats":len(refs),**summarize(tp,fp,fn),
                     "matched_mean_absolute_error_ms":float(np.mean(err)*1000/rec.fs) if err else None})
    return {"dataset":"St Petersburg INCART 12-lead Arrhythmia Database 1.0.0",
            "source":"https://physionet.org/content/incartdb/1.0.0/",
            "sampling_hz":257,"lead":"II","duration_seconds_per_record":SECONDS,
            "record_selection":"Every fifth record, I01 through I71, first 120 seconds; fixed in advance",
            "detector":"Existing unchanged bandpass and positive-peak 0.4 mV prominence",
            "tolerance_ms":150,"records":rows,
            "aggregate":summarize(*(sum(r[k] for r in rows) for k in ("tp","fp","fn"))),
            "scope":"External database, not independent patient counts: excerpts may come from shared original Holter records. No clinical validation."}

if __name__=="__main__":
    print(json.dumps(run(),indent=2,allow_nan=False))
