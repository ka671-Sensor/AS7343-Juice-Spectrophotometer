from pathlib import Path
import json,csv
import numpy as np,pandas as pd
import matplotlib.pyplot as plt
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import Normalizer, StandardScaler, FunctionTransformer
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.linear_model import LinearRegression,Ridge
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.metrics import accuracy_score,f1_score,confusion_matrix,mean_absolute_error,mean_squared_error,r2_score
from sklearn.decomposition import PCA
ROOT=Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
D=ROOT/'data'; O=ROOT/'results'; G=ROOT/'figures'; O.mkdir(exist_ok=True); G.mkdir(exist_ok=True)
W=[405,425,450,475,515,550,555,600,640,690,745]; A=[f'A{w}' for w in W]; I=[f'I{w}' for w in W]; F=A[1:-1]; classes=['Apple','Blackcurrant','Cranberry','Orange','Pineapple']; levels=[2.5,5,7.5,10]
raw=pd.read_csv(D/'AS7343_extracted_readings.csv'); clean=raw[raw.duplicate_of.isna()].copy(); assert clean.groupby('block').size().eq(25).all()
juice=clean[clean['sample'].isin(classes)]; blocks=juice.groupby(['block','sample','concentration_label_pct','repeat_label'],as_index=False)[A].mean(); low=blocks[blocks.concentration_label_pct.isin(levels)].copy(); cond=low.groupby(['sample','concentration_label_pct'],as_index=False)[A].mean(); assert len(cond)==20 and len(low)==60
X=cond[F].values; y=cond['sample'].values; c=cond.concentration_label_pct.values
# Frozen model exact implementation; no fitting on either unknown set.
frozen=json.loads((D/'frozen_model.json').read_text())
def v1(x):
 z=(x/np.linalg.norm(x)-frozen['scaler_mean'])/frozen['scaler_scale']; j=np.argmin(np.linalg.norm(np.array(frozen['training_scaled'])-z,axis=1)); name=frozen['training_labels'][j]; r=frozen['regression'][name]; return name,r['intercept']+r['slope']*x[1]
def center(x):return x-x.mean(axis=1,keepdims=True)
def hybrid(x):return np.column_stack([x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),.06),x.mean(axis=1)])
def models():return {'KNN shape k=1 (v1)':make_pipeline(Normalizer(),StandardScaler(),KNeighborsClassifier(1)), 'KNN shape k=3':make_pipeline(Normalizer(),StandardScaler(),KNeighborsClassifier(3)), 'Raw linear SVM':make_pipeline(StandardScaler(),SVC(kernel='linear',C=1)), 'Centred linear SVM':make_pipeline(FunctionTransformer(center),StandardScaler(),SVC(kernel='linear',C=1)), 'Centred RBF SVM':make_pipeline(FunctionTransformer(center),StandardScaler(),SVC(C=1)), 'Raw shrinkage LDA':make_pipeline(StandardScaler(),LinearDiscriminantAnalysis(solver='lsqr',shrinkage='auto')), 'Hybrid shrinkage LDA':make_pipeline(FunctionTransformer(hybrid),StandardScaler(),LinearDiscriminantAnalysis(solver='lsqr',shrinkage='auto')),'Hybrid linear SVM':make_pipeline(FunctionTransformer(hybrid),StandardScaler(),SVC(kernel='linear',C=1))}
# Four leave-one-concentration-out folds. Fit only condition averages, evaluate held-out blocks.
rows=[]; regrows=[]
def regfit(t,method):
 x=t[F].values; z=t.concentration_label_pct.values
 if method=='A450 inverse linear':return lambda q:float(LinearRegression().fit(x[:,[1]],z).predict(q[[1]].reshape(1,-1))[0])
 if method=='A450 through origin':
  k=np.dot(z,x[:,1])/np.dot(z,z);return lambda q:float(q[1]/k)
 if method=='Mean absorbance inverse':
  r=LinearRegression().fit(x.mean(axis=1).reshape(-1,1),z);return lambda q:float(r.predict([[q.mean()]])[0])
 if method=='Multichannel ridge':
  r=make_pipeline(StandardScaler(),Ridge(alpha=1)).fit(x,z);return lambda q:float(r.predict(q.reshape(1,-1))[0])
