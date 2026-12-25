"""Daya selisih C-index dari data PILOT saja (eksploratif)."""
import numpy as np,pandas as pd,statsmodels.api as sm
D='D:/Project/riset-kardio/data/';R=pd.read_pickle(D+'ecg_feat2.pkl')
def C(t,e,s):
    a=b=0
    for i in np.where(e==1)[0]:
        m=t>t[i];a+=(s[i]>s[m]).sum()+.5*(s[i]==s[m]).sum();b+=m.sum()
    return a/b
def lp(c):
    Z=R[c].astype(float);Z=(Z-Z.mean())/Z.std();return (Z@sm.PHReg(R.timey,Z,status=R.e).fit().params).values
h=lp(['age','sex','hr']);g=lp(['age','sex','gap']);t,e=R.timey.values,R.e.values
r=np.random.default_rng(1);d=[]
for _ in range(500):
    i=r.integers(0,len(t),len(t));d.append(C(t[i],e[i],h[i])-C(t[i],e[i],g[i]))
se=np.std(d);D0=e.sum();print('selisih',C(t,e,h)-C(t,e,g),'SE',se,'kematian',D0)
for x in(.005,.0075,.01,.015,.02,.024):
    print(f'delta {x}: kematian utk daya 90% = {D0*(se*3.2415/x)**2:.0f}')
from scipy.stats import norm
for x in(.01,.02,.024,.03): print(f'SaMi 104 kematian delta {x}: SE {se*(D0/104)**.5:.4f} daya {norm.cdf(x/(se*(D0/104)**.5)-1.96):.2f}')
