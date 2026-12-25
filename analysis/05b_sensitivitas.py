"""Sensitivitas Amandemen 1: Delta C SaMi-Trop dengan aturan duplikat kode beku (64 dibuang)."""
import json,importlib,pandas as pd;from multiprocessing.pool import ThreadPool
from surv import *;from data import siap,B
u=importlib.import_module('05_uji');J=json.load(open(f'{B}/hasil/model_beku.json'));M={k:Cox.load(v) for k,v in J['model'].items()}
D,i=siap(pd.read_pickle(f'{B}/hasil/samitrop_siap_toleransi.pkl'))
with ThreadPool(4) as P: O=u.banding(P,D,{k:M[k].lp(D) for k in u.UT},u.PAS)
json.dump(dict(alur=i,**O),open(f'{B}/hasil/uji_eksternal_toleransi.json','w'),indent=1);print(O)
