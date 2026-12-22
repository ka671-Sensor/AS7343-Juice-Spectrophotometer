"""Frozen candidate v1.0. No model fitting on unknown samples."""
import json, re, math
from pathlib import Path
import numpy as np
MODEL_PATH = Path(__file__).with_name('frozen_model.json')
W = [405,425,450,475,515,550,555,600,640,690,745]

def predict_unknown(serial_text):
    model = json.loads(MODEL_PATH.read_text())
    matches = re.findall(r'(\d+)nm:(\d+),A:([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?|nan|inf)', serial_text, re.I)
    if len(matches) != 25*len(W):
        raise ValueError('Paste exactly one 25-spectrum block containing all 11 channels.')
    A, I = [], []
    for i in range(0,len(matches),len(W)):
        row = matches[i:i+len(W)]
        if [int(x[0]) for x in row] != W: raise ValueError('Incorrect channel order.')
        I.append([int(x[1]) for x in row]); A.append([float(x[2]) for x in row])
    ix = [W.index(w) for w in model['wavelengths']]
    A = np.array(A)[:,ix]; I = np.array(I)[:,ix]
    if not np.isfinite(A).all() or (I<=0).any() or (I>=999).any():
        return {'status':'Invalid primary channel; no prediction','model_version':model['version']}
    avg = A.mean(axis=0)
    if np.max(np.abs(avg)) <= model['low_signal_threshold_AU']:
        return {'status':'Low signal / water-like; no prediction','model_version':model['version']}
    x = (avg/np.linalg.norm(avg)-np.array(model['scaler_mean']))/np.array(model['scaler_scale'])
    dist = np.linalg.norm(np.array(model['training_scaled'])-x,axis=1)
    name = model['training_labels'][int(np.argmin(dist))]
    co = model['regression'][name]; c = co['intercept']+co['slope']*avg[model['wavelengths'].index(450)]
    warnings=[]
    if (I<10).any(): warnings.append('Low raw intensity in at least one primary channel.')
    if not 2.5<=c<=10: warnings.append('Estimate outside validated training range; do not report as reliable.')
    if name=='Apple': warnings.append('Apple has weak and variable signal; concentration estimate is especially uncertain.')
    return {'status':'Provisional prediction','model_version':model['version'],'predicted_juice':name,'estimated_label_pct':round(float(c),3),'within_training_range':bool(2.5<=c<=10),'warnings':warnings}
