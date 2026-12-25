import json,urllib.request,urllib.parse,subprocess,os,re,ssl
CTX=ssl.create_default_context();CTX.options|=getattr(ssl,'OP_LEGACY_SERVER_CONNECT',0x4)
os.makedirs('full',exist_ok=True)
for i,full in json.load(open('../build/yogang/retry.json',encoding='utf-8')):
    names=[full,full.replace('국립','').strip()]
    got=None
    for n in names:
        for fn in ['%s_2027학년도_정시모집요강.pdf','%s_2027학년도_정시_모집요강.pdf','%s_2027학년도_정시모집요강(최종).pdf']:
            u='https://cdn013.negagea.net/dgsmidc/omr/seoul/web/univ_info2026/'+urllib.parse.quote(n)+'/'+urllib.parse.quote(fn%n)
            try:
                b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60,context=CTX).read()
                if b[:4]==b'%PDF': got=(u,b);break
            except Exception as e: pass
        if got:break
    if not got: print('MISS',i,full);continue
    open('t.pdf','wb').write(got[1])
    txt=subprocess.run(['pdftotext','-layout','t.pdf','-'],capture_output=True,text=True).stdout
    pages=txt.split('\f')
    body='\n'.join('=== p%d ===\n%s'%(k+1,re.sub(r'[ \t]{2,}','  ',pg)) for k,pg in enumerate(pages) if pg.strip())
    open('full/%s.txt'%i,'w').write('## %s (%s)\n%s\n%s\n'%(full,i,urllib.parse.unquote(got[0]),body));print('OK',i,full,len(body))
