import sys,os,re,shutil,json
from pypdf import PdfWriter
REPO='/home/claude/85hongdongwoo-sys.github.io'; ST='/mnt/user-data/uploads/Downloads'; OUT='/home/claude/gichul-gong/gukga9'
L=open(REPO+'/data/gosi/gukga9_catalog.txt').read().strip().split('\n');subs=L[0][2:].split(',')
safe=lambda s:re.sub(r'[\\/:*?"<>|\s]+','_',s)
for y in sys.argv[1:]:
    row=[l for l in L[1:] if l.startswith(y+'|')][0]; _,a,bk,ix=row.split('|')
    d=os.path.join(OUT,y);os.makedirs(d,exist_ok=True);miss=[];sizes={}
    for i in ix.split('.'):
        s=subs[int(i)];found=None
        for b in bk.split('/'):
            f=os.path.join(ST,safe('g_08_%s_%s_%s'%(y,s,b))+'.pdf')
            if os.path.exists(f):found=f;break
        if not found:miss.append(s);continue
        shutil.copy(found,os.path.join(d,'%s.pdf'%i));n=os.path.getsize(found);sizes[s]=('%.1fMB'%(n/1048576)) if n>=1048576 else '%dKB'%round(n/1024)
    af=os.path.join(ST,'ans9_%s.pdf'%y)
    if os.path.exists(af):shutil.copy(af,os.path.join(d,'dap.pdf'))
    il=['국어','영어','한국사','행정법총론','행정학개론']
    if all(os.path.exists(os.path.join(d,'%d.pdf'%subs.index(s))) for s in il):
        w=PdfWriter()
        for s in il:w.append(os.path.join(d,'%d.pdf'%subs.index(s)))
        w.write(os.path.join(d,'ilhaeng.pdf'))
    j=REPO+'/data/gosi/ans/gukga9_%s.json'%y
    if os.path.exists(j):
        o=json.load(open(j));o['sizes']=sizes;json.dump(o,open(j,'w'),ensure_ascii=False)
    print(y,'copied',len(sizes),'missing',miss)
