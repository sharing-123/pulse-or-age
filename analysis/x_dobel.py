import sys;sys.path.insert(0,'skrip');import json,numpy as np,h5py,pandas as pd
from data import muat;from surv import Cox,C
D,_=muat(['exams_part0','exams_part1','exams_part3','exams_part4']);k=['nn_predicted_age','sex'];G=D[D.duplicated(k,keep=False)].sort_values(k);F={b:h5py.File(f'mentah/{b}.hdf5','r') for b in D.bagian.unique()};ix={b:dict(zip(f['exam_id'][:],range(len(f['exam_id'])))) for b,f in F.items()}
g=lambda r:F[r.bagian]['tracings'][ix[r.bagian][r.exam_id]];S=[]
Z=G[(G.groupby(k).hr.transform('max')-G.groupby(k).hr.transform('min'))<.5]
for _,q in Z.groupby(k):
    L=list(q.itertuples())
    for a in range(len(L)):
        for b in range(a+1,len(L)):
            if abs(L[a].hr-L[b].hr)<1e-6 and np.array_equal(g(L[a]),g(L[b])): S.append((L[a].exam_id,L[b].exam_id,L[a].bagian,L[b].bagian,L[a].age,L[b].age,L[a].e,L[b].e))
print('pasangan prediksi sama',len(G),'gelombang identik',len(S));print(S[:12])
b={x for s in S for x in s[:2]};T=D[(D.bagian!='exams_part0')&~D.exam_id.isin(b)];M=json.load(open('hasil/model_beku.json'))['model'];c=[C(T.timey.values,T.e.values,Cox.load(M[m]).lp(T)) for m in('M_HR','M_AI')];print('dC tanpa rekaman dobel',len(T),int(T.e.sum()),round(c[0]-c[1],5))
