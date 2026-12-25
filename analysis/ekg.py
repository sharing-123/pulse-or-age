"""Deteksi QRS dan denyut. Dikembangkan HANYA pada data pilot (part2)."""
import numpy as np
from scipy.signal import butter,sosfiltfilt,find_peaks
FS=400
SOS=butter(2,[5,25],'band',fs=FS,output='sos')
def fitur(x):
    """x: (4096,12). Kembalikan dict denyut (bpm) dan mutu; hr=nan bila tak terukur."""
    o=dict(hr=np.nan,hr_mean=np.nan,hr_acf=np.nan,nbeat=0,rr_cv=np.nan,dur=0.,flat=12)
    x=np.nan_to_num(np.asarray(x,float));nz=np.where(np.abs(x).sum(1)>0)[0]
    if len(nz)<5*FS: return o
    x=x[nz[0]:nz[-1]+1];o['dur']=len(x)/FS;sd=x.std(0);ok=sd>1e-6;o['flat']=int((~ok).sum())
    if ok.sum()<6: return o
    y=sosfiltfilt(SOS,x[:,ok],axis=0);d=np.abs(np.diff(y,axis=0));q=np.quantile(d,.98,axis=0);keep=q>0;d=d[:,keep]/q[keep]
    s=np.convolve(np.median(np.minimum(d,3),axis=1),np.ones(40)/40,'same')   # median antar sadapan: tahan derau satu sadapan
    e=20;top=np.median([w.max() for w in np.array_split(s[e:-e],max(3,int(len(s)/(1.5*FS))))])
    p,_=find_peaks(s,distance=int(.25*FS),height=.40*top,prominence=.25*top)
    o['nbeat']=len(p)
    if len(p)>=3:
        rr=np.diff(p)/FS;o['hr']=60/np.median(rr);o['hr_mean']=60/rr.mean();o['rr_cv']=rr.std()/rr.mean()
    z=s-s.mean();n=1<<14;a=np.fft.irfft(np.abs(np.fft.rfft(z,n))**2)[:int(2.4*FS)];a=a/a[0]*len(z)/(len(z)-np.arange(len(a)))
    lo=int(.27*FS);pk,_=find_peaks(a[lo:],height=.0)
    if len(pk):
        h=a[lo:][pk];o['hr_acf']=60*FS/(pk[np.where(h>=.8*h.max())[0][0]]+lo)
    return o
