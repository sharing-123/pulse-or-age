"""Latih model Cox pada bagian pengembangan lalu simpan. python 04_latih.py [fitur.pkl keluaran.json]"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json,hashlib,warnings;warnings.filterwarnings('ignore')
from surv import *
from data import muat
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
SPEK={'M0':[],'M_HR':['hr'],'M_AI':['gap'],'M_both':['hr','gap']}
def latih(D):
    q=lambda v:D[v].quantile([.05,.35,.65,.95]).tolist();K={v:q(v) for v in('age','hr','gap','hr_mean','nn_predicted_age')};M={}
    dasar=[('age',K['age']),('sex',None)]
    for n,v in SPEK.items(): M[n]=Cox(dasar+[(x,K[x]) for x in v]).fit(D)
    M['L_HR']=Cox([('age',None),('sex',None),('hr',None)]).fit(D);M['L_AI']=Cox([('age',None),('sex',None),('gap',None)]).fit(D)
    M['R_HRmean']=Cox(dasar+[('hr_mean',K['hr_mean'])]).fit(D);M['R_AIraw']=Cox(dasar+[('nn_predicted_age',K['nn_predicted_age'])]).fit(D)
    M['R_AIkat']=Cox(dasar+[('gap_hi',None),('gap_lo',None)]).fit(D)
    M['S_HR']=Cox([('hr',K['hr'])]).fit(D);M['S_AI']=Cox([('nn_predicted_age',K['nn_predicted_age'])]).fit(D);M['S_umur']=Cox([('age',K['age'])]).fit(D)
    return M,K
if __name__=='__main__':
    D,info=muat(['exams_part0']);M,K=latih(D);p=f'{B}/hasil/model_beku.json'
    json.dump(dict(n=len(D),d=int(D.e.sum()),alur=info,simpul=K,model={k:m.dump() for k,m in M.items()}),open(p,'w'),indent=1)
    print(info);print('sha256',hashlib.sha256(open(p,'rb').read()).hexdigest());print({k:round(C(D.timey,D.e,m.lp(D)),4) for k,m in M.items()},'(C semu pengembangan)')
