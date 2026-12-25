"""Validasi denyut terhadap label ST/SB dan autokorelasi (semua rekaman bagian yang ada); gambar 100 EKG acak bagian 0."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json,glob,numpy as np,pandas as pd,h5py
from data import RAW,B
F=pd.concat([pd.read_pickle(f'{B}/hasil/fitur_exams_part{i}.pkl') for i in(0,1,3,4) if os.path.exists(f'{B}/hasil/fitur_exams_part{i}.pkl')]).merge(pd.read_csv(RAW+'code15_exams.csv'),on='exam_id')
ok=(F.dur>=5)&(F.nbeat>=3)&F.hr.between(25,220)&(F.rr_cv<=1);G=F[ok]
def ss(p,l): return dict(n=int(l.sum()),sens=float(p[l].mean()),spes=float((~p)[~l].mean()))
O=dict(n=len(F),terukur=float(ok.mean()),kosong_atau_pendek=float((F.dur<5).mean()),ST=ss(G.hr>=100,G.ST),SB50=ss(G.hr<50,G.SB),SB60=ss(G.hr<60,G.SB),ST_hr=G[G.ST].hr.quantile([.01,.05,.5,.95]).tolist(),SB_hr=G[G.SB].hr.quantile([.05,.5,.95,.99]).tolist(),acf10=float(((G.hr-G.hr_acf).abs()/G.hr<.1).mean()),acf10_tanpaAF=float(((G.hr-G.hr_acf).abs()/G.hr<.1)[~G.AF].mean()),mean5=float(((G.hr-G.hr_mean).abs()/G.hr<.05).mean()))
json.dump(O,open(f'{B}/hasil/validasi_denyut.json','w'),indent=1);print(O)
if len(sys.argv)>1:
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    f=h5py.File(f'{B}/mentah/exams_part0.hdf5','r');ids=f['exam_id'][:];r=np.random.default_rng(5);R=pd.read_pickle(f'{B}/hasil/fitur_exams_part0.pkl').set_index('exam_id');S=np.sort(r.choice(np.where(ids[:f['tracings'].shape[0]]>0)[0],100,False));os.makedirs(f'{B}/hasil/visual',exist_ok=True)
    pd.DataFrame(dict(no=range(1,101),exam_id=ids[S],hr=R.loc[ids[S]].hr.values,nbeat=R.loc[ids[S]].nbeat.values)).to_csv(f'{B}/hasil/visual/daftar.csv',index=False)
    for h in range(5):
        fig,ax=plt.subplots(20,1,figsize=(17,26))
        for a,j in zip(ax,range(h*20,h*20+20)):
            x=f['tracings'][S[j]];q=R.loc[ids[S[j]]]
            for m,(l,c) in enumerate(((1,'k'),(7,'b'))): s=x[:,l];a.plot(np.arange(4096)/400,s/(np.quantile(np.abs(s),.997)+1e-6)-2*m,c,lw=.7)
            a.set_title(f'#{j+1} HR {q.hr:.0f}  n={q.nbeat:.0f}',fontsize=10,loc='left',pad=1);a.set_xlim(0,10.24);a.set_xticks(range(11));a.grid(axis='x',alpha=.4);a.set_yticks([])
        plt.tight_layout();plt.savefig(f'{B}/hasil/visual/h{h+1}.png',dpi=58);plt.close()
