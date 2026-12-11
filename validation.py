import numpy as np
from main import ecg,analyze
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import balanced_accuracy_score,confusion_matrix,classification_report

def features(seed,label,fs=250,seconds=20):
    return list(analyze(ecg(seed,bool(label),fs,seconds),fs).values())
def evaluate():
    # The same generator is used across splits, but random traces never overlap.
    train=[(features(i,i%2),i%2) for i in range(120)]
    X,y=zip(*train)
    model=RandomForestClassifier(n_estimators=80,random_state=42,n_jobs=1).fit(X,y)
    runs=[]
    for name,fs,seconds in [('nominal',250,20),('short_window',250,8),('lower_sampling',125,20),('higher_sampling',500,20)]:
        pairs=[(features(i,i%2,fs,seconds),i%2) for i in range(1000,1040)]
        a,b=zip(*pairs);p=model.predict(a)
        runs.append({'condition':name,'sampling_hz':fs,'window_s':seconds,'n':len(b),'balanced_accuracy':float(balanced_accuracy_score(b,p)),'confusion_matrix':confusion_matrix(b,p,labels=[0,1]).tolist(),'classification_report':classification_report(b,p,labels=[0,1],output_dict=True,zero_division=0)})
    return {'training_traces':120,'test_traces_per_condition':40,'labels':['regular synthetic','irregular synthetic'],'conditions':runs,'warning':'Generator-shift stress test, not clinical arrhythmia classification. Test conditions share seed IDs for paired comparison.'}

if __name__=='__main__':
    import json
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
