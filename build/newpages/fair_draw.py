# -*- coding: utf-8 -*-
"""콕추첨 — 댓글 이벤트 공정 추첨기 (2026-12-25).
검은망고 인기 'HMAC Picker'(hmac-picker.io)를 직접 열어 분석한 뒤 더 낫게 만든 도구:
- 로그인 없음, 서버 저장 없음 (브라우저 안에서만)
- 인스타·유튜브·네이버 카페·블로그 댓글을 통째로 붙여넣으면 아이디·닉네임만 골라 정리
- 거르기: 같은 사람 1번만 · 친구 태그 n명 이상 · 특정 단어 포함 · 내 계정 빼기
- 공개 번호(시드) + HMAC-SHA256 점수로 순위 → 같은 명단·같은 번호면 누구나 같은 결과
- 결과 이미지(정사각, 닉네임 가림) · 결과 파일(JSON) · 결과 파일로 확인하기 · 라이브 연출
온라인 메모장 페이지의 머리·브랜드바·바닥(공통 디자인)을 그대로 쓰고 본문만 새로 만든다.
사용: python3 build/newpages/fair_draw.py → overlay/text/fair-draw.html"""
import re, json, html, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = open(os.path.join(ROOT, 'overlay/life/online-notepad.html'), encoding='utf-8').read()
URL = 'https://honglife.co.kr/text/fair-draw.html'
TITLE = '댓글 추첨기 · 인스타 유튜브 댓글 당첨자 공정하게 뽑기'
DESC = '인스타·유튜브·네이버 카페 댓글을 통째로 붙여넣으면 아이디만 골라 중복을 지우고, 친구 태그·단어 조건으로 걸러 공정하게 당첨자를 뽑아요. 결과 이미지·검증 파일·라이브 추첨 연출까지 로그인 없이 무료예요.'
UPD = '2026-12-25'
E = html.escape

FAQ = [
 ('인스타그램 댓글 추첨은 어떻게 하나요?', '인스타그램 게시물 댓글을 길게 눌러 복사하거나, PC에서 댓글 부분을 드래그해 복사한 뒤 콕추첨 칸에 붙여넣으세요. 아이디와 댓글 내용을 알아서 나눠 응모 명단을 만들어 줘요. 시간·좋아요·답글 달기 같은 글자는 자동으로 빠져요.'),
 ('유튜브 댓글 추첨도 되나요?', '돼요. 유튜브 영상의 댓글을 PC에서 드래그해 복사하거나 댓글 내보내기 파일의 내용을 붙여넣으면 @아이디 기준으로 정리해요. 유튜브 로그인이나 채널 연결은 필요 없어요.'),
 ('네이버 카페·블로그 댓글처럼 아이디가 한글 닉네임이면요?', '"명단 직접 쓰기" 탭에 한 줄에 한 사람씩 닉네임을 넣거나, 댓글 붙여넣기에서 "줄 맨 앞 단어를 이름으로" 방식을 고르면 한글 닉네임도 응모자로 잡아요.'),
 ('같은 사람이 댓글을 여러 번 달면 어떻게 되나요?', '"같은 사람 여러 댓글은 1번만"을 켜 두면 몇 번을 달아도 한 번만 응모한 것으로 쳐요. 끄면 댓글 수만큼 응모권이 생겨요. 이벤트 규칙에 맞게 고르면 돼요.'),
 ('친구 태그 2명 이상 같은 조건도 거를 수 있나요?', '네. 댓글 속 @아이디 개수를 세서 정한 수보다 적은 댓글은 빼요. "응모", "참여" 같은 단어가 들어간 댓글만 남기는 조건과 내 계정·운영자 계정을 빼는 조건도 있어요.'),
 ('추첨이 공정하다는 건 어떻게 보여 주나요?', '추첨 전에 "공개 번호"(예: 방송 날짜와 시각)를 정해 공지하고 그 번호로 뽑으면, 같은 명단과 같은 번호를 넣은 누구나 똑같은 당첨자를 얻어요. 결과 파일을 함께 올리면 참여자가 "결과 파일로 확인하기" 탭에서 직접 다시 계산해 볼 수 있어요.'),
 ('HMAC-SHA256이 뭔가요?', '공개 번호를 열쇠로 써서 이름마다 점수를 만드는 계산 방법이에요. 같은 열쇠와 같은 이름이면 늘 같은 점수가 나오고, 열쇠를 미리 알지 못하면 누가 높은 점수를 받을지 짐작할 수 없어요. 점수가 가장 낮은 순서로 당첨자를 정해요.'),
 ('응모 명단이 서버로 보내지나요?', '아니요. 붙여넣은 댓글과 추첨 결과는 이 기기 브라우저 안에서만 계산하고 어디에도 저장하지 않아요. 결과 파일을 내려받을 때만 내 기기에 파일로 남아요.'),
 ('결과 이미지에 당첨자 아이디가 그대로 나오나요?', '기본은 가운데 글자를 가려서 보여 줘요(예: hon***ead). 설정에서 가리지 않기를 고를 수도 있어요. 이미지는 인스타에 바로 올리기 좋은 정사각 1080×1080이에요.'),
 ('라이브 방송에서 추첨 장면을 보여 줄 수 있나요?', '"라이브 연출"을 누르면 화면 가득 이름이 빠르게 돌다가 천천히 멈추며 당첨자가 나와요. 결과는 미리 계산된 공정한 순서 그대로라서 연출 때문에 바뀌지 않아요.'),
 ('예비 당첨자는 왜 뽑나요?', '당첨자가 연락이 안 되거나 조건이 안 맞을 때 다음 사람에게 넘기려고요. 예비 당첨도 같은 점수 순서라서 누구를 먼저 줄지 다툴 일이 없어요.'),
 ('사다리 타기나 룰렛과 무엇이 다른가요?', '사다리·룰렛은 누르는 순간 우연으로 정해져서 다시 해 볼 수 없어요. 콕추첨은 공개 번호로 정해지기 때문에 언제 다시 계산해도 같은 결과가 나와 "조작 아니냐"는 말을 막을 수 있어요.'),
]
HOWTO = [('댓글 붙여넣기', '이벤트 게시물 댓글을 통째로 복사해 붙여넣어요. 아이디와 댓글이 자동으로 나뉘어요.'),
         ('조건 고르기', '같은 사람 1번만, 친구 태그 몇 명 이상, 특정 단어, 뺄 계정을 골라요.'),
         ('공개 번호 정하기', '추첨 전에 공지한 날짜·시각을 넣거나 "지금 시각으로"를 눌러요.'),
         ('공정하게 뽑기', '당첨·예비 인원을 정하고 누르면 점수 순서대로 당첨자가 나와요.'),
         ('결과 알리기', '결과 이미지와 결과 파일을 저장해 공지에 함께 올려요.')]