methods=['A450 inverse linear','A450 through origin','Mean absorbance inverse','Multichannel ridge']
for level in levels:
 tr=cond[cond.concentration_label_pct!=level]; te=low[low.concentration_label_pct==level]; xx=te[F].values; truth=te['sample'].values
 for name,model in models().items():
  model.fit(tr[F].values,tr['sample']); pred=model.predict(xx)
  for (_,r),p,q in zip(te.iterrows(),pred,xx):rows.append((name,r.block,level,r['sample'],p,np.max(np.abs(q))<=.02))
 for j in classes:
  t=tr[tr['sample']==j]
  for method in methods:
   fn=regfit(t,method)
   for _,r in te[te['sample']==j].iterrows():regrows.append((method,r.block,j,level,fn(r[F].to_numpy(float))))
cv=pd.DataFrame(rows,columns=['model','block','target','actual','predicted','rejected']);cv.to_csv(O/'classifier_cv_predictions.csv',index=False)
metrics=[]
for name,g in cv.groupby('model',sort=False):
 p=g.predicted.where(~g.rejected,'Rejected');metrics.append([name,accuracy_score(g.actual,g.predicted),f1_score(g.actual,g.predicted,average='macro'),accuracy_score(g.actual,p),int(((g.actual=='Apple')&(g.predicted=='Apple')).sum())])
met=pd.DataFrame(metrics,columns=['model','accuracy_before_rejection','macro_F1','accuracy_with_rejection','apple_correct_of_12']).sort_values('accuracy_with_rejection',ascending=False);met.to_csv(O/'classifier_comparison.csv',index=False)
rr=pd.DataFrame(regrows,columns=['method','block','juice','actual','predicted']);rr['error']=rr.predicted-rr.actual;rr.to_csv(O/'regression_cv_predictions.csv',index=False)
rm=rr.groupby('method').error.agg(MAE=lambda x:x.abs().mean(),RMSE=lambda x:np.sqrt((x*x).mean())).sort_values('MAE');rm.to_csv(O/'regression_comparison.csv')
# Candidate selection using training CV only; unknown data now diagnostic, not new independent validation.
best=met.iloc[0].model; bestreg=rm.index[0]; candidate=models()[best].fit(X,y); regs={j:regfit(cond[cond['sample']==j],bestreg) for j in classes}
truth={1:('Blackcurrant',12),2:('Apple',100),3:('Pineapple',60),4:('Apple',70),5:('Orange',50),6:('Apple',4),7:('Cranberry',8),8:('Orange',6),9:('Pineapple',3),10:('Blackcurrant',9)}
high=pd.read_csv(D/'unknown_sample_spectra.csv'); lower=pd.read_csv(D/'updated_lower_unknown_spectra.csv'); lower=lower[~lower.duplicate_block].rename(columns={'repeat_in_file_order':'repeat'}); tests=pd.concat([high,lower],ignore_index=True); assert tests.groupby(['sample','repeat']).size().eq(25).all(); out=[]
for (s,r),g in tests.groupby(['sample','repeat']):
 actual,target=truth[s]; a=g[F].values; counts=g[[f'I{w}' for w in W[1:-1]]].values; q=a.mean(axis=0); status='Accepted'
 if not np.isfinite(a).all() or (counts<=0).any() or (counts>=999).any():status='Invalid primary channel'
 elif np.max(np.abs(q))<=.02:status='Low signal'
 for label in ['Frozen v1','Exploratory candidate']:
  p,z=('Rejected',np.nan) if status!='Accepted' else (v1(q) if label=='Frozen v1' else (candidate.predict(q.reshape(1,-1))[0],None))
  if z is None:z=regs[p](q)
  out.append([label,s,r,actual,target,p,z,status,2.5<=z<=10 if np.isfinite(z) else False,*g[A].mean().values])
