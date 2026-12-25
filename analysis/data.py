import pandas as pd,numpy as np,os
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');RAW='D:/Project/riset-kardio/data/'
def siap(R):
    """Terapkan inklusi protokol; kembalikan (data, alur)."""
    a={'rekaman':len(R)};R=R[R.death.notna()].copy();a['ekg_pertama']=len(R)
    R['e']=(R.death.astype(str)=='True').astype(int);R['sex']=R.is_male.astype(str).eq('True').astype(int)
    R=R[R.age>=18];a['dewasa']=len(R);R=R[R.timey>0];a['tindak_lanjut>0']=len(R)
    ok=(R.dur>=5)&(R.nbeat>=3)&R.hr.between(25,220)&(R.rr_cv<=1);x=R[~ok];a['tak_terukur']=len(x);a['tak_terukur_mati']=int(x.e.sum())
    R=R[ok].copy();R['gap']=R.nn_predicted_age-R.age;R['gap_hi']=(R.gap>8).astype(int);R['gap_lo']=(R.gap<-8).astype(int)
    a['analisis']=len(R);a['kematian']=int(R.e.sum());return R.reset_index(drop=True),a
def muat(bagian):
    F=pd.concat([pd.read_pickle(f'{B}/hasil/fitur_{b}.pkl').assign(bagian=b) for b in bagian]);return siap(F.merge(pd.read_csv(RAW+'code15_exams.csv'),on='exam_id'))