LD = [
 {"@context": "https://schema.org", "@type": "WebApplication", "name": "콕추첨 — 댓글 추첨기", "url": URL, "description": DESC,
  "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "inLanguage": "ko", "browserRequirements": "JavaScript",
  "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "isAccessibleForFree": True, "dateModified": UPD,
  "featureList": ["인스타·유튜브·네이버 댓글 붙여넣기로 응모 명단 만들기", "중복 응모 제거", "친구 태그 수·단어 조건 거르기", "공개 번호(시드)와 HMAC-SHA256로 공정 추첨", "당첨·예비 당첨", "결과 이미지 1080×1080", "결과 파일로 누구나 다시 확인", "라이브 추첨 연출"]},
 {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
  {"@type": "ListItem", "position": 1, "name": "홍라이프 도구", "item": "https://honglife.co.kr/"},
  {"@type": "ListItem", "position": 2, "name": "텍스트", "item": "https://honglife.co.kr/text/"},
  {"@type": "ListItem", "position": 3, "name": "댓글 추첨기", "item": URL}]},
 {"@context": "https://schema.org", "@type": "HowTo", "name": "댓글 이벤트 당첨자 공정하게 뽑는 법", "totalTime": "PT2M",
  "step": [{"@type": "HowToStep", "position": k + 1, "name": a, "text": b, "url": URL + '#app'} for k, (a, b) in enumerate(HOWTO)]},
 {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
]

