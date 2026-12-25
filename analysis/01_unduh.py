"""Unduh Zenodo dengan rentang byte paralel; bisa dilanjutkan; verifikasi MD5.
pakai: python 01_unduh.py <record> <file> [<file> ...]"""
import sys,os,json,time,hashlib,threading,urllib.request
from concurrent.futures import ThreadPoolExecutor
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','mentah');CH=2*2**20;NC=16
rec=sys.argv[1]
meta={f['key']:f for f in json.load(urllib.request.urlopen(f'https://zenodo.org/api/records/{rec}',timeout=60))['files']}
def md5(p):
    h=hashlib.md5()
    with open(p,'rb') as f:
        while b:=f.read(1<<24): h.update(b)
    return h.hexdigest()
def one(key):
    m=meta[key];size=m['size'];want=m['checksum'].split(':')[1];p=os.path.join(D,key);t=p+'.part';s=p+'.done'
    if os.path.exists(p): print(key,'sudah ada',flush=True);return
    if not os.path.exists(t):
        with open(t,'wb') as f: f.truncate(size)
    done=set(map(int,open(s).read().split())) if os.path.exists(s) else set()
    todo=[i for i in range((size+CH-1)//CH) if i not in done];lk=threading.Lock();t0=time.time();n=[0,0]
    def get(i):
        a=i*CH;b=min(size,a+CH)-1
        d=bytearray()
        for k in range(200):
            try:
                r=urllib.request.Request(f'https://zenodo.org/api/records/{rec}/files/{key}/content',headers={'Range':f'bytes={a+len(d)}-{b}','User-Agent':'python-urllib'})
                with urllib.request.urlopen(r,timeout=45) as x:
                    if x.status!=206: raise IOError(x.status)
                    while c:=x.read1(65536): d+=c          # lanjut dari byte terakhir bila putus
                if len(d)<b-a+1: raise IOError('pendek')
                with lk:
                    with open(t,'r+b') as f: f.seek(a);f.write(d)
                    open(s,'a').write(f'{i}\n');n[0]+=len(d)
                    if i%40==0: print(time.strftime('%H:%M'),key,f'{len(open(s).read().split())}/{(size+CH-1)//CH}',f'{n[0]/(time.time()-t0)/1e3:.0f} KB/s galat {n[1]}',flush=True)
                return
            except Exception as e: n[1]+=1;time.sleep(min(60,3*(k+1)))
        raise SystemExit(f'gagal {key} {i}')
    with ThreadPoolExecutor(NC) as ex: list(ex.map(get,todo))
    h=md5(t)
    if h!=want: os.remove(s);raise SystemExit(f'MD5 SALAH {key} {h}')
    os.rename(t,p);os.remove(s);print(time.strftime('%H:%M'),'SELESAI',key,'md5 cocok',flush=True)
for k in sys.argv[2:]: one(k)
