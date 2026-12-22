from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
D, O, G = (ROOT/x for x in ('data','results','figures'))
O.mkdir(exist_ok=True); G.mkdir(exist_ok=True)
W = np.array([405,425,450,475,515,550,555,600,640,690,745])
A = [f'A{w}' for w in W]
raw = pd.read_csv(D/'AS7343_extracted_readings.csv')
raw = raw[raw.duplicate_of.isna()]
p = pd.read_csv(D/'dye-calibration.csv',header=None,skiprows=3)
ref = pd.DataFrame({c:pd.Series(p.iloc[:,3*j+1].values,index=p.iloc[:,3*j].values) for j,c in enumerate(['Red','Green','Blue','Water','Yellow'])}).sort_index()
ref.index.name='wavelength_nm'; ref.to_csv(O/'dye_reference_spectra.csv')
blank = pd.read_csv(D/'final_blank_counts.csv')
i0 = np.array([148.28,350.32,699.04,411.12,660.32,337.04,811.84,652.72,404.92,239.80,191.56])
blank[A] = -np.log10(blank[[f'I{w}' for w in W]].to_numpy()/i0)
summary=[]; rows=[]; repeatrows=[]
fig, axes=plt.subplots(2,2,figsize=(10.5,7.8),sharex=True,layout='constrained')
for ax,c in zip(axes.ravel(),['Red','Green','Blue','Water']):
    t=blank.copy() if c=='Water' else raw[raw['sample']==c+' Dye'].copy()
    group='repeat' if c=='Water' else 'block'
    assert len(t)==75 and t.groupby(group).size().eq(25).all()
    b=t.groupby(group)[A].mean(); m=b.mean().to_numpy(); sd=b.std(ddof=1).to_numpy()
    rv=ref[c].reindex(W).to_numpy(); low=(t[[f'I{w}' for w in W]].to_numpy()<10).sum(axis=0); missing=t[A].isna().sum().to_numpy()
    good=np.isfinite(m)&np.isfinite(rv); screened=good&(low==0)&(missing==0)
    def metrics(mask):
        diff=m[mask]-rv[mask]; return len(diff),np.corrcoef(m[mask],rv[mask])[0,1],np.sqrt(np.mean(diff**2)),np.mean(diff)
    n,r,rmse,bias=metrics(good); ns,rs,rmses,bs=metrics(screened)
    summary.append(dict(sample=c,reference_peak_nm=ref[c].idxmax() if c!='Water' else np.nan,reference_max_AU=ref[c].max(),reference_missing=int(ref[c].isna().sum()),DIY_peak_channel_nm=W[np.nanargmax(m)] if c!='Water' else np.nan,DIY_max_mean_AU=np.nanmax(m),DIY_missing_readings=int(missing.sum()),DIY_low_count_readings=int(low.sum()),matched_channels=n,pearson_r=r,RMSE_AU=rmse,bias_DIY_minus_ref_AU=bias,screened_channels=ns,screened_r=rs,screened_RMSE_AU=rmses,screened_bias_AU=bs))
    for j,w in enumerate(W):
        rows.append(dict(sample=c,wavelength_nm=w,reference_AU=rv[j],DIY_mean_AU=m[j],DIY_SD_between_repeats_AU=sd[j],DIY_valid_scans=75-missing[j],DIY_low_count_scans=low[j],matched=good[j],screened=screened[j]))
    for k,(_,row) in enumerate(b.iterrows(),1):
        repeatrows.append(dict(sample=c,repeat=k,**row.to_dict()))
    ax.plot(ref.index,ref[c],color='#454545',lw=1.5,label='Laboratory scan (1 nm)')
    ok=np.isfinite(m)&(low==0)&(missing==0); flagged=np.isfinite(m)&~ok
    ax.plot(W,m,color='#2475a3',lw=1,alpha=.55,ls='--')
    ax.errorbar(W[ok],m[ok],yerr=sd[ok],fmt='o',color='#2475a3',ms=5,capsize=3,label='DIY mean ± SD (n=3)')
    if flagged.any(): ax.errorbar(W[flagged],m[flagged],yerr=sd[flagged],fmt='o',mfc='white',mec='#b15b19',ecolor='#b15b19',ms=6,capsize=3,label='Low-count channel')
    if c=='Green': ax.text(.04,.06,'405 nm: no valid DIY readings',transform=ax.transAxes,fontsize=8,color='#444')
    ax.set_title(f'{c} dye' if c!='Water' else 'Water blank (final DIY check)',loc='left',fontweight='bold',fontsize=12)
    ax.set(xlim=(398,802),ylabel='Absorbance (AU)',xlabel='Wavelength (nm)'); ax.grid(alpha=.18); ax.legend(fontsize=8,loc='best',frameon=False)
fig.suptitle('Optical benchmark: laboratory and AS7343 spectrophotometers',fontsize=15,fontweight='bold')
for ext in ('png','svg'): fig.savefig(G/f'11_food_dye_comparison.{ext}',dpi=300)
plt.close(fig)
summary.append(dict(sample='Yellow (reference only)',reference_peak_nm=ref['Yellow'].idxmax(),reference_max_AU=ref['Yellow'].max(),reference_missing=int(ref['Yellow'].isna().sum())))
summary=pd.DataFrame(summary); summary.to_csv(O/'dye_comparison_summary.csv',index=False)
pd.DataFrame(rows).to_csv(O/'dye_matched_channels.csv',index=False)
pd.DataFrame(repeatrows).to_csv(O/'dye_repeat_means.csv',index=False)
print(summary.to_string(index=False))
