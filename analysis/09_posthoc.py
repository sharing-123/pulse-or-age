"""POST HOC (sesudah hasil internal dan eksternal dilihat; Amandemen 2). Heterogenitas antar bagian, kerapuhan IK, tahun pertama."""
import json,importlib,numpy as np,pandas as pd;from multiprocessing.pool import ThreadPool;from scipy.stats import chi2
from surv import *;from data import muat,siap,B,RAW
u=importlib.import_module('05_uji');J=json.load(open(f'{B}/hasil/model_beku.json'));M={k:Cox.load(v) for k,v in J['model'].items()}
D,_=muat(['exams_part1','exams_part3','exams_part4']);D0,_=muat(['exams_part0']);O={}
O['pasien_ganda_uji']=int(D.patient_id.duplicated().sum());O['pasien_tumpang_tindih_pengembangan']=int(D.patient_id.isin(D0.patient_id).sum())
LP={k:M[k].lp(D) for k in u.UT};t,e=D.timey.values,D.e.values
def bs(P,D,LP,seed,n=2000):
    F=[SiapC(D.timey.values,D.e.values,LP[k]) for k in('M_HR','M_AI')];R=np.array(sum(P.map(u._b,[(F,n//20,[seed,i]) for i in range(20)]),[]));return F[0]()-F[1](),R[:,0]-R[:,1]
with ThreadPool(4) as P:
    O['benih']=[];
    for s in range(1,11): d,r=bs(P,D,LP,s);O['benih'].append(ci(r))
    b=np.array(O['benih']);O['batas_bawah']=[float(b[:,0].min()),float(b[:,0].max())];O['benih_bawah_gt0']=int((b[:,0]>0).sum())
    B_={}
    for p in D.bagian.unique():
        m=(D.bagian==p).values;d,r=bs(P,D[m],{k:v[m] for k,v in LP.items()},99);B_[p]=(d,r.std())
    x=np.array(list(B_.values()));w=1/x[:,1]**2;mu=(w*x[:,0]).sum()/w.sum();Q=float((w*(x[:,0]-mu)**2).sum());O['het']=dict(bagian={k:[float(a),float(s)] for k,(a,s) in B_.items()},Q=Q,df=2,p=float(chi2.sf(Q,2)),I2=max(0,1-2/Q))
    O['tanpa_satu_bagian']={}
    for p in D.bagian.unique():
        m=(D.bagian!=p).values;d,r=bs(P,D[m],{k:v[m] for k,v in LP.items()},98);O['tanpa_satu_bagian'][p]=[float(d)]+ci(r)
    # tahun pertama saja: sensor pada 1 tahun
    d1=D.copy();d1.loc[d1.timey>1,'e']=0;d1['timey']=d1.timey.clip(upper=1);d,r=bs(P,d1,LP,97);O['tahun_pertama']=[float(d)]+ci(r)+[int(d1.e.sum())]
O['komposisi']={p:dict(n=len(g),d=int(g.e.sum()),usia=float(g.age.mean()),pria=float(g.sex.mean()),hr=float(g.hr.mean()),hr_mati=float(g.hr[g.e==1].mean()),hr100_mati=float((g.hr[g.e==1]>100).mean()),gap=float(g.gap.mean()),gap_mati=float(g.gap[g.e==1].mean()),tl=float(g.timey.mean()),mati1=int(((g.timey<=1)&(g.e==1)).sum()),AF=float(g.AF.mean())) for p,g in pd.concat([D0.assign(bagian='exams_part0'),D]).groupby('bagian')}
q=D.hr>100;O['denyut100']=dict(n=int(q.sum()),mati=int(D.e[q].sum()),km2=float(1-km(t[q],e[q],2)),km2_lain=float(1-km(t[~q],e[~q],2)))
json.dump(O,open(f'{B}/hasil/posthoc.json','w'),indent=1);print(json.dumps(O,indent=0))