test=pd.DataFrame(out,columns=['model','sample','repeat','actual','target','predicted','estimate','status','within_range']+A);test.to_csv(O/'independent_and_diagnostic_predictions.csv',index=False)
sumrows=[]
for (model,group),g in test.groupby(['model',test['sample'].gt(5).map({True:'Lower',False:'Higher'})]):
 acc=g[g.predicted!='Rejected']; majority=g.groupby('sample').predicted.agg(lambda x:x.value_counts().index[0]); actual=g.groupby('sample').actual.first(); e=acc.estimate-acc.target
 sumrows.append([model,group,len(g),len(acc),int((g.predicted==g.actual).sum()),int((majority==actual).sum()),float(e.abs().mean()),float(np.sqrt((e**2).mean())),int((~acc.within_range).sum())])
sm=pd.DataFrame(sumrows,columns=['model','group','blocks','accepted','correct_blocks','correct_samples_of_5','MAE_accepted_pp','RMSE_accepted_pp','outside_range']);sm.to_csv(O/'test_summary.csv',index=False)
# Reference scans, valid means per replicate at nominal wavelengths.
ref=[]; lines=list(csv.reader(open(D/'soka.csv',encoding='utf-8-sig')))
for k,row in enumerate(lines):
 if row and row[0]=='Wavelength (nm)':
  label=lines[k-2][0]; s,co,r=('Water blank',0,int(label[-1])) if label.lower().startswith('blank') else label.split('_');
  for wl,ab in lines[k+1:k+402]:ref.append((str(s).capitalize() if s!='Water blank' else s,float(co),int(r),int(float(wl)),float(ab)))
ref=pd.DataFrame(ref,columns=['sample','concentration_label_pct','repeat','wavelength','absorbance']); ref.to_csv(O/'reference_long.csv',index=False)
ref450=ref[ref.wavelength==450].groupby(['sample','concentration_label_pct']).absorbance.agg(['mean','std','count']).reset_index()
cal=low.groupby(['sample','concentration_label_pct']).A450.agg(['mean','std','count']).reset_index();cal.to_csv(O/'calibration_A450.csv',index=False)
fit=[]
for j in classes:
 for instrument,g in [('DIY',cal[cal['sample']==j]),('Reference',ref450[(ref450['sample']==j)&ref450.concentration_label_pct.isin(levels)])]:
  z=g.concentration_label_pct.values; a=g['mean'].values; p=np.polyfit(z,a,1);fit.append([j,instrument,*p,r2_score(a,np.polyval(p,z))])
pd.DataFrame(fit,columns=['juice','instrument','slope_AU_per_pp','intercept_AU','R2']).to_csv(O/'calibration_fit.csv',index=False)
# Blank drift and variability, using second calibration from raw training file for final blank.
b0=clean[clean['sample']=='Water blank'].groupby('block')[A].mean(); bfinal=pd.read_csv(D/'final_blank_counts.csv'); i0=clean[clean.calibration_id==2][[f'I0_{w}' for w in W]].iloc[0].values; bf=pd.DataFrame(-np.log10(bfinal[I].values/i0),columns=A);bf['repeat']=bfinal['repeat']; b1=bf.groupby('repeat')[A].mean(); blanks=pd.concat({'Initial':b0,'Final':b1},names=['phase','repeat']);blanks.to_csv(O/'blank_repeat_means.csv');
# Figures: uncertainty shown as SD across measurement sets, not across individual scans.
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':300,'figure.dpi':110})
colors=dict(zip(classes,['#9b883a','#503477','#b54460','#e38325','#519e92']))
def save(fig,name):fig.tight_layout();fig.savefig(G/(name+'.png'),bbox_inches='tight');fig.savefig(G/(name+'.svg'),bbox_inches='tight');plt.close(fig)
fig,ax=plt.subplots(figsize=(7,4.4))
for j in classes:
 g=low[(low['sample']==j)&(low.concentration_label_pct==7.5)][A];ax.errorbar(W,g.mean(),yerr=g.std(),label=j,marker='o',ms=3,capsize=2,color=colors[j])
