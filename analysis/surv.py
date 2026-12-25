"""Alat analisis survival. Dibekukan bersama PROTOKOL.md."""
import numpy as np,pandas as pd
from numba import njit
def rcs(x,k):
    """Basis spline kubik terbatas Harrell: kolom linear + (len(k)-2) kolom nonlinear."""
    x=np.asarray(x,float);k=np.asarray(k,float);p=lambda u:np.maximum(u,0)**3;s=(k[-1]-k[0])**2
    B=[x]+[(p(x-k[j])-p(x-k[-2])*(k[-1]-k[j])/(k[-1]-k[-2])+p(x-k[-1])*(k[-2]-k[j])/(k[-1]-k[-2]))/s for j in range(len(k)-2)]
    return np.stack(B,1)
@njit(cache=True,nogil=True)
def _inti(o,t,e,rk,c,w):
    n=len(t);T=np.zeros(c+1);tot=0.;num=0.;den=0.;i=0
    while i<n:
        j=i
        while j<n and t[o[j]]==t[o[i]]: j+=1
        for a in range(i,j):
            q=o[a]
            if e[q]==1 and w[q]>0:
                b=0.;k=rk[q]-1
                while k>0: b+=T[k];k-=k&-k
                b2=0.;k=rk[q]
                while k>0: b2+=T[k];k-=k&-k
                num+=w[q]*(b+.5*(b2-b));den+=w[q]*tot
        for a in range(i,j):
            q=o[a];tot+=w[q];k=rk[q]
            if w[q]>0:
                while k<=c: T[k]+=w[q];k+=k&-k
        i=j
    return num/den
class SiapC:
    """Harrell C berbobot (w = kelipatan bootstrap), O(n log n). Pasangan: t_i<t_j dan e_i=1. Urutan dihitung sekali."""
    def __init__(s,t,e,x):
        s.t=np.asarray(t,float);s.e=np.asarray(e,np.int64);s.o=np.argsort(-s.t);u,r=np.unique(np.asarray(x,float),return_inverse=True);s.r=(r+1).astype(np.int64);s.c=len(u)
    def __call__(s,w=None): return _inti(s.o,s.t,s.e,s.r,s.c,np.ones(len(s.t)) if w is None else np.asarray(w,float))
def C(t,e,s,w=None): return SiapC(t,e,s)(w)
def km(t,e,at):
    """S(at) Kaplan-Meier; at skalar atau larik (kontinu kanan)."""
    t,e=np.asarray(t,float),np.asarray(e,float);o=np.argsort(t,kind='stable');t,e=t[o],e[o];u,i=np.unique(t,return_index=True)
    n=len(t)-i;d=np.add.reduceat(e,i);S=np.r_[1,np.cumprod(1-d/n)];return S[np.searchsorted(u,at,side='right')]
def ipcw(t,e,h):
    """bobot kasus/kontrol pada horizon h: G dari KM sensor; G(t-) untuk kasus."""
    t=np.asarray(t,float);e=np.asarray(e,int);case=(t<=h)&(e==1);ctl=t>h;w=np.zeros(len(t))
    w[case]=1/km(t,1-e,t[case]-1e-9);w[ctl]=1/km(t,1-e,h);return case,ctl,w
def auc_t(t,e,s,h):
    case,ctl,w=ipcw(t,e,h);s=np.asarray(s,float);u,r=np.unique(s,return_inverse=True)
    a=np.bincount(r,w*case,len(u));b=np.bincount(r,w*ctl,len(u));cb=np.cumsum(b)-b;return (a*(cb+.5*b)).sum()/a.sum()/b.sum()
def brier(t,e,p,h):
    case,ctl,w=ipcw(t,e,h);return (w*((case-p)**2)*(case|ctl)).sum()/len(p)
def nb(t,e,p,h,th):
    """manfaat bersih pada ambang th, risiko teramati lewat KM di kelompok p>=th."""
    m=p>=th;q=m.mean()
    if m.sum()<5: return 0.
    r=1-km(np.asarray(t)[m],np.asarray(e)[m],h);return q*r-q*(1-r)*th/(1-th)
