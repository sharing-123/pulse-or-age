"""Amandemen 1 (sebelum hasil SaMi-Trop dilihat): buang hanya kecocokan identik; versi kode beku disimpan untuk sensitivitas."""
import os,json,pandas as pd,h5py
from ekg import fitur
from data import RAW,B
b=f'{B}/hasil/samitrop_siap.pkl';a=f'{B}/hasil/samitrop_siap_toleransi.pkl';assert not os.path.exists(f'{B}/hasil/uji_eksternal.json')
if not os.path.exists(a): os.rename(b,a)
L=pd.read_csv(f'{B}/hasil/samitrop_duplikat.csv');D=sorted(L[(L.beda<1e-9)&(L.usia==L.usia_code)&~(L.korelasi<.99)].baris.unique());assert len(D)==4,D
s=pd.read_csv(RAW+'samitrop_exams.csv');X=h5py.File(f'{B}/mentah/samitrop.hdf5','r')['tracings'][:]
R=pd.concat([s,pd.DataFrame([fitur(x) for x in X])],axis=1);R=R[~R.index.isin(D)];R.to_pickle(b)
T=pd.read_pickle(a);assert (T.hr.dropna()==R.hr.reindex(T.index).dropna()).all()
json.dump(dict(total=len(s),dibuang=len(D),dibuang_toleransi=len(s)-len(T),baris=[int(x) for x in D]),open(f'{B}/hasil/samitrop_alur.json','w'));print('sisa',len(R),'tak terukur',int(R.hr.isna().sum()))
