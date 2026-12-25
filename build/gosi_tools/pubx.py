"""범용: python3 pubx.py <code> <slug> <years...>
z_<code>_<y>.zip → gichul-gong/<slug>/<y>/<h>.pdf (+dap.pdf, ilhaeng.pdf), data/gosi/ans/<slug>_<y>.json, data/gosi/<slug>_catalog.json"""
import sys,os,re,json,zipfile,io,hashlib
sys.path.insert(0,'/home/claude/tools')
from pubz import parse,norm
from pypdf import PdfWriter
REPO='/home/claude/85hongdongwoo-sys.github.io'; ST='/mnt/user-data/uploads/Downloads'; GG=os.environ.get('GG','/home/claude/gichul-gong')
clean=lambda s:re.sub(r'\(지방9급고졸경임\s*등\)$','(9급 고졸)',re.sub(r'\(지방7급\s*등\)$','',re.sub(r'\((?:지방|국가|교육청)?\s*\d급\)$','',s))).strip()
H=lambda s:hashlib.md5(clean(s).encode()).hexdigest()[:8]
def parse2(b):
    import pdfplumber
    out={}
    with pdfplumber.open(io.BytesIO(b)) as p:
        for pg in p.pages:
            t=pg.extract_text() or ''
            m=re.search(r'영역\s+(\S+)\s+책형\s+(\S)\s*책형',t)
            if m and '문번' in t:
                d={}
                for ln in t.split('\n'):
                    for q,a in re.findall(r'(\d+)\s+([1-5])(?=\s|$)',ln): d[int(q)]=a
                if d and sorted(d)==list(range(1,max(d)+1)):
                    out.setdefault(norm(m.group(1)),{}).setdefault(m.group(2),''.join(d[i] for i in range(1,max(d)+1)))
                continue
            for ln in t.split('\n'):
                if '\uffff' in ln and 'Ⓐ' in ln:
                    a,_,bpart=ln.partition('Ⓐ')
                    a=a.replace('\uffff','').strip()
                    a=re.sub(r'^\d+\s*','',a)[::-1]
                    ds=re.findall(r'[1-4]',bpart.replace('\uffff',''))
                    if a and len(ds)>=15: out.setdefault(norm(a),{}).setdefault('A',''.join(ds))
    return out
code,slug=sys.argv[1],sys.argv[2]
catp=REPO+'/data/gosi/%s_catalog.json'%slug
cat=json.load(open(catp)) if os.path.exists(catp) else {'code':code,'years':{}}
for y in sys.argv[3:]:
    zs=[zipfile.ZipFile(os.path.join(ST,'z_%s_%s.zip'%(code,y)))]
    if os.path.exists(os.path.join(ST,'z_%s_%s_retry.zip'%(code,y))): zs.append(zipfile.ZipFile(os.path.join(ST,'z_%s_%s_retry.zip'%(code,y))))
    d=os.path.join(GG,slug,y);os.makedirs(d,exist_ok=True)
    hdr=zs[0].read('_manifest.txt').decode().split('\n')[0].split('|')
    sizes={};bks={};ans={};dap=None;dapn=0
    for z in zs:
      for ln in z.read('_manifest.txt').decode().split('\n')[1:]:
        p=ln.split('|')
        if p[0]=='ANS' or len(p)<4:continue
        s,bk,n,sz=p;s=clean(s)
        if s in sizes:continue
        bks[s]=bk;open(os.path.join(d,H(s)+'.pdf'),'wb').write(z.read(n));sz=int(sz)
        sizes[s]=('%.1fMB'%(sz/1048576)) if sz>=1048576 else '%dKB'%round(sz/1024)
    for z in zs:
     for n in z.namelist():
         if not n.startswith('_ans'):continue
         b=z.read(n);cands=[]
         if n.lower().endswith('.zip'):
             iz=zipfile.ZipFile(io.BytesIO(b));cands=[iz.read(m) for m in iz.namelist() if m.lower().endswith('.pdf')]
         elif n.lower().endswith('.pdf'):cands=[b]
         for bb in cands:
             try:a=parse(bb)
             except Exception:a={}
             try:
                 for k,v in parse2(bb).items(): a.setdefault(k,v)
             except Exception:pass
             if len(a)>=3:
                 for k,v in a.items(): ans.setdefault(k,v)
                 if dap is None or len(a)>dapn: dap,dapn=bb,len(a)
    if dap:open(os.path.join(d,'dap.pdf'),'wb').write(dap)
    S={norm(s):s for s in sizes};ans2={}
    for k,v in list(ans.items()):
        if k.startswith('~'):
            c=[x for x in sizes if norm(x).startswith(k[1:]) and norm(x) not in ans]
            if len(c)==1: ans[norm(c[0])]=v
            del ans[k]
    base=lambda x:re.sub(r'\(.*','',norm(x))
    B={}
    for s in sizes: B.setdefault(base(s),[]).append(s)
    for k,v in ans.items():
        if k in S: s=S[k]
        elif base(k) and len(B.get(base(k),[]))==1: s=B[base(k)][0]
        else: continue
        if s not in ans2: ans2[s]=v.get(bks.get(s)) or list(v.values())[0]
    date=y
    if dap:
        import pdfplumber
        t=pdfplumber.open(io.BytesIO(dap)).pages[0].extract_text() or ''
        m=re.search(r'(\d+)\s*월\s*(\d+)\s*일',t)
        if m:date='%s년 %s월 %s일'%(y,m.group(1),m.group(2))
    json.dump({'date':date,'ans':ans2,'sizes':sizes,'bk':bks,'tn':hdr[2] if len(hdr)>2 else ''},open(REPO+'/data/gosi/ans/%s_%s.json'%(slug,y),'w'),ensure_ascii=False)
    cat['years'][y]={'s':sorted(sizes),'bk':sorted(set(bks.values())),'date':date,'nans':len(ans2)}
    print(y,'pdf',len(sizes),'ans',len(ans2),'date',date,'noans',[s for s in sizes if s not in ans2][:8])
json.dump(cat,open(catp,'w'),ensure_ascii=False)