@njit(cache=True,nogil=True)
def _efron(Z,t,e,b):
    """logL, gradien, Hessian (negatif) Efron; data terurut waktu MENURUN."""
    n,p=Z.shape;ll=0.;g=np.zeros(p);H=np.zeros((p,p));s0=0.;s1=np.zeros(p);s2=np.zeros((p,p));i=0
    while i<n:
        j=i;d0=0.;d1=np.zeros(p);d2=np.zeros((p,p));m=0
        while j<n and t[j]==t[i]:
            z=Z[j];eta=0.
            for a in range(p): eta+=z[a]*b[a]
            r=np.exp(eta);s0+=r
            for a in range(p):
                s1[a]+=r*z[a]
                for c in range(a+1): s2[a,c]+=r*z[a]*z[c]
            if e[j]==1:
                m+=1;d0+=r;ll+=eta
                for a in range(p):
                    g[a]+=z[a];d1[a]+=r*z[a]
                    for c in range(a+1): d2[a,c]+=r*z[a]*z[c]
            j+=1
        for k in range(m):
            f=k/m;q=s0-f*d0;ll-=np.log(q)
            for a in range(p):
                ua=(s1[a]-f*d1[a])/q;g[a]-=ua
                for c in range(a+1): H[a,c]+=(s2[a,c]-f*d2[a,c])/q-ua*(s1[c]-f*d1[c])/q
        i=j
    for a in range(p):
        for c in range(a): H[c,a]=H[a,c]
    return ll,g,H
def newton(Z,t,e):
    """Newton dengan langkah dibelah dua sampai logL naik."""
    o=np.argsort(-t,kind='stable');Z=np.ascontiguousarray(Z[o]);t=t[o];e=e[o];b=np.zeros(Z.shape[1]);ll,g,H=_efron(Z,t,e,b)
    for _ in range(100):
        d=np.linalg.solve(H,g);k=1.
        while True:
            l2,g2,H2=_efron(Z,t,e,b+k*d)
            if np.isfinite(l2) and l2>=ll-1e-10: break
            k/=2
            if k<1e-8: raise RuntimeError('Cox tidak konvergen')
        b=b+k*d;selesai=abs(l2-ll)<1e-9 and np.abs(k*d).max()<1e-6;ll,g,H=l2,g2,H2
        if selesai: return b,np.linalg.inv(H),ll
    raise RuntimeError('Cox tidak konvergen')
class Cox:
    """Cox Efron dengan baku; simpan rata-rata, sd, koefisien, hazard dasar pada horizon."""
    def __init__(s,spec): s.spec=spec
    def X(s,D):
        L=[]
        for v,k in s.spec: L.append(rcs(D[v],k) if k is not None else np.asarray(D[v],float)[:,None])
        return np.hstack(L)
    def fit(s,D,hz=(1,2,5)):
        X=s.X(D);s.m=X.mean(0);s.sd=X.std(0);Z=(X-s.m)/s.sd;s.b,s.V,s.ll=newton(Z,D.timey.values.astype(float),D.e.values.astype(np.int64));lp=Z@s.b
        o=np.argsort(D.timey.values);t=D.timey.values[o];e=D.e.values[o];r=np.cumsum(np.exp(lp[o])[::-1])[::-1];i=np.searchsorted(t,t,side='left');H=np.cumsum(e/r[i])
        s.H0={str(h):float(H[np.searchsorted(t,h,side='right')-1]) if t.max()>=h else None for h in hz};return s
    def lp(s,D): return ((s.X(D)-s.m)/s.sd)@s.b
    def risk(s,D,h): return 1-np.exp(-s.H0[str(h)]*np.exp(s.lp(D)))
    def dump(s): return dict(spec=[[v,None if k is None else list(map(float,k))] for v,k in s.spec],m=s.m.tolist(),sd=s.sd.tolist(),b=s.b.tolist(),V=s.V.tolist(),H0=s.H0,ll=s.ll)
    @staticmethod
    def load(d):
        s=Cox([(v,k) for v,k in d['spec']]);s.m,s.sd,s.b,s.V=(np.array(d[k]) for k in('m','sd','b','V'));s.H0=d['H0'];s.ll=d['ll'];return s
def ci(x): return [float(v) for v in np.quantile(x,[.025,.975])]
