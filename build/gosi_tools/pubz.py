import sys,os,re,shutil,json,zipfile,io
sys.path.insert(0,'/home/claude/85hongdongwoo-sys.github.io/build/newpages')
from pypdf import PdfWriter
REPO='/home/claude/85hongdongwoo-sys.github.io'; ST='/mnt/user-data/uploads/Downloads'; OUT='/home/claude/gichul-gong/gukga9'
L=open(REPO+'/data/gosi/gukga9_catalog.txt').read().strip().split('\n');subs=L[0][2:].split(',')
norm=lambda s:re.sub(r'\d+$','',re.sub(r'[\s·ㆍ_]','',s))
TOK=r'(?:[1-4](?:[,·][1-4])*|정답없음|정답|전항|모두|\*|[①②③④](?:[,·][①②③④])*)'
def keyof(ts):
    m={'①':'1','②':'2','③':'3','④':'4'}
    return ''.join((m.get(x,x) if (x in '1234' or x in m) else '0') for x in ts)
def parse(pdfbytes):
    import pdfplumber
    out={}
    with pdfplumber.open(io.BytesIO(pdfbytes)) as p:
        lines=[]
        for pg in p.pages: lines+= [l.strip() for l in (pg.extract_text() or '').split('\n') if l.strip()]
    for i,ln in enumerate(lines):
        mb=re.match(r'^\d+\s+(?:\([^)]*?\s+)?(\S)\s+((?:%s\s+){19,24}%s)$'%(TOK,TOK),ln)
        if mb and i>0 and re.fullmatch(r'[가-힣·ㆍ\s]+',lines[i-1].strip()) and len(mb.group(1))==1:
            out.setdefault(norm(lines[i-1]),{})[mb.group(1)]=keyof(mb.group(2).split());continue
        m=re.match(r'^\d+\s+(.+?)\s+(\S)\s+((?:%s\s+){19,24}%s)$'%(TOK,TOK),ln)
        if m: out.setdefault(norm(m.group(1)),{})[m.group(2)]=keyof(m.group(3).split());continue
        m=re.match(r'^([^\d\s][^\d]*?)\s+(\S)\s+((?:%s\s+){19,24}%s)$'%(TOK,TOK),ln)
        if m and len(m.group(1))>1:
            nm='~'+norm(m.group(1));out.setdefault(nm,{})[m.group(2)]=keyof(m.group(3).split())
            if i>0:
                mm=re.match(r'^(\S)\s+((?:%s\s+){19,24}%s)$'%(TOK,TOK),lines[i-1])
                if mm: out[nm][mm.group(1)]=keyof(mm.group(2).split())
            continue
        m=re.match(r'^\d+\s+([^\d].*?)$',ln)
        if m and not re.search(r'\d\s+\d',ln):
            for j in (i-1,i+1):
                if 0<=j<len(lines):
                    mm=re.match(r'^(\S)\s+((?:%s\s+){19,24}%s)$'%(TOK,TOK),lines[j])
                    if mm: out.setdefault(norm(m.group(1)),{})[mm.group(1)]=keyof(mm.group(2).split())
    return out
def main(argv):
  for y in argv:
      z=zipfile.ZipFile(os.path.join(ST,'z_08_%s.zip'%y));d=os.path.join(OUT,y);os.makedirs(d,exist_ok=True)
      man=z.read('_manifest.txt').decode().split('\n')
      sizes={};ans={};dap=None;bks={}
      for ln in man[1:]:
          p=ln.split('|')
          if p[0]=='ANS':continue
          s,bk,n,sz=p
          if s not in subs: print('unknown subj',s);continue
          if s in sizes: continue
          bks[s]=bk
          i=subs.index(s);open(os.path.join(d,'%d.pdf'%i),'wb').write(z.read(n));sz=int(sz)
          sizes[s]=('%.1fMB'%(sz/1048576)) if sz>=1048576 else '%dKB'%round(sz/1024)
      for n in z.namelist():
          if not n.startswith('_ans'):continue
          b=z.read(n)
          if n.lower().endswith('.zip'):
              iz=zipfile.ZipFile(io.BytesIO(b))
              for m in iz.namelist():
                  if m.lower().endswith('.pdf'):
                      bb=iz.read(m);a=parse(bb)
                      if len(a)>len(ans):ans,dap=a,bb
          else:
              a=parse(b)
              if len(a)>len(ans):ans,dap=a,b
      if dap:open(os.path.join(d,'dap.pdf'),'wb').write(dap)
      il=['국어','영어','한국사','행정법총론','행정학개론']
      if all(os.path.exists(os.path.join(d,'%d.pdf'%subs.index(s))) for s in il):
          w=PdfWriter()
          for s in il:w.append(os.path.join(d,'%d.pdf'%subs.index(s)))
          w.write(os.path.join(d,'ilhaeng.pdf'))
      # date
      date=y
      if dap:
          import pdfplumber
          t=pdfplumber.open(io.BytesIO(dap)).pages[0].extract_text() or ''
          m=re.search(r'(\d+)\s*월\s*(\d+)\s*일',t)
          if m:date='%s년 %s월 %s일'%(y,m.group(1),m.group(2))
      S={norm(s):s for s in subs};ans2={}
      for k,v in list(ans.items()):
          if k.startswith('~'):
              c=[x for x in sizes if norm(x).startswith(k[1:])]
              if len(c)==1 and norm(c[0]) not in ans: ans[norm(c[0])]=v
              del ans[k]
      for k,v in ans.items():
          if k in S:
              s=S[k];b=bks.get(s);ans2[s]=v.get(b) or list(v.values())[0]
      unm=[k for k in ans if k not in S]
      json.dump({'date':date,'ans':ans2,'sizes':sizes,'bk':bks},open(REPO+'/data/gosi/ans/gukga9_%s.json'%y,'w'),ensure_ascii=False)
      print(y,'pdf',len(sizes),'ans',len(ans2),'unmatched',unm,'date',date,'nosubjans',[s for s in sizes if s not in ans2])

if __name__=='__main__': main(sys.argv[1:])
