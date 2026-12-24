"""배포 마지막 단계: 모든 페이지에 사용 측정 스크립트(hl-track.js)와 '내 기기 통계 제외'(hl-notrack) 연결.
사용: python3 build/patch_track.py _site"""
import os, sys
root = sys.argv[1]
GA = "gtag('config','G-2PPV7NV8CP');"
GA2 = "try{if(localStorage.getItem('hl-notrack')==='1')window['ga-disable-G-2PPV7NV8CP']=true}catch(e){}" + GA
TAG = '<script src="/assets/js/hl-track.js?v=1" defer></script>'
import re as _re
GUARD = '<script id="hlwg">/* 2026-12-25 서버(워커) 요청 줄이기: 검색 로봇은 안 부르고, 같은 내용은 잠깐 모아 씀 (무료 한도 하루 10만 회) */(function(){var F=window.fetch;if(!F)return;var B=/bot|crawl|spider|slurp|yeti|daum|bingpreview|headless|lighthouse|pagespeed|preview|facebookexternal|python|curl|wget/i.test(navigator.userAgent)||navigator.webdriver;var H=\'hl-rate.85hongdongwoo.workers.dev\';function ss(k,v){try{if(v===undefined)return sessionStorage.getItem(k);sessionStorage.setItem(k,v)}catch(e){}}window.fetch=function(u,o){var s=\'\';try{s=typeof u==\'string\'?u:(u&&u.url)||\'\'}catch(e){}if(s.indexOf(H)<0)return F.apply(this,arguments);if(B)return Promise.reject(new Error(\'bot\'));var m=((o&&o.method)||\'GET\').toUpperCase();if(m!=\'GET\')return F.apply(this,arguments);var path=s.split(H)[1]||\'\',ttl=/^\\/v\\?/.test(path)?60e3:/^\\/(x|r)\\?|^\\/v\\/top|^\\/req\\/list/.test(path)?600e3:0;if(!ttl)return F.apply(this,arguments);var key=\'hlwc:\'+path.replace(/[?&]n=\\d/,\'\'),c=null;try{c=JSON.parse(ss(key)||\'null\')}catch(e){}if(c&&Date.now()-c.t<ttl&&!/[?&]n=1/.test(path))return Promise.resolve(new Response(c.b,{status:200,headers:{\'Content-Type\':\'application/json\'}}));return F.apply(this,arguments).then(function(r){if(r.ok)r.clone().text().then(function(b){ss(key,JSON.stringify({t:Date.now(),b:b}))});return r})}})();</script>'
k = g = 0
for dp, dn, fn in os.walk(root):
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        try:
            s = open(p, encoding='utf-8').read()
        except Exception:
            continue
        if 'G-2PPV7NV8CP' not in s or '</head>' not in s:
            continue
        o = s
        if 'hl-notrack' not in s and GA in s:
            s = s.replace(GA, GA2, 1); g += 1
        if 'id="hlwg"' not in s:
            s = _re.sub(r'<head[^>]*>', lambda m: m.group(0) + GUARD, s, count=1)
        if 'hl-track.js' not in s:
            s = s.replace('</head>', TAG + '</head>', 1); k += 1
        if s != o:
            open(p, 'w', encoding='utf-8').write(s)
print('track: script', k, 'notrack guard', g)
