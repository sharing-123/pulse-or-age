"""Gambar naskah dari hasil/*.json. python 08_gambar.py [coba]"""
import sys,os,json,numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');coba=len(sys.argv)>1
if coba: I=E=json.load(open(f'{B}/mentah/uji_pilotcoba.json'));OUT=f'{B}/mentah/gb'
else: I,E=(json.load(open(f'{B}/hasil/uji_{x}.json')) for x in('internal','eksternal'));OUT=f'{B}/naskah/gambar'
os.makedirs(OUT,exist_ok=True)
INK,MUT,GRID='#1a1a19','#6b6a66','#e4e3df';W={'M0':'#8a8984','M_HR':'#257de0','M_AI':'#f47230','M_both':'#6a4ce2'};MK={'M0':'s','M_HR':'o','M_AI':'D','M_both':'^'}
NM={'M0':'Base (age + sex)','M_HR':'+ Heart rate','M_AI':'+ ECG age','M_both':'+ Both'}
plt.rcParams.update({'font.family':'Arial','font.size':9,'axes.edgecolor':'#b9b8b3','axes.labelcolor':INK,'text.color':INK,'xtick.color':MUT,'ytick.color':INK,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':GRID,'grid.linewidth':.6,'axes.axisbelow':True,'axes.titlesize':10,'axes.titleweight':'bold','axes.titlelocation':'left','legend.frameon':False,'savefig.dpi':300,'savefig.bbox':'tight'})
def simpan(f,n): f.savefig(f'{OUT}/{n}.png');f.savefig(f'{OUT}/{n}.pdf');plt.close(f)
CO=((I,'CODE-15% (internal test)'),(E,'SaMi-Trop (external)'))
def g2():
    f,a=plt.subplots(2,2,figsize=(7.4,4.4),height_ratios=[4,5],sharex='row')
    for j,(D,t) in enumerate(CO):
        x=a[0,j]
        for i,k in enumerate(W):
            c,l,h=D['utama']['C'][k];x.plot([l,h],[i,i],color=W[k],lw=2);x.plot(c,i,MK[k],color=W[k],ms=7,mec='w');x.text(1.02,i,f'{c:.3f} ({l:.3f}–{h:.3f})',transform=x.get_yaxis_transform(),va='center',fontsize=7.5)
        x.set_yticks(range(4),[NM[k] for k in W] if j==0 else ['']*4);x.set_ylim(3.6,-.6);x.grid(axis='y',visible=False);x.set_title(f'{t}\n{D["n"]:,} patients, {D["d"]:,} deaths',fontsize=9);x.set_xlabel('C-index (95% CI)')
        x=a[1,j];L=[('M_HR-M_AI','Heart rate − ECG age\n(primary)'),('M_HR-M0','Heart rate − base'),('M_AI-M0','ECG age − base'),('M_both-M_HR','Both − heart rate'),('M_both-M_AI','Both − ECG age')]
        for i,(k,_) in enumerate(L):
            c,l,h=D['utama']['delta'][k];x.plot([l,h],[i,i],color=INK,lw=2.2 if i==0 else 1.3);x.plot(c,i,'o',color=INK,ms=7 if i==0 else 5,mec='w');x.text(1.02,i,(f'{c:.4f} ({l:.4f} to {h:.4f})' if i==0 else f'{c:.3f} ({l:.3f} to {h:.3f})').replace('-','−'),transform=x.get_yaxis_transform(),va='center',fontsize=7.5,weight='bold' if i==0 else 'normal')
        x.axvline(0,color=MUT,lw=.9);x.set_yticks(range(5),[n for _,n in L] if j==0 else ['']*5);x.set_ylim(4.6,-.6);x.grid(axis='y',visible=False);x.set_xlabel('Difference in C-index (95% CI)')
    f.subplots_adjust(wspace=.68,hspace=.55);simpan(f,'Figure2')
def g3():
    f,a=plt.subplots(2,2,figsize=(7.2,5.2),sharey='row',sharex='col')
    for r,(D,t) in enumerate(CO):
        for j,(v,c,xl) in enumerate((('kurva_hr',W['M_HR'],'Heart rate (beats/min)'),('kurva_gap',W['M_AI'],'ECG age minus chronological age (years)'))):
            x=a[r,j];K=D[v];x.fill_between(K['x'],K['lo'],K['hi'],color=c,alpha=.18,lw=0);x.plot(K['x'],K['hr'],color=c,lw=2);x.axhline(1,color=MUT,lw=.9);x.set_yscale('log');x.set_yticks([.25,.5,1,2,4,8],['0.25','0.5','1','2','4','8']);x.minorticks_off();x.set_ylim(.2,12)
            p=K['p_nonlin'];x.text(.03,.93,'Nonlinearity '+('P < 0.001' if p<.001 else f'P = {p:.3f}' if p<.1 else f'P = {p:.2f}'),transform=x.transAxes,fontsize=8,color=MUT)
            if j==0: x.set_ylabel('Hazard ratio (95% CI)')
            if r==1: x.set_xlabel(xl)
            x.set_title(f'{"ABCD"[2*r+j]}  {t}',fontsize=9)
    f.tight_layout();simpan(f,'Figure3')
SB=[('EKG normal','Normal ECG'),('tanpa AF/BBB/AVB','No AF, BBB or 1st-degree AV block'),('denyut 50-100','Heart rate 50–100/min'),('landmark 1 tahun','Alive and followed beyond 1 year'),('pria','Men'),('wanita','Women'),('usia <60','Age < 60 years'),('usia >=60','Age ≥ 60 years'),('dua metode denyut cocok','Two heart-rate methods agree'),('exams_part1','CODE-15% file part 1'),('exams_part3','CODE-15% file part 3'),('exams_part4','CODE-15% file part 4')]
def g4():
    f,a=plt.subplots(1,2,figsize=(7.6,4.7))
    for j,(D,t) in enumerate(CO):
        x=a[j];R=[('All patients',D['utama'])]+[(n,D['sub'].get(k)) for k,n in SB]
        for i,(n,s) in enumerate(R):
            if s is None: x.text(1.03,i,'fewer than 5 deaths' if n=='Normal ECG' else 'not applicable' if 'part' in n else 'labels not available',transform=x.get_yaxis_transform(),va='center',fontsize=7.5,color=MUT);continue
            c,l,h=s['delta']['M_HR-M_AI'];x.plot([l,h],[i,i],color=INK,lw=2 if i==0 else 1.3);x.plot(c,i,'o',color=INK,ms=7 if i==0 else 5,mec='w');x.text(1.03,i,f'{s["d"]:,}   {c:.3f} ({l:.3f} to {h:.3f})'.replace('-','−'),transform=x.get_yaxis_transform(),va='center',fontsize=7.2)
        x.axvline(0,color=MUT,lw=.9);x.set_yticks(range(len(R)),[n for n,_ in R] if j==0 else ['']*len(R));x.set_ylim(len(R)-.4,-.6);x.grid(axis='y',visible=False);x.set_title(t,fontsize=9);x.set_xlabel('ΔC, heart rate − ECG age');x.text(1.03,-1.0,'Deaths  ΔC (95% CI)',transform=x.get_yaxis_transform(),fontsize=7.2,color=MUT,va='center')
    f.subplots_adjust(wspace=.75);simpan(f,'Figure4')
def g5():
    f,a=plt.subplots(2,2,figsize=(7.2,6))
    for r,(D,t) in enumerate(CO):
        x=a[r,0];m=0
        for k in('M_HR','M_AI'):
            P=np.array(D['desil'][f'2|{k}'])*100;m=max(m,P.max());x.plot(P[:,0],P[:,1],'-',marker=MK[k],color=W[k],lw=1.5,ms=6,mec='w',label=NM[k])
        x.plot([0,m*1.05],[0,m*1.05],color=MUT,lw=.9,ls=(0,(4,3)));x.set_xlabel('Predicted 2-year risk (%)');x.set_ylabel('Observed 2-year risk (%)');x.set_title(f'{"AC"[r]}  Calibration, {t}',fontsize=8.5);x.legend(fontsize=8,loc='lower right' if r else 'upper left')
        x=a[r,1];d=D['dca']['2'];th=np.array(d['ambang'])*100
        for k in W: x.plot(th,np.array(d[k])*1000,color=W[k],lw=1.8,marker=MK[k],ms=4,label=NM[k])
        s=np.array(d['semua'])*1000;top=max(max(d[k]) for k in W)*1000;x.plot(th,s,color=MUT,lw=1,ls=(0,(1,1.5)),label='Treat all');x.axhline(0,color=MUT,lw=.9);x.set_ylim(-.12*top,1.15*top);x.set_xlabel('Risk threshold (%)');x.set_ylabel('Net benefit per 1,000');x.set_title(f'{"BD"[r]}  Decision curve, 2 years',fontsize=8.5);x.legend(fontsize=7.5)
    f.tight_layout();simpan(f,'Figure5')
def g1():
    f,x=plt.subplots(figsize=(7.2,4.6));x.axis('off');x.set_xlim(0,100);x.set_ylim(0,100)
    def kotak(cx,y,h,s,c='#f4f3ef',w=31): x.add_patch(plt.Rectangle((cx-w/2,y-h/2),w,h,fc=c,ec='#b9b8b3',lw=.8));x.text(cx,y,s,ha='center',va='center',fontsize=7.4,linespacing=1.35)
    def pan(cx,a,b): x.annotate('',(cx,b),(cx,a),arrowprops=dict(arrowstyle='-|>',color=MUT,lw=1))
    M=I if coba else json.load(open(f'{B}/hasil/model_beku.json'));DU=dict(rekaman=0) if coba else json.load(open(f'{B}/hasil/samitrop_alur.json'))
    for cx,A,h,k,ex in((17,M['alur'],'Development\nCODE-15% part 0','Coefficients, knots and baseline\nhazard fitted, then locked',''),(50,I['alur'],'Internal test\nCODE-15% parts 1, 3, 4','Locked models, primary analysis',''),(83,E['alur'],'External test\nSaMi-Trop (Chagas disease)','Locked models, single run',f'{DU.get("total",0):,} patients\n{DU.get("dibuang",0)} CODE-15% duplicates removed\n')):
        kotak(cx,93,11,h,'#e6effb');n0=A['rekaman'];kotak(cx,72,17,ex+(f'{n0:,} recordings\n{A["ekg_pertama"]:,} first ECGs with vital status' if not ex else f'{n0:,} remaining'))
        kotak(cx,46,18,f'Excluded\nage < 18 years: {A["ekg_pertama"]-A["dewasa"]:,}\nno follow-up time: {A["dewasa"]-A["tindak_lanjut>0"]:,}\nheart rate not measurable: {A["tak_terukur"]:,}','#ffffff');kotak(cx,22,13,f'{A["analisis"]:,} adults\n{A["kematian"]:,} deaths','#e6effb');kotak(cx,5,9,k,'#ffffff')
        for a,b in((87.5,80.5),(63.5,55),(37,28.5),(15.5,9.5)): pan(cx,a,b)
    simpan(f,'Figure1')
def g6():
    f,a=plt.subplots(1,2,figsize=(7.4,3.1),sharey=True)
    for x,(D,t) in zip(a,CO):
        P=D['periode'];T=[]
        for i,(k,v) in enumerate(P.items()):
            T.append(k.replace('-','–')+f'\n{v["d"]} deaths')
            for q,m,o in(('hr','M_HR',-.11),('gap','M_AI',.11)):
                c,l,h=v[q][:3];x.plot([i+o]*2,[l,h],color=W[m],lw=2);x.plot(i+o,c,MK[m],color=W[m],ms=7,mec='w',label={'hr':'Heart rate','gap':'ECG age gap'}[q] if i==0 else None)
        x.axhline(1,color=MUT,lw=.9);x.set_yscale('log');x.set_yticks([.8,1,1.25,1.5,2,2.5],['0.8','1','1.25','1.5','2','2.5']);x.minorticks_off();x.set_ylim(.8,2.9);x.set_xticks(range(len(T)),T);x.set_xlim(-.6,len(T)-.4);x.grid(axis='x',visible=False);x.set_xlabel('Years after the ECG');x.set_title(t,fontsize=9);x.legend(fontsize=8,loc='upper right')
    a[0].set_ylabel('Hazard ratio per SD (95% CI)');f.tight_layout();simpan(f,'Figure6')
for g in(g1,g2,g3,g4,g5,g6): g()
