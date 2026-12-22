from pathlib import Path
import json,numpy as np,pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
p=Path(__file__).resolve().parent; m=json.loads((p/'data/frozen_model.json').read_text()); w=m['wavelengths']; f=[f'A{x}' for x in w]; names=sorted(set(m['training_labels'])); d=pd.read_csv(p/'data/AS7343_extracted_readings.csv'); d=d[d.duplicate_of.isna() & d['sample'].isin(names)&d.concentration_label_pct.isin([2.5,5,7.5,10])]; t=d.groupby(['sample','concentration_label_pct'])[f].mean().reset_index(); coef=[]; intercept=[]
for n in names:
 g=t[t['sample']==n]; x=g[f].values; s=StandardScaler().fit(x); r=Ridge(alpha=1).fit(s.transform(x),g.concentration_label_pct); b=r.coef_/s.scale_;coef.append(b);intercept.append(r.intercept_-b@s.mean_)
def arr(x):
 if np.ndim(x)==0:return f'{float(x):.10e}f'
 return '{'+','.join(arr(a) for a in x)+'}'
text='''#pragma once
#include <math.h>
#include <stdint.h>
// Model v1 classification, optional exploratory v2 ridge concentration.
namespace JuiceML {
static const char* const names[5]={"Apple","Blackcurrant","Cranberry","Orange","Pineapple"};
'''
for name,shape,data in [('mu','[9]',m['scaler_mean']),('scale','[9]',m['scaler_scale']),('train','[20][9]',m['training_scaled']),('slope','[5]',[m['regression'][n]['slope'] for n in names]),('offset','[5]',[m['regression'][n]['intercept'] for n in names]),('ridgeWeight','[5][9]',coef),('ridgeOffset','[5]',intercept)]:text+=f'static const float {name}{shape}={arr(data)};\n'
text+='static const uint8_t labels[20]={'+','.join(str(names.index(n)) for n in m['training_labels'])+'};\n'
text+='''enum Status { ACCEPTED, INVALID, LOW_SIGNAL, INCOMPLETE };
struct Result { Status status; int juice; float concentration; bool inRange; bool lowRaw; };
class Accumulator {
 float sums[9]; unsigned n; bool invalid,lowRaw;
 public:
 Accumulator(){reset();}
 void reset(){n=0;invalid=false;lowRaw=false;for(int j=0;j<9;j++)sums[j]=0;}
 // raw and absorbance arrays must be in original 11-channel order.
 void add(const float raw[11], const float absorbance[11]){
   n++; for(int j=0;j<9;j++){float v=absorbance[j+1],i=raw[j+1];
   if(!isfinite(v)||!isfinite(i)||i<=0||i>=999)invalid=true;
   if(i<10)lowRaw=true; sums[j]+=v;}
 }
 Result finish(bool useRidge=false) const {
   Result r={INCOMPLETE,-1,NAN,false,lowRaw}; if(n!=25)return r;
   if(invalid){r.status=INVALID;return r;}
   float x[9],z[9],norm=0,maxAbs=0;
   for(int j=0;j<9;j++){x[j]=sums[j]/25.f;norm+=x[j]*x[j];if(fabsf(x[j])>maxAbs)maxAbs=fabsf(x[j]);}
   if(maxAbs<=0.02f){r.status=LOW_SIGNAL;return r;}
   norm=sqrtf(norm);for(int j=0;j<9;j++)z[j]=(x[j]/norm-mu[j])/scale[j];
   float best=INFINITY;int idx=0;
   for(int i=0;i<20;i++){float dist=0;for(int j=0;j<9;j++){float d=z[j]-train[i][j];dist+=d*d;}if(dist<best){best=dist;idx=i;}}
   r.juice=labels[idx];r.status=ACCEPTED;
   if(useRidge){r.concentration=ridgeOffset[r.juice];for(int j=0;j<9;j++)r.concentration+=ridgeWeight[r.juice][j]*x[j];}
   else r.concentration=offset[r.juice]+slope[r.juice]*x[1];
   r.inRange=r.concentration>=2.5f&&r.concentration<=10.f;return r;
 }
};
}
'''
(p/'Arduino/JuiceSpectrophotometer/JuicePrediction.h').write_text(text)
