#!/usr/bin/env python3
"""PC 앱(Tauri) 화면 만들기: build/newpages/data/minicalc.html + .js → dist/index.html"""
import os
H=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(H,'..','newpages','data')
w=open(os.path.join(D,'minicalc.html'),encoding='utf-8').read(); j=open(os.path.join(D,'minicalc.js'),encoding='utf-8').read()
page=('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
 '<title>홍라이프 미니계산기</title><style>html,body{margin:0;height:100%;font-family:"Malgun Gothic","맑은 고딕",Pretendard,sans-serif}'
 'body{background:#E9ECFA}body.dk{background:#14172A}.mc{max-width:none!important;min-height:100vh;border-radius:0!important}'
 '.mc-app-link{color:inherit}</style></head><body>'+w+j+
 '<script>(function(){var m=document.getElementById("mc");function s(){document.body.classList.toggle("dk",m.classList.contains("dark"))}'
 'new MutationObserver(s).observe(m,{attributes:true});s();'
 'var t=document.getElementById("mcTip");if(t)t.textContent="📌 항상 위를 누르면 다른 창 위에 떠 있어요 · honglife.co.kr"})()</script></body></html>')
os.makedirs(os.path.join(H,'dist'),exist_ok=True)
open(os.path.join(H,'dist','index.html'),'w',encoding='utf-8').write(page); print('ok',len(page))
