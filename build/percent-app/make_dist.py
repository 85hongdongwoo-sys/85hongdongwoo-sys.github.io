#!/usr/bin/env python3
"""PC 앱(Tauri) 화면: build/newpages/data/percent.html + .js → dist/index.html"""
import os
H=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(H,'..','newpages','data')
w=open(os.path.join(D,'percent.html'),encoding='utf-8').read(); j=open(os.path.join(D,'percent.js'),encoding='utf-8').read()
page=('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
 '<title>홍라이프 퍼센트 계산</title><style>html,body{margin:0;min-height:100%;font-family:"Malgun Gothic","맑은 고딕",Pretendard,sans-serif}'
 'body{background:#E9ECFA}body.dk{background:#14172A}.pc{border-radius:0!important;min-height:100vh}.pc-grid{grid-template-columns:1fr!important}</style></head><body>'+w+j+
 '<script>(function(){var m=document.getElementById("pc");function s(){document.body.classList.toggle("dk",m.classList.contains("dark"))}'
 'new MutationObserver(s).observe(m,{attributes:true});s();var t=document.getElementById("pcTip");if(t)t.textContent="📌 항상 위를 누르면 다른 창 위에 떠 있어요 · honglife.co.kr"})()</script></body></html>')
os.makedirs(os.path.join(H,'dist'),exist_ok=True)
open(os.path.join(H,'dist','index.html'),'w',encoding='utf-8').write(page); print('ok',len(page))