ax.set(xlabel='Nominal wavelength (nm)',ylabel='Absorbance (AU)',title='Spectral fingerprints at nominal 7.5%');ax.legend(frameon=False,ncol=2);save(fig,'01_spectral_fingerprints')
fig,axs=plt.subplots(2,3,figsize=(11,6.2),sharex=True);axs=axs.ravel()
for ax,j in zip(axs,classes):
 for instr,g,mark in [('DIY',cal[cal['sample']==j],'o'),('Reference',ref450[(ref450['sample']==j)&ref450.concentration_label_pct.isin(levels)],'s')]:ax.errorbar(g.concentration_label_pct,g['mean'],yerr=g['std'],marker=mark,label=instr,capsize=3)
 ax.set_title(j);ax.set_xlabel('Nominal label (%)');ax.set_ylabel('A450 (AU)')
axs[0].legend(frameon=False);axs[-1].axis('off');save(fig,'02_calibration_reference')
fig,ax=plt.subplots(figsize=(7,4.3))
for phase,g in blanks.groupby(level=0):ax.errorbar(W,g.mean(),yerr=g.std(),marker='o',capsize=2,label=phase)
ax.axhline(0,color='gray',lw=.8);ax.legend(frameon=False);ax.set(xlabel='Nominal wavelength (nm)',ylabel='Absorbance (AU)',title='Water blank repeat means ± SD');save(fig,'03_blank_repeatability')
fig,ax=plt.subplots(figsize=(6.5,4.5));pca=PCA(2);pcs=pca.fit_transform(StandardScaler().fit_transform(X));
for j in classes:
 k=y==j;ax.scatter(pcs[k,0],pcs[k,1],label=j,color=colors[j]);
 for a,b,l in zip(pcs[k,0],pcs[k,1],c[k]):ax.annotate(str(l),(a,b),xytext=(3,3),textcoords='offset points',fontsize=8)
ax.set(xlabel=f'PC1 ({pca.explained_variance_ratio_[0]*100:.1f}%)',ylabel=f'PC2 ({pca.explained_variance_ratio_[1]*100:.1f}%)',title='PCA of 20 training-condition means');ax.legend(frameon=False);save(fig,'04_PCA')
fig,ax=plt.subplots(figsize=(8,4.8));mm=met.sort_values('accuracy_with_rejection');ax.barh(mm.model,mm.accuracy_with_rejection*100);ax.set(xlim=(0,100),xlabel='Correct held-out measurement sets (%)',title='Leave-one-concentration-out model comparison');save(fig,'05_model_comparison')
fig,axs=plt.subplots(1,2,figsize=(10.5,4.8));labels=classes+['Rejected']
for ax,group in zip(axs,['Higher','Lower']):
 g=test[(test.model=='Frozen v1')&(test['sample'].gt(5)==(group=='Lower'))];cm=confusion_matrix(g.actual,g.predicted,labels=labels); ax.imshow(cm,cmap='Blues',vmin=0,vmax=max(6,cm.max()));ax.set_xticks(range(6),labels,rotation=45,ha='right');ax.set_yticks(range(6),labels);ax.set(title=group+' concentrations',xlabel='Predicted',ylabel='Actual');
 for i in range(6):
  for j in range(6):ax.text(j,i,cm[i,j],ha='center',va='center')
save(fig,'06_independent_confusion')
fig,ax=plt.subplots(figsize=(6.5,4.7));g=test[(test.model=='Frozen v1')&(test['sample']>5)];
for j in classes:
 h=g[(g.actual==j)&g.estimate.notna()];ax.scatter(h.target,h.estimate,label=j,color=colors[j],marker='o')
