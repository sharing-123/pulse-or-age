"""Analisis utama dan sekunder dengan model beku. python 05_uji.py internal|eksternal|pilotcoba"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json,warnings;warnings.filterwarnings('ignore')
from multiprocessing.pool import ThreadPool   # utas: inti C bebas GIL; tanpa proses baru
from surv import *
from data import muat,siap,B
UT=['M0','M_HR','M_AI','M_both']
PAS=[('M_HR','M_AI'),('M_HR','M0'),('M_AI','M0'),('M_both','M_HR'),('M_both','M_AI')]
def _b(a):
    F,n,seed=a;r=np.random.default_rng(seed);N=len(F[0].t);R=[]
    for _ in range(n):
        w=np.bincount(r.integers(0,N,N),minlength=N).astype(float);R.append([f(w) for f in F])
    return R
def banding(P,D,LP,pas,nb_=2000):
    t,e=D.timey.values.astype(float),D.e.values.astype(np.int64);F=[SiapC(t,e,v) for v in LP.values()];K=list(LP)
    R=np.array(sum(P.map(_b,[(F,nb_//20,[20261225,i]) for i in range(20)]),[]));R=pd.DataFrame(R,columns=K);c={k:f() for k,f in zip(K,F)}
    return dict(n=len(D),d=int(e.sum()),C={k:[c[k]]+ci(R[k]) for k in K},delta={f'{a}-{b}':[c[a]-c[b]]+ci(R[a]-R[b]) for a,b in pas})
def _w(a):
    D,L,hz,seed=a;r=np.random.default_rng([7,seed]);o=[]
    for _ in range(25):
        i=r.integers(0,len(D),len(D));d=D.iloc[i];t,e=d.timey.values,d.e.values
        o.append([auc_t(t,e,L[k][i],h) for h in hz for k in UT]+[(1-km(t,e,h))/L[k+str(h)][i].mean() for h in hz for k in UT])
    return o
def perSD(D):
    """HR per SD (dilatih di data ini, linear), saling disesuaikan; SD data ini. Juga per 10 denyut."""
    o={}
    for n,v in {'hr':['hr'],'gap':['gap'],'keduanya':['hr','gap']}.items():
        z=['age']+(['sex'] if D.sex.nunique()>1 else []);j=len(z);m=Cox([(x,None) for x in z+v]).fit(D);se=np.sqrt(np.diag(m.V))
        o[n]={x:[float(np.exp(m.b[j+i])),float(np.exp(m.b[j+i]-1.96*se[j+i])),float(np.exp(m.b[j+i]+1.96*se[j+i])),float(m.sd[j+i])] for i,x in enumerate(v)}
    return o
def kurva(D,K,v='hr',ref=70):
    """HR spline relatif terhadap ref, dilatih di data ini, disesuaikan usia, seks, selisih AI; + Wald nonlinear."""
    from scipy.stats import chi2
    o=[x for x in('hr','gap') if x!=v];m=Cox([('age',K['age']),('sex',None),(v,K[v]),(o[0],K[o[0]])]).fit(D);j=slice(4,7);x=np.linspace(*D[v].quantile([.005,.995]),80)
    d=(rcs(x,K[v])-rcs([ref],K[v]))/m.sd[j];b=m.b[j];V=m.V[j,j];se=np.sqrt(np.einsum('ij,jk,ik->i',d,V,d));l=d@b
    bn=m.b[5:7];w=float(bn@np.linalg.solve(m.V[5:7,5:7],bn));return dict(x=x.tolist(),hr=np.exp(l).tolist(),lo=np.exp(l-1.96*se).tolist(),hi=np.exp(l+1.96*se).tolist(),wald_nonlin=w,p_nonlin=float(chi2.sf(w,2)))
def jalan(D,info,M,K,hz,out,ambang=(.01,.02,.03,.05,.075,.10,.15,.20),internal=True):
    LP={k:m.lp(D) for k,m in M.items()};O=dict(alur=info,n=len(D),d=int(D.e.sum()));t,e=D.timey.values,D.e.values
    with ThreadPool(4) as P:
        O['utama']=banding(P,D,LP,PAS+[('L_HR','L_AI'),('R_HRmean','M_AI'),('M_HR','R_AIraw'),('M_HR','R_AIkat'),('S_AI','S_HR'),('S_umur','S_HR'),('S_umur','S_AI')])
        d=O['utama']['delta']['M_HR-M_AI'];print('UTAMA',out,O['n'],O['d'],{k:np.round(v,4).tolist() for k,v in O['utama']['C'].items()},'DELTA',np.round(d,4),flush=True)
        S={'EKG normal':D.normal_ecg.astype(str)=='True','denyut 50-100':D.hr.between(50,100),'pria':D.sex==1,'wanita':D.sex==0,'usia <60':D.age<60,'usia >=60':D.age>=60,'dua metode denyut cocok':(D.hr-D.hr_acf).abs()/D.hr<.10,'landmark 1 tahun':D.timey>1}
        if internal:
            S['tanpa AF/BBB/AVB']=~(D[['AF','RBBB','LBBB','1dAVb']].astype(bool).any(axis=1))
            for b in D.bagian.unique(): S[b]=D.bagian==b
        O['sub']={}
        for k,m in S.items():
            m=np.asarray(m);dd=D[m].copy()
            if k.startswith('landmark'): dd['timey']-=1
            if dd.e.sum()>=5: O['sub'][k]=banding(P,dd,{x:LP[x][m] for x in UT},PAS,500);O['sub'][k]['perSD']=perSD(dd)
        L={k:LP[k] for k in UT};L.update({k+str(h):M[k].risk(D,h) for k in UT for h in hz})
        W=np.array(sum(P.map(_w,[(D[['timey','e']],L,hz,i) for i in range(20)]),[]))
    nm=[f'auc|{h}|{k}' for h in hz for k in UT]+[f'oe|{h}|{k}' for h in hz for k in UT]
    pt=[auc_t(t,e,LP[k],h) for h in hz for k in UT]+[(1-km(t,e,h))/L[k+str(h)].mean() for h in hz for k in UT]
    O['waktu']={a:[float(p)]+ci(W[:,i]) for i,(a,p) in enumerate(zip(nm,pt))}
    for h in hz: i,j=nm.index(f'auc|{h}|M_HR'),nm.index(f'auc|{h}|M_AI');O['waktu'][f'dauc|{h}']=[float(pt[i]-pt[j])]+ci(W[:,i]-W[:,j])
    O['brier']={f'{h}|{k}':float(brier(t,e,L[k+str(h)],h)) for h in hz for k in UT};O['kematian_horizon']={str(h):int(((t<=h)&(e==1)).sum()) for h in hz};O['risiko_km']={str(h):float(1-km(t,e,h)) for h in hz}
    O['kemiringan']={}
    for k in UT:
        m=Cox([('z',None)]).fit(pd.DataFrame(dict(z=LP[k],timey=t,e=e)));b,s=m.b[0]/m.sd[0],m.V[0,0]**.5/m.sd[0];O['kemiringan'][k]=[float(b),float(b-1.96*s),float(b+1.96*s)]
    O['desil']={}
    for k in UT:
        for h in hz:
            p=L[k+str(h)];g=pd.qcut(p,10 if len(D)>5000 else 5,labels=False,duplicates='drop');O['desil'][f'{h}|{k}']=[[float(p[g==i].mean()),float(1-km(t[g==i],e[g==i],h))] for i in np.unique(g)]
    O['dca']={str(h):dict(ambang=list(ambang),semua=[float((1-km(t,e,h))-km(t,e,h)*a/(1-a)) for a in ambang],**{k:[float(nb(t,e,L[k+str(h)],h,a)) for a in ambang] for k in UT}) for h in hz if h!=1}
    O['perSD']=perSD(D);O['kurva_hr']=kurva(D,K);O['kurva_gap']=kurva(D,K,'gap',0);O['korelasi_hr_gap']=float(D[['hr','gap']].corr(method='spearman').iloc[0,1])
    O['periode']={}
    for a,b in((0,1),(1,2),(2,5),(5,9)):
        s=D[D.timey>a].copy();s.loc[s.timey>b,'e']=0;s['timey']=s.timey.clip(upper=b)-a
        if s.e.sum()>=20: O['periode'][f'{a}-{b}']=dict(d=int(s.e.sum()),**perSD(s)['keduanya'])
    r=np.random.default_rng(3);g=D.groupby([pd.cut(D.age,range(10,111,10)),'sex'],observed=True).ngroup().values;Z=[]
    for _ in range(50):
        Q=D[['age','sex','hr','gap']].copy();o=np.lexsort((r.random(len(D)),g));o0=np.argsort(g,kind='stable');Q.loc[o0,['hr']]=D['hr'].values[o][:,None];o=np.lexsort((r.random(len(D)),g));Q.loc[o0,['gap']]=D['gap'].values[o][:,None]
        Z.append([C(t,e,M[k].lp(Q)) for k in('M_HR','M_AI')])
    Z=np.array(Z);O['plasebo']=dict(hr=[float(Z[:,0].mean())]+ci(Z[:,0]),gap=[float(Z[:,1].mean())]+ci(Z[:,1]))
    q=lambda v:[float(x) for x in D[v].quantile([.5,.25,.75])]
    O['tabel1']=dict(usia=q('age'),pria=float(D.sex.mean()),hr=q('hr'),gap=q('gap'),usia_ai=q('nn_predicted_age'),tl=q('timey'),normal=float((D.normal_ecg.astype(str)=='True').mean()),hr_gt100=float((D.hr>100).mean()),hr_lt50=float((D.hr<50).mean()),mati=int(e.sum()),py=float(t.sum()),**({c:float(D[c].astype(bool).mean()) for c in('AF','RBBB','LBBB','1dAVb','SB','ST')} if internal else {}))
    json.dump(O,open(f'{B}/hasil/{out}.json','w'),indent=1);print('tersimpan',out)
if __name__=='__main__':
    mode=sys.argv[1];J=json.load(open(f'{B}/hasil/model_beku.json')) if mode!='pilotcoba' else None
    if mode=='internal':
        assert not os.path.exists(f'{B}/hasil/uji_internal.json'),'sudah pernah dijalankan';D,i=muat(['exams_part1','exams_part3','exams_part4']);hz=(1,2,5)
    elif mode=='eksternal':
        assert not os.path.exists(f'{B}/hasil/uji_eksternal.json'),'sudah pernah dijalankan';D,i=siap(pd.read_pickle(f'{B}/hasil/samitrop_siap.pkl'));hz=(1,2)
    else:
        from importlib import import_module;D,i=muat(['pilot']);M,K=import_module('04_latih').latih(D);jalan(D,i,M,K,(1,2,5),'uji_pilotcoba');sys.exit()
    jalan(D,i,{k:Cox.load(v) for k,v in J['model'].items()},J['simpul'],hz,'uji_'+mode,internal=mode=='internal')
