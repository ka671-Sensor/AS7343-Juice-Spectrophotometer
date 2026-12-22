"""Reproducible exploratory comparison, no test data used for fitting. Run from any directory."""
from pathlib import Path
import json, math
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler, Normalizer, FunctionTransformer
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
ROOT=Path(__file__).resolve().parent; D=ROOT/'data'; O=ROOT/'results'; G=ROOT/'figures'
W=[405,425,450,475,515,550,555,600,640,690,745]; A=[f'A{w}' for w in W]; I=[f'I{w}' for w in W]; F=A[1:-1]; J=['Apple','Blackcurrant','Cranberry','Orange','Pineapple']; levels=[2.5,5,7.5,10]
raw=pd.read_csv(D/'AS7343_extracted_readings.csv'); clean=raw[raw.duplicate_of.isna()]; low=clean[clean['sample'].isin(J)&clean.concentration_label_pct.isin(levels)].groupby(['block','sample','concentration_label_pct'])[A].mean().reset_index(); cond=low.groupby(['sample','concentration_label_pct'])[A].mean().reset_index(); assert len(low)==60 and len(cond)==20
frozen=json.loads((D/'frozen_model.json').read_text()); assert frozen['wavelengths']==W[1:-1]
# Scale-invariant shape with a floor to avoid amplifying near-water noise. Signed slopes are absorbance contrasts.
def features(x):
 x=np.atleast_2d(x); n=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),.06); z=x/n
 return np.column_stack([z[:,3]-z[:,7],z[:,3]-z[:,1],z[:,0]-z[:,7],z[:,1]-z[:,7],z[:,5]-z[:,7],z[:,8]-z[:,7],x.mean(axis=1),x[:,1]])
def centered(x):return x-x.mean(axis=1,keepdims=True)
def group(y):return np.where(np.isin(y,['Blackcurrant','Cranberry']),'Berry','Pale')
def lr():return make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=2000))
class Hierarchy:
 def fit(self,x,y):
  z=features(x); g=group(y); self.root=lr().fit(z,g); self.child={k:lr().fit(z[g==k],y[g==k]) for k in ['Berry','Pale']}; return self
 def predict(self,x):
  z=features(x); g=self.root.predict(z); return np.array([self.child[k].predict(z[i:i+1])[0] for i,k in enumerate(g)])
class MarginKNN:
 def fit(self,x,y):
  self.norm=Normalizer(); self.scale=StandardScaler().fit(self.norm.transform(x)); self.x=self.scale.transform(self.norm.transform(x)); self.y=np.array(y); return self
 def scores(self,x):
  z=self.scale.transform(self.norm.transform(x)); dist=np.linalg.norm(z[:,None,:]-self.x[None,:,:],axis=2); mins=np.column_stack([dist[:,self.y==j].min(axis=1) for j in J]); order=np.argsort(mins,axis=1); a=mins[np.arange(len(x)),order[:,0]]; b=mins[np.arange(len(x)),order[:,1]]; return np.array(J)[order[:,0]],(b-a)/np.maximum(b,1e-12)
 def predict(self,x):return self.scores(x)[0]
def candidates():return {'KNN shape':MarginKNN(),'Centred SVM':make_pipeline(FunctionTransformer(centered),StandardScaler(),SVC(kernel='linear',C=1)),'Contrast + magnitude logistic':make_pipeline(FunctionTransformer(features),lr()),'Hierarchical logistic':Hierarchy()}
# Same training folds as original; threshold variants fixed, not optimised on unknown sets.
def predict_rows(model,x,valid,threshold,margin=None):
 p=model.predict(np.nan_to_num(x,nan=0.0)); status=np.where(~valid,'Invalid',np.where(np.max(np.abs(x),axis=1)<=threshold,'Weak','Accepted'))
 if margin is not None:
  _,m=model.scores(np.nan_to_num(x,nan=0.0)); status=np.where((status=='Accepted')&(m<margin),'Ambiguous',status)
 return np.where(status=='Accepted',p,'Rejected'),status
specs=[('KNN shape',.02,None),('KNN shape',.05,None),('KNN shape',.05,.15),('Centred SVM',.05,None),('Contrast + magnitude logistic',.05,None),('Hierarchical logistic',.05,None)]
def label(s):return f'{s[0]} | guard {s[1]:.02f}'+(' | margin 0.15' if s[2] is not None else '')
rows=[]
for level in levels:
 tr=cond[cond.concentration_label_pct!=level]; te=low[low.concentration_label_pct==level]; x=te[F].to_numpy();
 for s in specs:
  model=candidates()[s[0]].fit(tr[F].to_numpy(),tr['sample'].to_numpy()); p,status=predict_rows(model,x,np.ones(len(x),bool),s[1],s[2]); rawp=model.predict(x)
  for (_,r),pp,ss,rp in zip(te.iterrows(),p,status,rawp):rows.append([label(s),'CV',r.block,r.concentration_label_pct,r['sample'],pp,ss,rp])