ax.plot([0,12],[0,12],'--',color='gray',label='Ideal');ax.axhspan(0,2.5,color='gray',alpha=.12);ax.axhspan(10,12,color='gray',alpha=.12);ax.set(xlim=(0,12),ylim=(0,12),xlabel='Intended nominal label (%)',ylabel='Predicted label (%)',title='Independent lower-range concentration predictions');ax.legend(frameon=False,ncol=2);save(fig,'07_independent_concentration')
fig,ax=plt.subplots(figsize=(7,4.5));
for s,g in test[(test.model=='Frozen v1')&(test['sample']>5)].groupby('sample'):ax.plot(W,g[A].mean(),marker='o',ms=3,label=f'{s}: {truth[s][0]} {truth[s][1]}%')
ax.set(xlabel='Nominal wavelength (nm)',ylabel='Absorbance (AU)',title='Independent lower-range sample spectra');ax.legend(frameon=False);save(fig,'08_independent_spectra')
fig,ax=plt.subplots(figsize=(7,3.7));rm.MAE.sort_values().plot.barh(ax=ax);ax.set(xlabel='MAE (percentage points), known juice',title='Regression comparison: held-out concentrations');save(fig,'09_regression_comparison')
print('Classifier CV:\n',met.to_string(index=False));print('\nRegression CV:\n',rm);print('\nSelected candidate:',best,'/',bestreg);print('\nTest summaries (candidate diagnostic only):\n',sm.to_string(index=False));print('\nCalibration fits:\n',pd.DataFrame(fit).to_string(index=False)); print('\nPCA variance:',pca.explained_variance_ratio_); print('Reference scans:',len(ref)//401,'DIY unique blocks:',clean.block.nunique())
# Matched nominal channel comparison (not response-function matched).
refmeans=ref[ref.wavelength.isin(W)&ref['sample'].isin(classes)].groupby(['sample','concentration_label_pct','wavelength']).absorbance.mean().reset_index(name='reference_A')
long=blocks.groupby(['sample','concentration_label_pct'])[A].mean().reset_index().melt(id_vars=['sample','concentration_label_pct'],var_name='channel',value_name='DIY_A');long['wavelength']=long.channel.str[1:].astype(int)
ag=long.merge(refmeans,on=['sample','concentration_label_pct','wavelength']).dropna(subset=['DIY_A','reference_A']);ag['difference']=ag.DIY_A-ag.reference_A;ag.to_csv(O/'reference_agreement_matched.csv',index=False)
agr=[]
for j,g in list(ag.groupby('sample'))+[('All',ag)]:agr.append([j,len(g),g.DIY_A.corr(g.reference_A),g.difference.mean(),np.sqrt((g.difference**2).mean())])
pd.DataFrame(agr,columns=['juice','matched_points','Pearson_r','bias_AU','RMSE_AU']).to_csv(O/'reference_agreement_summary.csv',index=False)
fig,ax=plt.subplots(figsize=(6,5.2));q=ag[ag.concentration_label_pct.isin(levels)]
for j,g in q.groupby('sample'):ax.scatter(g.reference_A,g.DIY_A,label=j,s=19,alpha=.75,color=colors[j])
mx=max(q.reference_A.max(),q.DIY_A.max());ax.plot([0,mx],[0,mx],'--',color='gray');ax.set(xlabel='Professional absorbance (AU)',ylabel='DIY absorbance (AU)',title='Matched nominal channels, 2.5–10% labels');ax.legend(frameon=False);save(fig,'10_reference_agreement')
# Repeat-level SD and within-block noise, with no pseudo-replicate inference.
rep=blocks.groupby(['sample','concentration_label_pct'])[A].agg(['mean','std','count']);rep.to_csv(O/'repeatability_by_condition.csv')
noise=juice.groupby(['sample','concentration_label_pct','block'])[A].std().reset_index();noise.to_csv(O/'within_block_noise.csv',index=False)
# Independent test uncertainty and known-identity concentration errors are distinct from full-pipeline errors.
agg=[]
for (model,s),g in test.groupby(['model','sample']):
 h=g[g.predicted!='Rejected'];z=h.estimate;agg.append([model,s,g.actual.iloc[0],g.target.iloc[0],len(g),len(h),g.A450.mean(),g.A450.std(),z.mean(),z.std(),int((g.actual==g.predicted).sum()),int((~h.within_range).sum())])
pd.DataFrame(agg,columns=['model','sample','actual','target','n_blocks','n_accepted','A450_mean','A450_SD_between_blocks','estimate_mean','estimate_SD_between_blocks','correct_blocks','out_of_range']).to_csv(O/'independent_repeatability.csv',index=False)
print('\nNominal-channel agreement (all recorded levels; high invalid channels omitted):\n',pd.DataFrame(agr).to_string(index=False))
print('Initial/final blank mean AU:',b0.to_numpy().mean(),b1.to_numpy().mean())