CSS = r'''<style>
.kc{--ink:#16193A;--sub:#4B5079;--mut:#7A7FA6;--line:#E3E5F5;--soft:#F7F7FD;--navy:#1E2160;--vi:#5B5FC7;--vi2:#7C3AED;--coral:#FF6B81;--gold:#FFC53D;color:var(--ink)}
.kc *{box-sizing:border-box}.kc [hidden]{display:none!important}
.kc-brand{display:inline-flex;align-items:center;gap:8px;font-size:14px;color:var(--sub);margin:0 0 6px}
.kc-g{display:grid;grid-template-columns:1.05fr 1fr;gap:18px;align-items:start}
.kc-p{background:#fff;border:1px solid var(--line);border-radius:20px;padding:18px}
.kc-h{margin:0 0 10px;font-size:15px;font-weight:600;color:var(--ink);display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}.kc-h small{font-weight:400;color:var(--mut);font-size:12px}
.kc-tb{display:flex;gap:3px;margin-bottom:10px;background:#F0F1FA;border-radius:11px;padding:3px}
.kc-tb button{flex:1;border:0;background:none;font:inherit;font-size:12.5px;padding:7px 0;border-radius:9px;color:var(--sub);cursor:pointer}
.kc-tb button[aria-selected=true]{background:#fff;color:var(--ink);font-weight:600;box-shadow:0 1px 3px rgba(30,30,80,.12)}
.kc textarea{width:100%;height:150px;border:1px dashed #B9BCE8;border-radius:13px;padding:11px 12px;font:12.5px/1.65 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;color:#3A3F6B;background:#FAFAFF;resize:vertical}
.kc textarea:focus,.kc input:focus{outline:2px solid #C7C9F5;outline-offset:1px}
.kc-mode{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0 0;font-size:12px;color:var(--mut);align-items:center}
.kc-mode label{display:inline-flex;gap:4px;align-items:center;cursor:pointer}
.kc-chips{display:flex;gap:6px;margin:10px 0 4px;flex-wrap:wrap;min-height:26px}
.kc-chips span{font-size:12px;background:#EEF0FF;color:#3E43A8;border-radius:999px;padding:4px 10px}
.kc-chips span.r{background:#FFF1F3;color:#B4354A}.kc-chips span.k{background:#EAF8EF;color:#1F7A45}
.kc-fl{border-top:1px solid #EEF0F8;margin-top:8px;padding-top:6px}
.kc-ck{display:flex;align-items:center;gap:9px;font-size:13px;color:var(--ink);margin:9px 0;cursor:pointer;flex-wrap:wrap}
.kc-ck input[type=checkbox]{width:17px;height:17px;accent-color:var(--vi);margin:0}
.kc-ck input.n{width:46px;border:1px solid var(--line);border-radius:8px;padding:3px 6px;font:inherit;font-size:12.5px;text-align:center}
.kc-ck input.t{width:120px;border:1px solid var(--line);border-radius:8px;padding:3px 8px;font:inherit;font-size:12.5px}
.kc-rw{display:flex;gap:8px;align-items:center;font-size:13px;color:var(--sub);margin-top:10px;flex-wrap:wrap}
.kc-rw input{border:1px solid var(--line);border-radius:9px;padding:6px 9px;font:inherit;font-size:13px;color:var(--ink);background:#fff}
.kc-rw input.n{width:56px;text-align:center}.kc-rw input.s{flex:1;min-width:170px}
.kc-lk{border:0;background:none;font:inherit;font-size:12px;color:var(--vi);cursor:pointer;padding:0;text-decoration:underline;text-underline-offset:2px}
.kc-go{margin-top:14px;width:100%;border:0;border-radius:13px;padding:13px;background:linear-gradient(135deg,#4F54C4,#6B4FD8);color:#fff;font:inherit;font-size:15px;font-weight:600;cursor:pointer;letter-spacing:-.2px}
.kc-go:disabled{opacity:.5;cursor:default}
.kc-drum{position:relative;height:132px;border-radius:17px;background:radial-gradient(120% 120% at 50% 30%,#30348A 0%,#1A1C4E 55%,#11122F 100%);overflow:hidden;display:flex;align-items:center;justify-content:center}
.kc-drum i{position:absolute;font-style:normal;font-size:11px;color:#C9CCFF;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.08);border-radius:999px;padding:3px 9px;white-space:nowrap;transition:transform 1.2s ease,opacity .6s}
.kc-drum b{position:relative;z-index:2;font-size:13px;color:#fff;font-weight:500;background:rgba(255,255,255,.14);padding:7px 14px;border-radius:999px;backdrop-filter:blur(3px)}
.kc-drum.spin i{animation:kcf 1.1s ease-in-out infinite alternate}
@keyframes kcf{from{transform:translateY(-6px)}to{transform:translateY(7px)}}
.kc-tk{margin-top:10px;display:flex;flex-direction:column;gap:7px}
.kc-tk>div{display:flex;align-items:center;background:#fff;border:1px solid var(--line);border-radius:13px;overflow:hidden;animation:kcin .45s ease both}
@keyframes kcin{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.kc-tk em{font-style:normal;min-width:56px;font-size:12px;color:#fff;background:var(--vi);align-self:stretch;display:flex;align-items:center;justify-content:center;border-right:2px dashed #fff;padding:0 6px}
.kc-tk em.rs{background:#A2A5DA}.kc-tk em.g1{background:linear-gradient(135deg,#F59E0B,#FF6B81)}
.kc-tk span{padding:10px 12px;font-size:14px;color:var(--ink);flex:1;word-break:break-all}
.kc-tk small{padding-right:12px;color:var(--mut);font-size:11px;text-align:right}
.kc-ac{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:10px}
.kc-ac button{border:1px solid var(--line);border-radius:11px;padding:9px 4px;background:var(--soft);color:var(--ink);font:inherit;font-size:12.5px;cursor:pointer}
.kc-ac button:disabled{opacity:.45;cursor:default}
.kc-vf{margin-top:10px;font:11.5px/1.6 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;color:#555A85;background:#F4F5FD;border-radius:11px;padding:10px 11px;word-break:break-all}
.kc-em{font-size:13px;color:var(--mut);text-align:center;padding:18px 6px;line-height:1.6}
.kc-drop{border:1.5px dashed #B9BCE8;border-radius:14px;padding:22px 12px;text-align:center;color:var(--sub);font-size:13px;background:#FAFAFF;cursor:pointer}
.kc-ok{margin-top:10px;border-radius:12px;padding:11px 12px;font-size:13px;line-height:1.6}.kc-ok.y{background:#EAF8EF;color:#1F6B3F}.kc-ok.n{background:#FFF1F3;color:#9F2D41}
.kc-why{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:16px 0 4px}
.kc-why div{background:#fff;border:1px solid var(--line);border-radius:16px;padding:13px 14px}.kc-why b{display:block;font-size:13.5px;font-weight:600;margin-bottom:4px}.kc-why span{font-size:12.5px;color:var(--sub);line-height:1.55}
.kc-live{position:fixed;inset:0;z-index:9999;background:radial-gradient(120% 100% at 50% 20%,#2C2F86,#0E0F2C);display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;gap:18px}
.kc-live .t{font-size:clamp(16px,3vw,24px);opacity:.85}.kc-live .n{font-size:clamp(34px,8vw,92px);font-weight:600;letter-spacing:-1px;text-align:center;padding:0 16px;word-break:break-all}
.kc-live .n.win{background:linear-gradient(90deg,#FFE08A,#FF9BB0);-webkit-background-clip:text;background-clip:text;color:transparent}
.kc-live .x{position:absolute;top:16px;right:16px;border:0;background:rgba(255,255,255,.14);color:#fff;border-radius:999px;padding:8px 14px;font:inherit;cursor:pointer}
.kc-live canvas{position:absolute;inset:0;pointer-events:none}
.kc-toast{position:fixed;left:50%;bottom:84px;transform:translateX(-50%);background:#1E2160;color:#fff;border-radius:999px;padding:9px 16px;font-size:13px;opacity:0;transition:opacity .25s;z-index:10000;pointer-events:none}.kc-toast.on{opacity:1}
.kc-t{overflow-x:auto}.kc-t table{border-collapse:collapse;width:100%;min-width:520px;font-size:13px}.kc-t th,.kc-t td{border:1px solid var(--line);padding:8px 10px;text-align:left}.kc-t th{background:var(--soft);font-weight:600}
@media(max-width:760px){.kc-g{grid-template-columns:1fr}.kc-why{grid-template-columns:1fr}.kc textarea{height:130px}}
/* 사이트 공통 입력칸 크기 덮어쓰기 + 이 페이지 큰 카드·아이콘 */
.kc input[type=number],.kc input[type=text],.kc input:not([type]){height:auto!important;min-height:0!important;line-height:1.3!important;box-shadow:none!important}
.kc .kc-ck input.n,.kc .kc-rw input.n{width:54px!important;padding:5px 6px!important;font-size:13px!important;border-radius:8px!important}
.kc .kc-ck input.t{width:130px!important;padding:5px 9px!important;font-size:13px!important;border-radius:8px!important}
.kc .kc-rw input.s{padding:7px 10px!important;font-size:13px!important}
.kc input[type=radio]{width:15px!important;height:15px!important;margin:0!important;accent-color:var(--vi)}
.kc-drum.done i{opacity:.28}
.h2hero .h2f{background:#111 url(/assets/art/tools/fairdraw-card.webp?v=1) 50% 0%/cover no-repeat!important;position:relative}
html body .h2hero .h2f.h2f::before{display:none!important}html body .h2hero .h2f.h2f>*,html body .h2hero .h2f.h2f .shot{display:none!important}
.h2hero .h2f::after{content:"";position:absolute;right:16px;bottom:16px;width:52px;height:52px;background:url(/assets/art/icons/text__fair-draw.svg?v=1) center/contain no-repeat;filter:drop-shadow(0 3px 8px rgba(0,0,0,.4))}
.h2hero .h2ic{background:none!important;box-shadow:none!important}.h2hero .h2ic img{content:url(/assets/art/icons/text__fair-draw.svg?v=1);width:100%!important;height:100%!important}
@media(max-width:560px){.h2hero .h2f{aspect-ratio:16/9;height:auto!important;min-height:0!important;background-size:100% auto!important}}
</style>'''