truth={1:('Blackcurrant',12),2:('Apple',100),3:('Pineapple',60),4:('Apple',70),5:('Orange',50),6:('Apple',4),7:('Cranberry',8),8:('Orange',6),9:('Pineapple',3),10:('Blackcurrant',9)}
high=pd.read_csv(D/'unknown_sample_spectra.csv'); lo=pd.read_csv(D/'updated_lower_unknown_spectra.csv'); lo=lo[~lo.duplicate_block].rename(columns={'repeat_in_file_order':'repeat'}); test=pd.concat([high,lo]); testrows=[]
for (sid,r),g in test.groupby(['sample','repeat']):
 assert len(g)==25; q=g[F].to_numpy(); ii=g[I[1:-1]].to_numpy(); valid=np.isfinite(q).all() and (ii>0).all() and (ii<999).all(); testrows.append([sid,r,*truth[sid],valid,*q.mean(axis=0)])
t=pd.DataFrame(testrows,columns=['sample','repeat','actual','target','valid']+F)
for s in specs:
 model=candidates()[s[0]].fit(cond[F].to_numpy(),cond['sample'].to_numpy()); p,status=predict_rows(model,t[F].to_numpy(),t.valid.to_numpy(),s[1],s[2]); rawp=model.predict(np.nan_to_num(t[F].to_numpy(),nan=0.0))
 for (_,r),pp,ss,rp in zip(t.iterrows(),p,status,rawp):rows.append([label(s),'Lower diagnostic' if r['sample']>5 else 'Higher diagnostic',f'{r["sample"]}:{r["repeat"]}',r.target,r.actual,pp,ss,rp if r.valid else 'Invalid'])
res=pd.DataFrame(rows,columns=['model','dataset','block','target','actual','predicted','status','raw_prediction']);res.to_csv(O/'extended_classifier_predictions.csv',index=False)
metrics=[]; pairs=[]
for (m,d),g in res.groupby(['model','dataset'],sort=False):
 accepted=g.status=='Accepted'; correct=g.predicted==g.actual; sample_correct=np.nan; n_samples=np.nan
 if d!='CV':
  h=g.assign(sid=g.block.str.split(':').str[0]); votes=h.groupby('sid').predicted.apply(lambda x:x.value_counts().index[0] if x.value_counts().iloc[0]>=2 else 'Rejected');sample_correct=int((votes==h.groupby('sid').actual.first()).sum()); n_samples=len(votes)
 metrics.append([m,d,len(g),int(correct.sum()),int(accepted.sum()),correct.mean(),correct.sum()/max(1,accepted.sum()),f1_score(g.actual,g.predicted,labels=J,average='macro',zero_division=0),int((g.raw_prediction==g.actual).sum()),sample_correct,n_samples])
 for j in J:
  h=g[g.actual==j];pairs.append([m,d,j,len(h),int((h.predicted==j).sum()),int((h.predicted=='Rejected').sum()),int((h.raw_prediction==j).sum())])
met=pd.DataFrame(metrics,columns=['model','dataset','n_blocks','correct','accepted','success','accepted_accuracy','macro_f1','correct_before_guard','correct_samples','n_samples']);met.to_csv(O/'extended_classifier_summary.csv',index=False);pd.DataFrame(pairs,columns=['model','dataset','juice','n','correct','rejected','correct_before_guard']).to_csv(O/'extended_per_class.csv',index=False)
# Baseline drift and guard sensitivity, all 9 observed water blocks (three acquisition phases).
w0=clean[clean['sample']=='Water blank'].groupby('block')[F].mean().reset_index(drop=True); w0['phase']='Initial'; w0['repeat']=range(1,len(w0)+1)
w1=pd.read_csv(D/'final_blank_counts.csv'); ref=np.array([148.28,350.32,699.04,411.12,660.32,337.04,811.84,652.72,404.92,239.80,191.56]);w1[A]=-np.log10(w1[I].to_numpy()/ref);w1=w1.groupby('repeat')[F].mean().reset_index();w1['phase']='Earlier final';w2=pd.read_csv(D/'new_water_blank_readings.csv').groupby('repeat')[F].mean().reset_index();w2['phase']='Pre-update';water=pd.concat([w0,w1,w2],ignore_index=True);water['max_abs']=water[F].abs().max(axis=1);water['mean_A']=water[F].mean(axis=1);water.to_csv(O/'all_water_block_means.csv',index=False)
thresholds=np.arange(.0,.101,.005);guard=[]
for x in thresholds:
 guard.append([x,int((water.max_abs<=x+1e-10).sum()),int((low[F].abs().max(axis=1)<=x+1e-10).sum()),int((t[t['sample']>5][F].abs().max(axis=1)<=x+1e-10).sum())])
