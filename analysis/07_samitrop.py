"""Siapkan SaMi-Trop: HANYA setelah BEKU.txt ada. Duplikat dicari dulu, lalu denyut dihitung dengan detektor beku."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import zipfile,json,numpy as np,pandas as pd,h5py
from ekg import fitur
from data import RAW,B
if __name__=='__main__':
    assert os.path.exists(f'{B}/BEKU.txt') and os.path.exists(f'{B}/hasil/model_beku.json')
    s=pd.read_csv(RAW+'samitrop_exams.csv');z=zipfile.ZipFile(f'{B}/mentah/exams.zip');n=[m for m in z.namelist() if m.endswith('.hdf5')][0];p=f'{B}/mentah/samitrop.hdf5'
    if not os.path.exists(p): open(p,'wb').write(z.read(n))
    X=h5py.File(p,'r')['tracings'][:];assert len(X)==len(s)
    c=pd.read_csv(RAW+'code15_exams.csv').sort_values('nn_predicted_age').reset_index(drop=True);v=c.nn_predicted_age.values;L=[]
    for i,r in s.iterrows():
        a,b=np.searchsorted(v,[r.nn_predicted_age-1e-3,r.nn_predicted_age+1e-3]);q=c.iloc[a:b];q=q[((q.age-r.age).abs()<=1)&(q.is_male.astype(bool)==bool(r.is_male))]
        for _,k in q.iterrows(): L.append(dict(baris=i,exam_id=r.exam_id,exam_code=k.exam_id,beda=abs(k.nn_predicted_age-r.nn_predicted_age),usia=r.age,usia_code=k.age,trace=k.trace_file,patient_code=k.patient_id))
    L=pd.DataFrame(L).sort_values('beda');kor=[]
    for _,k in L.iterrows():
        h=f'{B}/mentah/{k.trace}'
        if os.path.exists(h):
            f=h5py.File(h,'r');j=np.where(f['exam_id'][:]==k.exam_code)[0][0];kor.append(float(np.corrcoef(f['tracings'][j].ravel(),X[k.baris].ravel())[0,1]))
        else: kor.append(np.nan)
    L['korelasi']=kor;L['duplikat']=(L.beda<1e-4)&~(L.korelasi<.99);L.to_csv(f'{B}/hasil/samitrop_duplikat.csv',index=False);print('kandidat',len(L));print(L.head(15).to_string())
    import hashlib;h=np.array([hashlib.md5(x.tobytes()).hexdigest() for x in X]);print('duplikat di dalam SaMi',len(h)-len(np.unique(h)))
    F=pd.DataFrame([fitur(x) for x in X]);R=pd.concat([s,F],axis=1);R=R[~R.index.isin(L[L.duplikat].baris)];R.to_pickle(f'{B}/hasil/samitrop_siap.pkl');print('dibuang',L[L.duplikat].baris.nunique(),'sisa',len(R),'tak terukur',int(R.hr.isna().sum()))