JS = r'''<script>(function(){
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var EX='mango_lover\n저요! 응모합니다 @kim_j @leehj\n2주  좋아요 3개  답글 달기\nsky.blue_22\n이벤트 참여해요 🙌 @daisy\n2주  답글 달기\nmango_lover\n한 번 더요 ㅎㅎ\nhoney.bread\n친구 태그 @kim_j @park.s 응모!\n1주  좋아요 1개  답글 달기\ndaily_cat\n당첨되고 싶어요 @mimi @ssong 응모\nhongtool\n공지 꼭 확인해 주세요';
var NOISE=/^(\d+\s*(초|분|시간|일|주|개월|달|년)(\s*전)?|좋아요\s*\d*개?|답글\s*(달기|\d+개)?|답글쓰기|신고|수정|삭제|번역 보기|작성자|고정됨|댓글\s*\d*|더 보기|·|\d{4}\.\s?\d{1,2}\.\s?\d{1,2}\.?(\s*\d{1,2}:\d{2})?|reply|like|\d+\s*likes?)$/i;
var HANDLE=/^@?([A-Za-z0-9_][A-Za-z0-9._]{1,29})$/;
var S={tab:'paste',mode:'auto',last:null};
function toast(t){var e=$('#kcToast');e.textContent=t;e.classList.add('on');clearTimeout(e._t);e._t=setTimeout(function(){e.classList.remove('on')},1800)}
function clean(l){return l.replace(/[\u200b\u200e\u200f]/g,'').trim()}
function isNoise(l){var x=l.replace(/\s+/g,' ').trim();if(!x)return true;var parts=x.split(/\s{2,}| · /);return parts.every(function(p){return NOISE.test(p.trim())})||NOISE.test(x)}
function parsePaste(txt,mode){var L=txt.split(/\r?\n/).map(clean),out=[],cur=null;
 if(mode==='first'){L.forEach(function(l){if(!l||isNoise(l))return;var m=l.split(/\s+/),id=m[0].replace(/^@/,'').replace(/[:：,]$/,'');if(!id)return;out.push({id:id,t:m.slice(1).join(' ')})});return out}
 L.forEach(function(l){if(!l||isNoise(l))return;var one=l.match(/^@?([A-Za-z0-9_][A-Za-z0-9._]{1,29})\s{1,}(.+)$/),h=l.match(HANDLE);
  if(h&&!/^\d+$/.test(h[1])){cur={id:h[1],t:''};out.push(cur);return}
  if(one&&/[A-Za-z_]/.test(one[1])&&!cur){cur={id:one[1],t:one[2]};out.push(cur);cur=null;return}
  if(cur){cur.t+=(cur.t?' ':'')+l}else if(one&&/[A-Za-z_]/.test(one[1])){out.push({id:one[1],t:one[2]})}});
 return out}
function parseList(txt){return txt.split(/\r?\n/).map(clean).filter(Boolean).map(function(l){var c=l.split(/[,\t]/)[0].trim().replace(/^"|"$/g,'').replace(/^@/,'');return {id:c,t:l}}).filter(function(x){return x.id})}
function rules(){return {one:$('#kcOne').checked,tag:$('#kcTagOn').checked?Math.max(1,+$('#kcTag').value||1):0,word:$('#kcWordOn').checked?$('#kcWord').value.trim():'',ex:$('#kcExOn').checked?$('#kcEx').value.split(/[\s,]+/).map(function(s){return s.replace(/^@/,'').toLowerCase()}).filter(Boolean):[]}}
function build(){var raw=$('#kcIn').value,R=rules(),rec=S.tab==='paste'?parsePaste(raw,S.mode):parseList(raw),n0=rec.length,dup=0,bad=0,seen={},ok=[],tagN={};
 rec.forEach(function(r,i){var id=r.id,key=id.toLowerCase(),tags=(r.t.match(/@[A-Za-z0-9._]{2,30}/g)||[]).filter(function(x){return x.slice(1).toLowerCase()!==key}).length;
  if(R.ex.indexOf(key)>=0){bad++;return}
  if(R.tag&&tags<R.tag){bad++;return}
  if(R.word&&r.t.indexOf(R.word)<0){bad++;return}
  if(R.one&&seen[key]){dup++;return}
  seen[key]=1;ok.push({id:id,no:i+1,tags:tags})});
 return {n0:n0,dup:dup,bad:bad,ok:ok,R:R}}
function chips(){var b=build(),c=$('#kcChips');if(!$('#kcIn').value.trim()){c.innerHTML='<span>댓글을 붙여넣으면 여기서 바로 세어 줘요</span>';$('#kcGo').disabled=true;return b}
 c.innerHTML='<span>'+(S.tab==='paste'?'댓글 ':'줄 ')+b.n0+'개</span>'+(b.dup?'<span class="r">중복 '+b.dup+'개 지움</span>':'')+(b.bad?'<span class="r">조건 안 맞음 '+b.bad+'개</span>':'')+'<span class="k">최종 응모 '+b.ok.length+'명</span>';$('#kcGo').disabled=b.ok.length<1;return b}
function hex(buf){return [].map.call(new Uint8Array(buf),function(x){return ('0'+x.toString(16)).slice(-2)}).join('')}
var enc=new TextEncoder();
function sha(t){return crypto.subtle.digest('SHA-256',enc.encode(t)).then(hex)}
function hmacAll(seed,ids){return crypto.subtle.importKey('raw',enc.encode(seed),{name:'HMAC',hash:'SHA-256'},false,['sign']).then(function(k){return Promise.all(ids.map(function(id){return crypto.subtle.sign('HMAC',k,enc.encode(id)).then(hex)}))})}
function draw(ids,seed,nw,nr){var canon=ids.slice().sort();return Promise.all([sha(canon.join('\n')),hmacAll(seed,canon)]).then(function(a){var sc=canon.map(function(id,i){return {id:id,s:a[1][i]}}).sort(function(x,y){return x.s<y.s?-1:x.s>y.s?1:0});return {listHash:a[0],rank:sc,win:sc.slice(0,nw),res:sc.slice(nw,nw+nr)}})}
function mask(s){if($('#kcMask')&&!$('#kcMask').checked)return s;var n=s.length;if(n<=2)return s[0]+'*';if(n<=5)return s.slice(0,2)+'***';return s.slice(0,3)+'***'+s.slice(-3)}
function nowSeed(){var d=new Date(),p=function(x){return ('0'+x).slice(-2)};return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())+' '+p(d.getHours())+':'+p(d.getMinutes())}
function drumFill(names){var d=$('#kcDrum');$$('i',d).forEach(function(e){e.remove()});names.slice(0,9).forEach(function(n,i){var e=document.createElement('i');e.textContent=n;e.style.left=(8+((i*37)%70))+'%';e.style.top=(12+((i*53)%68))+'%';e.style.animationDelay=(i*.13)+'s';d.appendChild(e)})}
function go(){var b=chips();if(!b.ok.length)return;var seed=$('#kcSeed').value.trim();if(!seed){seed=nowSeed();$('#kcSeed').value=seed}
 var nw=Math.max(1,Math.min(100,+$('#kcWin').value||1)),nr=Math.max(0,Math.min(50,+$('#kcRes').value||0));if(nw>b.ok.length)nw=b.ok.length;
 var meta={};b.ok.forEach(function(o){meta[o.id]=o});var d=$('#kcDrum');d.classList.remove('done');d.classList.add('spin');$('#kcDrumT').textContent='추첨 상자를 돌리는 중…';drumFill(b.ok.map(function(o){return o.id}));$('#kcTk').innerHTML='';
 draw(b.ok.map(function(o){return o.id}),seed,nw,nr).then(function(r){setTimeout(function(){d.classList.remove('spin');d.classList.add('done');$('#kcDrumT').textContent='🎉 '+r.win.length+'명 당첨!';
  var h='';r.win.forEach(function(w,i){var m=meta[w.id];h+='<div style="animation-delay:'+(i*.12)+'s"><em class="'+(i===0?'g1':'')+'">'+(nw>1?(i+1)+'등':'당첨')+'</em><span>'+esc(w.id)+'</span><small>'+(m.tags?'태그 '+m.tags+'명 · ':'')+m.no+(S.tab==='paste'?'번째 댓글':'번째 줄')+'</small></div>'});
  r.res.forEach(function(w,i){var m=meta[w.id];h+='<div style="animation-delay:'+((r.win.length+i)*.12)+'s"><em class="rs">예비 '+(i+1)+'</em><span>'+esc(w.id)+'</span><small>'+m.no+(S.tab==='paste'?'번째 댓글':'번째 줄')+'</small></div>'});
  $('#kcTk').innerHTML=h;S.last={v:1,tool:'콕추첨 honglife.co.kr/text/fair-draw.html',alg:'HMAC-SHA256(key=공개 번호, msg=아이디), 오름차순',seed:seed,win:nw,reserve:nr,rules:b.R,ids:r.rank.map(function(x){return x.id}).sort(),listHash:r.listHash,result:{win:r.win.map(function(x){return x.id}),reserve:r.res.map(function(x){return x.id})},at:new Date().toISOString()};
  $('#kcVf').innerHTML='공개 번호 <b>'+esc(seed)+'</b> · 응모 '+b.ok.length+'명<br>명단 지문(SHA-256) '+r.listHash.slice(0,12)+'…'+r.listHash.slice(-6)+'<br>같은 명단 + 같은 공개 번호 → 누구나 같은 결과';$('#kcVf').hidden=false;
  $$('.kc-ac button').forEach(function(x){x.disabled=false});toast('추첨이 끝났어요')},700)}).catch(function(){toast('이 브라우저에서는 계산이 안 돼요. 최신 크롬·사파리에서 열어 주세요')})}
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function dl(blob,name){var a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},600)}
function saveFile(){if(!S.last)return;dl(new Blob([JSON.stringify(S.last,null,1)],{type:'application/json'}),'콕추첨-결과-'+S.last.seed.replace(/[^\d]/g,'')+'.json');toast('결과 파일을 저장했어요')}
function saveImg(){if(!S.last)return;var W=1080,c=document.createElement('canvas');c.width=c.height=W;var g=c.getContext('2d'),gr=g.createLinearGradient(0,0,W,W);gr.addColorStop(0,'#1E2160');gr.addColorStop(.6,'#3B3FA8');gr.addColorStop(1,'#7C3AED');g.fillStyle=gr;g.fillRect(0,0,W,W);
 for(var i=0;i<70;i++){g.fillStyle=['#FFC53D','#FF6B81','#7FE0C4','#fff'][i%4];g.globalAlpha=.55;g.save();g.translate((i*157)%W,(i*263)%420);g.rotate(i);g.fillRect(-7,-3,14,6);g.restore()}g.globalAlpha=1;
 var F='"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif';g.fillStyle='#fff';g.textAlign='center';g.font='600 64px '+F;g.fillText('🎉 당첨자 발표',W/2,250);
 var L=S.last.result.win.slice(0,10),sz=L.length>6?46:L.length>3?58:84,rs=S.last.result.reserve.length,bh=L.length*sz*1.35+(rs?80:0),y=Math.max(330,560-bh/2)+sz*.8;g.font='600 '+sz+'px '+F;L.forEach(function(n,i){var t=(L.length>1?(i+1)+'. ':'')+mask(n);g.fillStyle=i===0?'#FFE08A':'#fff';g.fillText(t,W/2,y);y+=sz*1.35});
 if(rs){g.font='400 36px '+F;g.fillStyle='rgba(255,255,255,.78)';g.fillText('예비  '+S.last.result.reserve.slice(0,3).map(mask).join(' · '),W/2,y+30)}
 g.font='400 30px '+F;g.fillStyle='rgba(255,255,255,.8)';g.fillText('공개 번호  '+S.last.seed+'  ·  응모 '+S.last.ids.length+'명',W/2,900);g.font='400 26px ui-monospace,Menlo,monospace';g.fillText('명단 지문 '+S.last.listHash.slice(0,16),W/2,945);g.font='400 26px '+F;g.fillStyle='rgba(255,255,255,.6)';g.fillText('콕추첨 · honglife.co.kr',W/2,1020);
 c.toBlob(function(b){dl(b,'콕추첨-당첨자.png');toast('결과 이미지를 저장했어요')},'image/png')}
function live(){if(!S.last)return;var all=S.last.ids,win=S.last.result.win,o=document.createElement('div');o.className='kc-live';o.innerHTML='<button class="x" type="button">닫기 ✕</button><canvas></canvas><div class="t">콕추첨 · 공개 번호 '+esc(S.last.seed)+'</div><div class="n">…</div><div class="t" id="kcLvI"></div>';document.body.appendChild(o);
 var n=$('.n',o),stop=false;$('.x',o).onclick=function(){stop=true;o.remove()};var k=0;
 function one(name,label,done){var t=0,d=38;(function tick(){if(stop)return;n.classList.remove('win');n.textContent=mask(all[Math.floor(Math.random()*all.length)]);t++;d*=1.085;if(d<420)setTimeout(tick,d);else{n.textContent=mask(name);n.classList.add('win');$('#kcLvI',o).textContent=label;boom(o);setTimeout(done,2200)}})()}
 (function next(){if(stop||k>=win.length)return;var i=k++;one(win[i],win.length>1?(i+1)+'등 당첨':'당첨을 축하해요!',next)})()}
function boom(o){var c=$('canvas',o),W=c.width=innerWidth,H=c.height=innerHeight,g=c.getContext('2d'),P=[];for(var i=0;i<140;i++)P.push({x:W/2,y:H/2,vx:(Math.random()-.5)*14,vy:Math.random()*-14-3,c:['#FFC53D','#FF6B81','#7FE0C4','#fff','#A5A8FF'][i%5],r:Math.random()*6+3});var f=0;(function a(){g.clearRect(0,0,W,H);P.forEach(function(p){p.x+=p.vx;p.y+=p.vy;p.vy+=.35;g.fillStyle=p.c;g.fillRect(p.x,p.y,p.r,p.r*.6)});if(++f<120&&document.body.contains(o))requestAnimationFrame(a);else g.clearRect(0,0,W,H)})()}
function verify(obj){var out=$('#kcVr');if(!obj||!obj.ids||!obj.seed){out.innerHTML='<div class="kc-ok n">콕추첨 결과 파일이 아니에요.</div>';return}
 draw(obj.ids,obj.seed,obj.win||1,obj.reserve||0).then(function(r){var same=r.listHash===obj.listHash&&JSON.stringify(r.win.map(function(x){return x.id}))===JSON.stringify(obj.result.win)&&JSON.stringify(r.res.map(function(x){return x.id}))===JSON.stringify(obj.result.reserve);
  out.innerHTML=same?'<div class="kc-ok y">✓ 다시 계산해도 결과가 똑같아요.<br>공개 번호 <b>'+esc(obj.seed)+'</b> · 응모 '+obj.ids.length+'명 · 당첨 '+esc(obj.result.win.join(', '))+'</div>':'<div class="kc-ok n">✗ 다시 계산한 결과가 파일과 달라요. 명단이나 결과가 바뀌었을 수 있어요.<br>다시 계산한 당첨: '+esc(r.win.map(function(x){return x.id}).join(', '))+'</div>'})}
// 이벤트
$$('#kcTabs button').forEach(function(b){b.onclick=function(){S.tab=b.dataset.t;$$('#kcTabs button').forEach(function(x){x.setAttribute('aria-selected',x===b)});$('#kcModeW').hidden=S.tab!=='paste';$('#kcIn').placeholder=S.tab==='paste'?'인스타·유튜브·네이버 카페 댓글을 통째로 복사해서 붙여넣으세요':(S.tab==='csv'?'엑셀에서 아이디 열을 복사해 붙여넣거나, CSV 파일을 끌어다 놓으세요 (첫 칸을 이름으로 써요)':'한 줄에 한 사람씩 적어 주세요\n예) 김민수\n이지은');chips()}});
$$('input[name=kcMode]').forEach(function(r){r.onchange=function(){S.mode=r.value;chips()}});
['kcIn','kcOne','kcTagOn','kcTag','kcWordOn','kcWord','kcExOn','kcEx'].forEach(function(id){var e=$('#'+id);e.addEventListener('input',chips);e.addEventListener('change',chips)});
$('#kcIn').addEventListener('dragover',function(e){e.preventDefault()});$('#kcIn').addEventListener('drop',function(e){var f=e.dataTransfer.files[0];if(!f)return;e.preventDefault();f.text().then(function(t){$('#kcIn').value=t;chips()})});
$('#kcEx1').onclick=function(){$('#kcIn').value=EX;S.tab='paste';$$('#kcTabs button')[0].click();$('#kcExOn').checked=true;if(!$('#kcEx').value)$('#kcEx').value='hongtool';chips();toast('예시 댓글을 넣었어요')};
$('#kcNow').onclick=function(){$('#kcSeed').value=nowSeed()};
$('#kcGo').onclick=go;$('#kcImg').onclick=saveImg;$('#kcFile').onclick=saveFile;$('#kcLive').onclick=live;
$$('#kcRtabs button').forEach(function(b){b.onclick=function(){$$('#kcRtabs button').forEach(function(x){x.setAttribute('aria-selected',x===b)});$('#kcPaneR').hidden=b.dataset.t!=='r';$('#kcPaneV').hidden=b.dataset.t!=='v'}});
$('#kcDrop').onclick=function(){$('#kcVfile').click()};$('#kcVfile').onchange=function(){var f=this.files[0];if(f)f.text().then(function(t){try{verify(JSON.parse(t))}catch(e){verify(null)}})};
$('#kcDrop').addEventListener('dragover',function(e){e.preventDefault()});$('#kcDrop').addEventListener('drop',function(e){e.preventDefault();var f=e.dataTransfer.files[0];if(f)f.text().then(function(t){try{verify(JSON.parse(t))}catch(x){verify(null)}})});
(function fh(n){var hb=document.querySelector('.h2bar');if(hb){var hi=hb.querySelector('img'),hn=hb.querySelector('b');if(hi)hi.src='/assets/art/icons/text__fair-draw.svg';if(hn)hn.textContent='콕추첨'}var f=document.querySelector('.h2hero .h2f');if(f){[].forEach.call(f.querySelectorAll('.shot,h3,p,.pl,.ft,.ar'),function(e){e.remove()})}if(n<20)setTimeout(function(){fh(n+1)},250)})(0);
$('#kcSeed').value='';$('#kcSeed').placeholder='예: '+nowSeed()+' 라이브';chips();
})();</script>'''