gd=pd.DataFrame(guard,columns=['threshold_AU','water_rejected_of_9','training_juice_rejected_of_60','lower_juice_rejected_of_15']);gd.to_csv(O/'guard_threshold_sweep.csv',index=False)
# Physical test observations only: full 25 spectra not retained in pasted snippets.
hw=pd.DataFrame([['v1 / .02','Blackcurrant',9,'Blackcurrant',10.649,'Outside range'],['v1 / .02','Orange',50,'Orange',24.493,'Approximate truth; low intensity, outside range'],['v1 / .02','Cranberry',8,'Blackcurrant',.590,'Outside range'],['v1 / .02','Water',0,'Apple',5.227,'False positive'],['v1 / .05','Water',0,'Rejected',np.nan,'Blank / weak signal'],['v1 / .05','Orange',6,'Orange',9.1,'Approximate truth; rounded OLED estimate'],['v1 / .05','Blackcurrant',9,'Blackcurrant',11.706,'Outside range; suppressed on OLED']],columns=['firmware','actual','nominal_pct','predicted','serial_or_OLED_pct','notes']);hw.to_csv(O/'hardware_demonstrations.csv',index=False)
# Wilson intervals at sample level only, not treating repeats as independent preparations.
ci=[]
for n,k,desc in [(5,4,'Higher unknown sample success (v1)'),(5,2,'Lower unknown sample success (v1)')]:
 p=k/n;z=1.959964;mid=(p+z*z/(2*n))/(1+z*z/n);half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n);ci.append([desc,k,n,p,mid-half,mid+half])
pd.DataFrame(ci,columns=['experiment','correct','n','success','wilson95_lower','wilson95_upper']).to_csv(O/'sample_level_intervals.csv',index=False)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':120})
def save(fig,name):
 fig.tight_layout();fig.savefig(G/(name+'.png'),dpi=300,bbox_inches='tight');fig.savefig(G/(name+'.svg'),bbox_inches='tight');plt.close(fig)
fig,ax=plt.subplots(figsize=(9,5.1));mm=met.pivot(index='model',columns='dataset',values='success').reindex([label(s) for s in specs]);mm[['CV','Lower diagnostic','Higher diagnostic']].mul(100).plot.barh(ax=ax);ax.set(xlim=(0,100),xlabel='Correct classification including rejections (%)',ylabel='',title='Exploratory classifier comparison — block-level');ax.legend(frameon=False,fontsize=8);save(fig,'12_extended_classifiers')
fig,ax=plt.subplots(figsize=(7,4.4));ax.plot(gd.threshold_AU,100*gd.water_rejected_of_9/9,'o-',label='Water (9 blocks)');ax.plot(gd.threshold_AU,100*gd.training_juice_rejected_of_60/60,'s-',label='Training juice (60)');ax.plot(gd.threshold_AU,100*gd.lower_juice_rejected_of_15/15,'^-',label='Lower unknown juice (15)');ax.axvline(.02,ls='--',color='gray');ax.axvline(.05,ls=':',color='gray');ax.set(xlabel='Maximum absolute mean absorbance threshold (AU)',ylabel='Rejected blocks (%)',ylim=(-3,103),title='Water rejection versus loss of juice measurements');ax.legend(frameon=False);save(fig,'13_guard_tradeoff')
fig,ax=plt.subplots(figsize=(7,4.4));
for ph,h in water.groupby('phase',sort=False):ax.plot(h.repeat,h.max_abs,marker='o',label=ph)
ax.axhline(.02,ls='--',color='gray',label='Original guard');ax.axhline(.05,ls=':',color='black',label='Revised guard');ax.set(xticks=[1,2,3],xlabel='Measurement set',ylabel='Maximum absolute channel mean (AU)',title='Water baseline variability across sessions');ax.legend(frameon=False,ncol=2);save(fig,'14_water_baseline')
fig,ax=plt.subplots(figsize=(7,4.4));g=hw[hw.actual!='Water'].copy();x=np.arange(len(g));ax.bar(x-.18,g.nominal_pct,.36,label='Nominal (some approximate)');ax.bar(x+.18,g.serial_or_OLED_pct,.36,label='Raw estimate');ax.set_xticks(x,[f'{a}\n{b}' for a,b in zip(g.actual,g.firmware)],rotation=15,ha='right');ax.set(ylabel='Nominal label (%)',title='Hardware demonstrations (not independent validation)');ax.legend(frameon=False);save(fig,'15_hardware_demonstrations')
print(met.to_string(index=False));print('\nGuard rows:\n',gd[np.isclose(gd.threshold_AU,.02)|np.isclose(gd.threshold_AU,.05)].to_string(index=False)); print(water[['phase','repeat','mean_A','max_abs']].to_string(index=False))
