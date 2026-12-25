"""Ekstrak fitur per bagian CODE-15%: zip -> hdf5 sementara -> parquet/pkl fitur. python 03_ekstrak.py exams_part0"""
import sys,os,zipfile,shutil,numpy as np,pandas as pd,h5py
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ekg import fitur
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def kerja(a):
    p,i,j=a
    with h5py.File(p,'r') as f: X=f['tracings'][i:j]
    return [fitur(x) for x in X]
if __name__=='__main__':
    k=sys.argv[1];z=f'{B}/mentah/{k}.zip';h=f'{B}/mentah/{k}.hdf5'
    if not os.path.exists(h):
        with zipfile.ZipFile(z) as Z:
            n=[m for m in Z.namelist() if m.endswith('.hdf5')][0]
            with Z.open(n) as a,open(h+'.tmp','wb') as b: shutil.copyfileobj(a,b,1<<24)
        os.rename(h+'.tmp',h)
    with h5py.File(h,'r') as f: ids=f['exam_id'][:];N=f['tracings'].shape[0]
    with Pool(8) as P: R=sum(P.map(kerja,[(h,i,min(N,i+250)) for i in range(0,N,250)],1),[])
    R=pd.DataFrame(R);R.insert(0,'exam_id',ids[:N]);R=R[R.exam_id>0];R.to_pickle(f'{B}/hasil/fitur_{k}.pkl');print(k,len(R),'gagal',R.hr.isna().sum(),'median',R.hr.median())