body = f'''<main class="wrap wide">
<header class="top"><p class="crumb"><a href="/">홈</a> › <a href="/text/">텍스트</a> › 댓글 추첨기</p>
<p class="kc-brand"><img src="/assets/art/icons/text__fair-draw.svg" width="30" height="30" alt="">콕추첨</p>
<h1><b>댓글 추첨기</b> · 인스타·유튜브 댓글 당첨자 공정하게 뽑기</h1><p class="lead">인스타·유튜브·네이버 카페 댓글을 통째로 붙여넣으면 아이디만 골라 중복을 지우고, 친구 태그·단어 조건으로 걸러 공정하게 당첨자를 뽑아요. 결과 이미지와 검증 파일, 라이브 추첨 연출까지 로그인 없이 무료예요.</p></header>
<div class="kc" id="tool">
<div class="kc-g" id="app" data-tool>
<section class="kc-p" aria-label="응모 받기"><h2 class="kc-h">① 응모 받기 <small>댓글을 통째로 붙여넣어도 돼요</small></h2>
<div class="kc-tb" id="kcTabs" role="tablist"><button type="button" role="tab" data-t="paste" aria-selected="true">댓글 붙여넣기</button><button type="button" role="tab" data-t="list" aria-selected="false">명단 직접 쓰기</button><button type="button" role="tab" data-t="csv" aria-selected="false">엑셀·CSV</button></div>
<textarea id="kcIn" aria-label="응모 명단" placeholder="인스타·유튜브·네이버 카페 댓글을 통째로 복사해서 붙여넣으세요"></textarea>
<div class="kc-mode" id="kcModeW">아이디 찾기: <label><input type="radio" name="kcMode" value="auto" checked>자동 (영문 아이디)</label><label><input type="radio" name="kcMode" value="first">줄 맨 앞 단어를 이름으로 (한글 닉네임)</label><button type="button" class="kc-lk" id="kcEx1">예시 댓글 넣기</button></div>
<div class="kc-chips" id="kcChips"></div>
<div class="kc-fl">
<label class="kc-ck"><input type="checkbox" id="kcOne" checked>같은 사람 여러 댓글은 1번만</label>
<label class="kc-ck"><input type="checkbox" id="kcTagOn">친구 태그 <input class="n" id="kcTag" type="number" min="1" max="20" value="2" inputmode="numeric" aria-label="최소 태그 수">명 이상만</label>
<label class="kc-ck"><input type="checkbox" id="kcWordOn">댓글에 <input class="t" id="kcWord" value="응모" aria-label="꼭 들어갈 단어">단어 들어간 사람만</label>
<label class="kc-ck"><input type="checkbox" id="kcExOn">뺄 계정 <input class="t" id="kcEx" placeholder="내 아이디" aria-label="뺄 계정">(띄어쓰기로 여러 개)</label>
</div>
<div class="kc-rw">당첨 <input class="n" id="kcWin" type="number" min="1" max="100" value="1" inputmode="numeric" aria-label="당첨 인원">명 · 예비 <input class="n" id="kcRes" type="number" min="0" max="50" value="1" inputmode="numeric" aria-label="예비 인원">명</div>
<div class="kc-rw">공개 번호 <input class="s" id="kcSeed" aria-label="공개 번호(시드)"><button type="button" class="kc-lk" id="kcNow">지금 시각으로</button></div>
<button type="button" class="kc-go" id="kcGo" disabled>🎯 공정하게 뽑기</button>
</section>
<section class="kc-p" aria-label="추첨 결과"><h2 class="kc-h">② 결과 <small>추첨 · 다시 확인</small></h2>
<div class="kc-tb" id="kcRtabs" role="tablist"><button type="button" role="tab" data-t="r" aria-selected="true">추첨 결과</button><button type="button" role="tab" data-t="v" aria-selected="false">결과 파일로 확인하기</button></div>
<div id="kcPaneR"><div class="kc-drum" id="kcDrum"><b id="kcDrumT">명단을 넣고 뽑기를 눌러 주세요</b></div>
<div class="kc-tk" id="kcTk"></div>
<div class="kc-ac"><button type="button" id="kcImg" disabled>🖼 결과 이미지</button><button type="button" id="kcFile" disabled>📄 결과 파일</button><button type="button" id="kcLive" disabled>📺 라이브 연출</button></div>
<label class="kc-ck" style="margin-top:8px;font-size:12.5px;color:var(--sub)"><input type="checkbox" id="kcMask" checked>결과 이미지에서 아이디 가운데 가리기 (hon***ead)</label>
<div class="kc-vf" id="kcVf" hidden></div></div>
<div id="kcPaneV" hidden><p class="kc-em" style="text-align:left;padding:4px 0 10px">이벤트 주최자가 올린 <b>결과 파일(.json)</b>을 넣으면, 같은 명단과 같은 공개 번호로 다시 계산해서 결과가 맞는지 바로 알려 줘요.</p>
<div class="kc-drop" id="kcDrop">📂 결과 파일을 여기에 끌어다 놓거나 눌러서 고르기</div><input type="file" id="kcVfile" accept=".json,application/json" hidden><div id="kcVr"></div></div>
</section>
</div>
<div class="kc-why"><div><b>🧹 댓글 통째로 붙여넣기</b><span>시간·좋아요·답글 달기 같은 글자는 빼고 아이디만 골라요. 로그인이나 채널 연결이 필요 없어요.</span></div>
<div><b>🔐 누구나 다시 확인</b><span>공개 번호로 정해지는 순서라 같은 명단이면 언제 계산해도 같은 당첨자가 나와요.</span></div>
<div><b>📸 공지까지 한 번에</b><span>닉네임을 가린 정사각 결과 이미지와 결과 파일, 방송용 추첨 연출까지 무료예요.</span></div></div>
</div>
<section class="card guide"><h2>댓글 추첨, 이렇게 하면 공정해요</h2><p class="note">홍라이프 도구 · {UPD} 업데이트</p>
<nav class="xp-toc" aria-label="차례"><a href="#g-1">사용 순서</a><a href="#g-2">인스타 댓글 추첨</a><a href="#g-3">유튜브 댓글 추첨</a><a href="#g-4">네이버 카페·블로그</a><a href="#g-5">공정한 추첨 방법</a><a href="#g-6">결과 공지</a><a href="#g-7">다른 추첨과 비교</a></nav>
<p><b>한 줄 결론:</b> 댓글을 붙여넣고 조건을 고른 뒤, 미리 공지한 공개 번호로 뽑으세요. 같은 명단·같은 번호면 누구나 같은 결과가 나와서 "조작 아니냐"는 말을 막을 수 있어요.</p>
<h3 id="g-1">댓글 추첨기 사용 순서</h3><ol>{''.join(f'<li><b>{E(a)}</b> — {E(b)}</li>' for a, b in HOWTO)}</ol>
<h3 id="g-2">인스타그램 댓글 추첨하는 법</h3><p>인스타그램은 앱에서 댓글을 한꺼번에 복사하기 어려워요. PC 브라우저로 게시물을 열고 댓글 부분을 끝까지 펼친 다음, 첫 댓글부터 마지막 댓글까지 드래그해 복사하면 가장 편해요. 붙여넣으면 아이디 줄과 댓글 줄, "2주 · 좋아요 3개 · 답글 달기" 같은 줄이 섞여 들어오는데, 콕추첨이 아이디만 골라 응모자로 잡아요.</p>
<p>인스타 이벤트는 "친구 2명 태그"를 조건으로 거는 경우가 많아요. "친구 태그 2명 이상만"을 켜면 댓글 속 @아이디 개수를 세서 모자란 댓글은 빼요. 자기 자신을 태그한 건 세지 않아요.</p>
<h3 id="g-3">유튜브 댓글 추첨하는 법</h3><p>유튜브 영상 댓글은 PC에서 "정렬 기준 → 최신순"으로 바꾼 뒤 아래로 끝까지 내려 모두 불러오고 드래그해 복사하세요. @아이디가 있는 줄을 응모자로 잡고, "2일 전" 같은 시간 줄은 자동으로 빼요. 구독자 이벤트처럼 단어 조건이 있으면 "댓글에 ○○ 단어 들어간 사람만"을 켜 두세요.</p>
<h3 id="g-4">네이버 카페·블로그 댓글 추첨</h3><p>네이버는 아이디 대신 한글 닉네임이 보여요. 댓글을 복사해 붙여넣고 "줄 맨 앞 단어를 이름으로"를 고르거나, "명단 직접 쓰기" 탭에 닉네임을 한 줄씩 넣으세요. 엑셀로 정리한 응모 명단이 있다면 "엑셀·CSV" 탭에 첫 열을 붙여넣으면 돼요.</p>
<h3 id="g-5">공정한 추첨 방법 — 공개 번호와 HMAC-SHA256</h3><p>추첨이 공정하려면 주최자도 결과를 미리 알 수 없어야 하고, 끝난 뒤에는 누구나 확인할 수 있어야 해요. 콕추첨은 이렇게 해요.</p>
<ul><li><b>공개 번호 먼저 공지</b> — "12월 31일 밤 9시 라이브"처럼 추첨 전에 번호를 정해 알려요.</li><li><b>명단 지문</b> — 정리한 응모 명단 전체로 SHA-256 지문을 만들어요. 명단이 한 글자라도 바뀌면 지문이 달라져요.</li><li><b>점수 순서</b> — 공개 번호를 열쇠로 이름마다 HMAC-SHA256 점수를 내고, 점수가 낮은 순서대로 당첨·예비를 정해요.</li><li><b>다시 확인</b> — 결과 파일을 넣으면 같은 계산을 다시 해서 결과가 맞는지 보여 줘요.</li></ul>
<p>계산이 맞는다는 건 "이 명단과 이 번호로 이 결과가 나온다"는 뜻이에요. 응모 자격이 진짜인지, 여러 계정으로 응모했는지는 주최자가 따로 확인해야 해요.</p>
<h3 id="g-6">당첨자 공지할 때 함께 올리면 좋은 것</h3><ul><li>결과 이미지 (아이디 가운데를 가린 정사각 1080×1080)</li><li>공개 번호와 응모 인원, 명단 지문 앞자리</li><li>결과 파일(.json) — 참여자가 직접 확인할 수 있게</li><li>예비 당첨 순서와 연락 기한</li></ul>
<h3 id="g-7">다른 추첨 방법과 비교</h3><div class="kc-t"><table><thead><tr><th scope="col">방법</th><th scope="col">다시 확인</th><th scope="col">댓글 정리</th><th scope="col">로그인</th><th scope="col">비용</th></tr></thead><tbody>
<tr><td>콕추첨</td><td>결과 파일로 누구나</td><td>붙여넣기로 자동</td><td>없음</td><td>무료</td></tr>
<tr><td>사다리·룰렛</td><td>불가 (누를 때마다 다름)</td><td>직접 입력</td><td>없음</td><td>무료</td></tr>
<tr><td>엑셀 RAND 함수</td><td>불가 (다시 열면 바뀜)</td><td>직접 정리</td><td>없음</td><td>무료</td></tr>
<tr><td>추첨 대행 서비스</td><td>서비스마다 다름</td><td>계정 연결</td><td>필요한 곳 많음</td><td>대량은 유료</td></tr></tbody></table></div>
</section>
<section class="card faq"><h2>자주 묻는 질문</h2>{''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQ)}</section>
<nav class="card rel" aria-label="다른 도구 바로가기"><h2>함께 쓰면 좋은 도구</h2><ul>
<li><a href="/text/random-pick.html"><b>랜덤 뽑기</b><span>이름 넣고 바로 한 명 뽑기</span></a></li>
<li><a href="/text/ladder.html"><b>사다리 타기</b><span>여럿이 순서·벌칙 정하기</span></a></li>
<li><a href="/text/roulette.html"><b>룰렛 돌리기</b><span>돌려서 하나 고르기</span></a></li>
<li><a href="/text/char-count.html"><b>글자 수 세기</b><span>공지 글 글자 수·바이트 확인</span></a></li>
<li><a href="/design/sns-profile.html"><b>SNS 프로필·커버 만들기</b><span>이벤트 배너 이미지 만들기</span></a></li>
<li><a href="/design/card-news.html"><b>카드뉴스 만들기</b><span>당첨자 발표 카드뉴스</span></a></li>
<li><a href="/calendar/dday.html"><b>디데이 계산기</b><span>이벤트 마감까지 남은 날</span></a></li>
</ul></nav>
</main>
<div class="kc-toast" id="kcToast" role="status" aria-live="polite"></div>
'''
head = T[:T.find('<body')]
head = re.sub(r'<title>.*?</title>', f'<title>{E(TITLE)} | 홍라이프 도구</title>', head, count=1, flags=re.S)
head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head, count=1)
head = head.replace('https://honglife.co.kr/life/online-notepad.html', URL)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(TITLE) + ' | 홍라이프 도구', head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
head = re.sub(r'(alt" content=")[^"]*', lambda m: m.group(1) + E(TITLE), head)
head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
head = re.sub(r'(/assets/og/)[a-z0-9-]+\.png', r'\1fair-draw.png', head)
head = head.replace('</head>', ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in LD) + CSS + '</head>')
bstart = T.find('<body'); brand_end = T.find('<main'); foot = T.find('<footer')
footer = T[foot:T.find('</footer>') + 9]
common_js = re.search(r'<script>window\.HL_V=.*?</script>', T, flags=re.S).group(0)
hljs = re.search(r'<script src="/assets/js/hl\.js[^"]*"></script>', T).group(0)
out = head + T[bstart:brand_end] + body + '\n' + footer + '\n' + common_js + hljs + JS + '\n</body>\n</html>\n'
assert 'online-notepad.html' not in head, 'head still points to notepad'
os.makedirs(os.path.join(ROOT, 'overlay/text'), exist_ok=True)
open(os.path.join(ROOT, 'overlay/text/fair-draw.html'), 'w', encoding='utf-8').write(out)
print('written', len(out), 'title', len(TITLE), 'desc', len(DESC))
