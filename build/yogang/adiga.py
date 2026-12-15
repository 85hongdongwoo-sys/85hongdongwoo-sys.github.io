import json,urllib.request,subprocess,os,re,ssl,time
CTX=ssl.create_default_context();CTX.options|=getattr(ssl,'OP_LEGACY_SERVER_CONNECT',0x4)
os.makedirs('full',exist_ok=True)
for cd,fid in json.load(open('../build/yogang/adiga.json')).items():
    u='https://www.adiga.kr/cmm/com/file/fileDown.do?fileId=%s&fileSn=1&menuId=PCUVTINF2000&downLogYn=Y&unvCd=%s&searchSyr=2027'%(fid,cd)
    b=None
    for k in range(3):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0','Referer':'https://www.adiga.kr/'}),timeout=120,context=CTX).read();break
        except Exception as e: print('retry',cd,e);time.sleep(5)
    if not b or b[:4]!=b'%PDF': print('MISS',cd,b[:60] if b else None);continue
    open('t.pdf','wb').write(b)
    txt=subprocess.run(['pdftotext','-layout','t.pdf','-'],capture_output=True,text=True).stdout
    pages=txt.split('\f')
    if sum(len(p.strip()) for p in pages)<3000:
        subprocess.run(['pdftoppm','-r','200','-png','-l','40','t.pdf','pg'])
        pages=[]
        for f in sorted(x for x in os.listdir('.') if x.startswith('pg') and x.endswith('.png')):
            pages.append(subprocess.run(['tesseract',f,'-','-l','kor','--psm','6'],capture_output=True,text=True).stdout);os.remove(f)
        tag='OCR'
    else: tag='TXT'
    body='\n'.join('=== p%d ===\n%s'%(k+1,re.sub(r'[ \t]{2,}','  ',pg)) for k,pg in enumerate(pages) if pg.strip())
    uid='u'+cd
    open('full/%s.txt'%uid,'w').write('## %s\n%s\n%s\n'%(uid,u,body));print('OK',tag,uid,len(body))
