"""Two-time-point exploratory analysis. Run from any working directory.
No new model fitting except descriptive PCA on original calibration means.
Recorded Arduino output and offline estimates must not be conflated.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
ROOT=Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
D=ROOT/'data'; O=ROOT/'results'; G=ROOT/'figures'
W=[405,425,450,475,515,550,555,600,640,690,745]; A=[f'A{w}' for w in W]; I=[f'I{w}' for w in W]; F=A[1:-1]; J=I[1:-1]
classes=['Apple','Blackcurrant','Cranberry','Orange','Pineapple']; levels=[2.5,5,10]
raw=pd.read_csv(D/'ageing/aged_spectra_extracted.csv'); logs=pd.read_csv(D/'ageing/previous_extraction_summary.csv').set_index('sample_id')
assert raw[A+I].notna().all().all()
# Complete wavelength vectors only. Exact equality of all 11 raw counts within a sample.
# Repeated individual channel values are not duplicate spectra. Preserve original file.
unique=raw.drop_duplicates(['sample_id']+I,keep='first').copy(); unique.to_csv(O/'ageing_unique_spectra.csv',index=False)
original=pd.read_csv(D/'AS7343_extracted_readings.csv'); original=original[original.duplicate_of.isna()]
blocks=original[original['sample'].isin(classes)].groupby(['sample','concentration_label_pct','block'])[A].mean()
train=blocks.groupby(level=[0,1]).mean(); train=train.loc[train.index.get_level_values(1).isin([2.5,5,7.5,10])]
model=json.loads((D/'frozen_model.json').read_text()); guard=.05 # final deployed header; original JSON retains historical .02
assert model['wavelengths']==W[1:-1]
def predict(q,counts=None):
    if not np.isfinite(q).all() or (counts is not None and ((counts<=0)|(counts>=999)).any()): return 'Rejected',np.nan,False,False
    if np.abs(q).max()<=guard: return 'Rejected',np.nan,False,False
    z=(q/np.linalg.norm(q)-model['scaler_mean'])/model['scaler_scale']; name=model['training_labels'][np.argmin(np.linalg.norm(np.array(model['training_scaled'])-z,axis=1))]
    r=model['regression'][name]; est=r['intercept']+r['slope']*q[1]; return name,est,2.5<=est<=10,bool(counts is not None and (counts<10).any())
def rms(q):return np.sqrt(np.mean(np.asarray(q)**2))
# PDF copy has output trailers interspersed with spectra. Prior extraction grouped by explicit sample headings.
# Sensitivity: use only records preceding the first logged END SAMPLE (where present).
prefix={'Apple_10':25,'Apple_5':23,'Apple_2.5':18,'Blackcurrant_10':21,'Blackcurrant_5':21,'Blackcurrant_2.5':20,'Orange_10':18,'Orange_5':18,'Orange_2.5':17,'Pineapple_10':17,'Pineapple_5':18,'Pineapple_2.5':18,'Cranberry_10':18,'Cranberry_5':18,'Cranberry_2.5':17}
# Water: use clearly identified first measurement and first 25 rows of each labelled ending group.
# End labels may contain a following partial block, so use pooled labelled groups only as descriptive QC.
start=unique[unique.sample_id.eq('water_start_1')][F].mean(); water=[]
for sid,g in raw[raw.juice.eq('Water blank')].groupby('sample_id',sort=False):
    h=unique[unique.sample_id.eq(sid)]; q=h[F].mean(); water.append(dict(sample_id=sid,n_raw=len(g),n_unique=len(h),max_abs_mean_AU=q.abs().max(),rms_mean_AU=rms(q),rms_difference_from_start_AU=rms(q-start),boundary_note='Unassigned / pooled; not independent insertion' if 'unassigned' in sid else ('Labelled group; copy boundary uncertain' if sid!='water_start_1' else 'Explicit complete block')))
water=pd.DataFrame(water);water.to_csv(O/'ageing_water_qc.csv',index=False)
blank_scale=water[water.sample_id.str.startswith('Blank')].rms_difference_from_start_AU.max()
rows=[]; wave=[]; sensitivity=[]; preds=[]
for sid,g in raw[raw.juice.isin(classes)].groupby('sample_id',sort=False):
    j=g.juice.iloc[0]; c=g.nominal_pct.iloc[0]; h=unique[unique.sample_id.eq(sid)]; b=blocks.loc[(j,c)]; base=b.mean(); bs=b.std(ddof=1); m=h[A].mean(); sd=h[A].std(ddof=1); d=m-base; shift=rms(d[F]); repeat=rms(bs[F]); p,e,within,low=predict(m[F].values,h[J].values)
    log=logs.loc[sid]; lp=log.logged_prediction; le=log.logged_estimate_pct
    # Fresh predictions are training-data reconstructions, NOT independent validation.
    fp,fe,fw,fl=predict(base[F].values,original[(original['sample']==j)&(original.concentration_label_pct==c)][J].values)
    rec=dict(sample_id=sid,juice=j,nominal_pct=c,n_recovered=len(g),n_unique=len(h),n_fresh_blocks=len(b),fresh_A450=base.A450,aged_A450=m.A450,delta_A450=d.A450,rms_shift_AU=shift,fresh_between_block_rms_sd_AU=repeat,aged_within_block_rms_sd_AU=rms(sd[F]),ending_blank_drift_scale_AU=blank_scale,shift_exceeds_blank_drift=shift>blank_scale,shift_exceeds_fresh_repeat_sd=shift>repeat,logged_prediction=lp,logged_estimate_pct=le,logged_range_warning=log.range_warning,offline_prediction=p,offline_estimate_pct=e,offline_in_range=within,offline_low_raw=low,offline_error_pp=e-c,fresh_training_prediction=fp,fresh_training_estimate_pct=fe,offline_estimate_change_pp=e-fe)
    rows.append(rec)
    for w in W:
        a=f'A{w}';wave.append(dict(sample_id=sid,juice=j,nominal_pct=c,wavelength_nm=w,fresh_mean=base[a],fresh_between_block_sd=bs[a],aged_mean=m[a],aged_within_block_sd=sd[a],delta=d[a],n_aged=len(h)))
    for variant,k in [('all_recovered',g),('unique',h),('first_20_unique_or_fewer',h.head(20)),('pre_first_footer_unique',g.head(prefix[sid]).drop_duplicates(I))]:
        q=k[A].mean();pp,ee,ww,ll=predict(q[F].values,k[J].values);sensitivity.append(dict(sample_id=sid,variant=variant,n=len(k),rms_shift_AU=rms((q-base)[F]),offline_prediction=pp,offline_estimate_pct=ee,offline_in_range=ww,offline_low_raw=ll))
    preds.append([sid,*base[F],*m[F]])
s=pd.DataFrame(rows).sort_values(['juice','nominal_pct']);w=pd.DataFrame(wave);sens=pd.DataFrame(sensitivity);s.to_csv(O/'ageing_sample_summary.csv',index=False);w.to_csv(O/'ageing_wavelength_summary.csv',index=False);sens.to_csv(O/'ageing_sensitivity.csv',index=False)
# Empirical diagnostic detection/quantification estimates, not validated method LOD/LOQ.
# Use initial + final historical water block means separately (n=3), not 25 scans as independent blanks.
blank=pd.read_csv(O/'blank_repeat_means.csv'); fits=pd.read_csv(O/'calibration_fit.csv'); lod=[]
for phase,g in blank.groupby('phase'):
    sigma=g.A450.std(ddof=1)
    for _,r in fits[fits.instrument.eq('DIY')].iterrows():
        lod.append(dict(phase=phase,n_water_blocks=len(g),sd_A450_AU=sigma,juice=r.juice,slope_AU_per_pp=r.slope_AU_per_pp,illustrative_3sigma_pp=3*sigma/abs(r.slope_AU_per_pp),illustrative_10sigma_pp=10*sigma/abs(r.slope_AU_per_pp),note='Diagnostic only: few technical blank blocks, nonzero intercepts and nonlinearity; not validated LOD/LOQ'))
pd.DataFrame(lod).to_csv(O/'diagnostic_detection_limits.csv',index=False)
# PCA is fitted on original 20 condition means only, then projects stored samples. No age classifier.
pca=PCA(n_components=2).fit(train[F].to_numpy()); coords=[]
for r in rows:
    j,c=r['juice'],r['nominal_pct']; v=w[w.sample_id.eq(r['sample_id'])].set_index('wavelength_nm'); xy=pca.transform(np.array([v.loc[W[1:-1],'fresh_mean'],v.loc[W[1:-1],'aged_mean']]));
    for age,point in zip(['Original','Stored'],xy):coords.append(dict(juice=j,nominal_pct=c,stage=age,PC1=point[0],PC2=point[1]))
coords=pd.DataFrame(coords);coords.to_csv(O/'ageing_pca.csv',index=False)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'savefig.dpi':300})
def save(fig,name):
    fig.savefig(G/(name+'.png'),bbox_inches='tight');fig.savefig(G/(name+'.svg'),bbox_inches='tight');plt.close(fig)
fig,axs=plt.subplots(2,3,figsize=(10,5.5),sharex=True); colors={2.5:'#2780a3',5:'#df8b29',10:'#7c3c8c'}
for ax,j in zip(axs.flat,classes):
    for c in levels:
        v=w[(w.juice==j)&(w.nominal_pct==c)].sort_values('wavelength_nm'); xx=v.wavelength_nm.to_numpy(); f=v.fresh_mean.to_numpy(); a=v.aged_mean.to_numpy(); ax.plot(xx,f,'--',color=colors[c],lw=1.3);ax.plot(xx,a,'o-',color=colors[c],ms=2.5,lw=1.3);ax.fill_between(xx,a-v.aged_within_block_sd.to_numpy(),a+v.aged_within_block_sd.to_numpy(),color=colors[c],alpha=.10)
    ax.set_title(j);ax.grid(alpha=.15);ax.set_xticks([405,515,600,745]);ax.set_ylabel('Apparent A (AU)');ax.set_xlabel('Wavelength (nm)')
from matplotlib.lines import Line2D
axs.flat[-1].axis('off');axs.flat[-1].legend(handles=[*[Line2D([0],[0],color=colors[c],label=f'{c:g}%') for c in levels],Line2D([0],[0],color='k',ls='--',label='Original mean'),Line2D([0],[0],color='k',marker='o',label='Stored mean')],loc='center',frameon=False);fig.tight_layout();save(fig,'16_ageing_spectra')
fig,ax=plt.subplots(figsize=(6.4,3.0));mat=s.pivot(index='juice',columns='nominal_pct',values='rms_shift_AU').loc[classes,levels];im=ax.imshow(mat,cmap='YlOrRd',vmin=0,vmax=mat.max().max(),aspect='auto');ax.set_xticks(range(3),[f'{c:g}%' for c in levels]);ax.set_yticks(range(5),classes);ax.set_xlabel('Nominal dilution label');
for i in range(5):
    for k in range(3):ax.text(k,i,f'{mat.iloc[i,k]:.3f}',ha='center',va='center',color='white' if mat.iloc[i,k]>.1 else 'black')
fig.colorbar(im,ax=ax,label='RMS difference (AU)');fig.tight_layout();save(fig,'17_ageing_rms_heatmap')
fig,ax=plt.subplots(figsize=(8,3.5));xx=np.arange(len(s));ax.bar(xx,s.rms_shift_AU,label='Stored vs original RMS',color='#237b91');ax.scatter(xx,s.fresh_between_block_rms_sd_AU,label='Original between-block RMS SD',marker='D',color='#d58729',s=22);ax.axhline(blank_scale,color='#555',ls='--',label='Max ending vs starting blank RMS');ax.set_xticks(xx,[f'{j}\n{c:g}%' for j,c in zip(s.juice,s.nominal_pct)],rotation=45,ha='right',fontsize=8);ax.set_ylabel('AU');ax.legend(fontsize=8,frameon=False);fig.tight_layout();save(fig,'18_ageing_vs_variability')
fig,ax=plt.subplots(figsize=(6,4.2));
for j,col in zip(classes,['#157b97','#843b8a','#bb4351','#e69a26','#4f8a55']):
    for c in levels:
        g=coords[(coords.juice==j)&(coords.nominal_pct==c)];a,b=g[['PC1','PC2']].values;ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='->',color=col,alpha=.65));ax.scatter(*a,marker='o',facecolors='none',edgecolors=col);ax.scatter(*b,marker='x',color=col);ax.annotate(f'{c:g}',b,fontsize=7,color=col)
    ax.plot([],[],color=col,label=j)
ax.set_xlabel(f'PC1 ({pca.explained_variance_ratio_[0]*100:.1f}% original variance)');ax.set_ylabel(f'PC2 ({pca.explained_variance_ratio_[1]*100:.1f}%)');ax.legend(fontsize=8,frameon=False);fig.tight_layout();save(fig,'19_ageing_PCA')
fig,ax=plt.subplots(figsize=(7,3.8));known=s[s.logged_estimate_pct.notna()];
for j,col in zip(classes,['#157b97','#843b8a','#bb4351','#e69a26','#4f8a55']):
    g=known[known.juice.eq(j)];ax.scatter(g.nominal_pct,g.logged_estimate_pct,label=j,color=col);h=s[s.juice.eq(j)&s.logged_prediction.isna()&s.offline_estimate_pct.notna()];ax.scatter(h.nominal_pct,h.offline_estimate_pct,marker='x',color=col)
ax.plot([1.5,11],[1.5,11],'--',color='gray');ax.axhspan(1.5,2.5,color='gray',alpha=.1);ax.axhspan(10,11,color='gray',alpha=.1);ax.set(xlim=(1.5,11),ylim=(1.5,11),xlabel='Nominal label (%)',ylabel='Estimated label (%)');ax.legend(fontsize=8,frameon=False,ncol=2);fig.tight_layout();save(fig,'20_ageing_predictions')
# Compact metrics for report and audit.
recorded=s[s.logged_prediction.notna()]; accepted=recorded[~recorded.logged_prediction.str.startswith('rejected')]; valid=accepted[accepted.logged_estimate_pct.between(2.5,10)]; e=valid.logged_estimate_pct-valid.nominal_pct
print('Juice spectra raw / unique:',int(raw.juice.isin(classes).sum()),int(unique.juice.isin(classes).sum()));print('Recorded known / accepted correct / in-range:',len(recorded),int((accepted.logged_prediction==accepted.juice).sum()),len(valid));print('In-range logged MAE / RMSE / bias:',e.abs().mean(),rms(e),e.mean());print('Blank drift scale:',blank_scale);print(s[['sample_id','n_unique','fresh_A450','aged_A450','rms_shift_AU','fresh_between_block_rms_sd_AU','offline_prediction','offline_estimate_pct','logged_prediction','logged_estimate_pct']].to_string(index=False));print('PCA original variance:',pca.explained_variance_ratio_);print('sensitivity maximum shift range:',sens.groupby('sample_id').rms_shift_AU.agg(lambda x:x.max()-x.min()).max());print('sensitivity prediction changes:',sens.groupby('sample_id').offline_prediction.nunique().loc[lambda x:x>1].to_dict())
