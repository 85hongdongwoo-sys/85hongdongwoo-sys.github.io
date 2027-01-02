#!/usr/bin/env python3
"""QR코드 만들기(/qr/qr-code.html) 보강 — 2027-01-02
경쟁 사이트 직접 확인: QRCode Monkey(유형 14종·색 그라데이션·눈 색·로고·몸/눈 모양·템플릿·PNG/SVG/PDF/EPS·크기 슬라이더),
 네이버 QR(코드 관리·꾸미기 템플릿, 로그인 필요).
우리 쪽 원래 강점: 만든 QR을 직접 읽어 내용이 맞는지 확인(경쟁에 없음), 로고·점·눈 모양, 투명 바탕.
+10%: 색 템플릿 8종 한 번에, ‘스캔하세요’ 프레임·문구 넣은 이미지, 인쇄 크기(cm)로 PDF·A4 스티커 시트(여러 장),
 최근 만든 QR 기록(다시 열기), 일정·지도·와이파이 카드·명함·여러 개 한 번에 바로가기.
검색어(네이버, 2027-01): qr코드 110,300 / qr코드만들기 88,100 / 큐알코드만들기 44,500 / qr코드스캔 33,090 / 큐알코드스캔 25,410 /
 큐알코드 20,980 / 큐알 8,660 / 큐알만들기 6,810 / qr코드생성 6,120 / 큐알코드생성 2,100 / 큐알코드스티커 440 / 큐알제작 370 / 와이파이큐알코드 160."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

SUBS = [
    ("$('#chk').innerHTML=r===d?", "document.dispatchEvent(new CustomEvent('qrdone',{detail:{ok:r===d,d:d}}));$('#chk').innerHTML=r===d?"),
]

HTML = r'''
<div class="qx">
<style>
.qx{margin-top:16px;border-top:1px dashed #dfe3ee;padding-top:10px}
.qx-h{font-size:15px;font-weight:600;margin:14px 0 8px;color:#2b2f55}
.qx-tpl{display:flex;gap:8px;flex-wrap:wrap}
.qx-tpl button{display:flex;align-items:center;gap:6px;border:1px solid #d7dbf0;background:#fff;border-radius:10px;padding:5px 10px 5px 5px;font-size:13px;color:#3a3f7a;cursor:pointer}
.qx-tpl i{display:block;width:26px;height:26px;border-radius:6px;border:1px solid #0001}
.qx-row{display:flex;gap:8px;flex-wrap:wrap;align-items:flex-end}
.qx-row .f{margin:0;min-width:110px;flex:1}
.qx-prev{display:flex;justify-content:center;margin:8px 0}
.qx-prev canvas{max-width:240px;width:100%;border-radius:12px;box-shadow:0 2px 10px rgba(30,40,90,.08)}
.qx-links{display:flex;gap:6px;flex-wrap:wrap}
.qx-links a{border:1px solid #d7dbf0;background:#f7f8ff;border-radius:999px;padding:5px 11px;font-size:13.5px;color:#3a3f7a;text-decoration:none}
.qx-hist{display:grid;grid-template-columns:repeat(auto-fill,minmax(96px,1fr));gap:8px}
.qx-hist button{border:1px solid #e3e6f3;background:#fff;border-radius:10px;padding:6px;cursor:pointer;font-size:11.5px;color:#556;overflow:hidden;text-align:center}
.qx-hist img{width:100%;display:block;margin-bottom:4px}
.qx-hist span{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
</style>
<div class="qx-h">색 템플릿 <span class="note" style="font-weight:400">— 누르면 색·점·모서리 모양이 한 번에 바뀌어요</span></div>
<div class="qx-tpl" id="qxTpl"></div>
<div class="qx-h">프레임·문구 넣기 <span class="note" style="font-weight:400">— 가게·전단지용 ‘스캔하세요’ 이미지</span></div>
<div class="qx-row"><div class="f"><label for="qxTxt">문구</label><input id="qxTxt" value="QR 스캔하고 메뉴 보기" maxlength="28"></div><div class="f"><label for="qxFs">모양</label><select id="qxFs"><option value="b">아래 띠</option><option value="t">위 말풍선</option><option value="c">카드(테두리)</option><option value="n">프레임 없음</option></select></div><div class="f"><label for="qxFc">프레임 색</label><input id="qxFc" type="color" value="#2b2f55"></div></div>
<div class="qx-prev"><canvas id="qxFr" width="720" height="880" aria-label="프레임 미리보기"></canvas></div>
<div class="btns" style="justify-content:center"><button class="btn" type="button" id="qxFrDl">프레임 이미지 받기 (PNG)</button></div>
<div class="qx-h">인쇄하기 — 크기(cm)·PDF·스티커 시트</div>
<div class="qx-row"><div class="f"><label for="qxCm">QR 한 변</label><select id="qxCm"><option value="1.5">1.5cm (명함 구석)</option><option value="2" selected>2cm (최소 권장)</option><option value="3">3cm (스티커)</option><option value="5">5cm (전단지)</option><option value="8">8cm (테이블 안내)</option><option value="15">15cm (포스터)</option></select></div><div class="f"><label for="qxN">개수</label><select id="qxN"><option value="1">1개</option><option value="6">6개</option><option value="12">12개</option><option value="24">24개 (A4 가득)</option><option value="0">A4에 맞는 만큼</option></select></div><div class="f"><label for="qxWithF">모양</label><select id="qxWithF"><option value="q">QR만</option><option value="f">프레임·문구 포함</option></select></div></div>
<div class="btns"><button class="btn ghost" type="button" id="qxPrint">A4로 인쇄·PDF 저장</button></div>
<p class="note">인쇄 창에서 대상(프린터)을 ‘PDF로 저장’으로 고르면 PDF 파일이 돼요. 배율은 ‘실제 크기(100%)’로 두세요. 스티커 용지에 인쇄하면 큐알코드 스티커가 돼요.</p>
<div class="qx-h">다른 QR이 필요하면</div>
<div class="qx-links"><a href="/qr/wifi-qr.html">와이파이 QR 안내 카드</a><a href="/qr/vcard-qr.html">연락처·명함 QR</a><a href="/qr/event-qr.html">일정(캘린더) QR</a><a href="/qr/map-qr.html">지도 위치 QR</a><a href="/qr/table-qr.html">테이블 주문 QR</a><a href="/qr/bulk-qr.html">여러 개 한 번에</a><a href="/qr/qr-design.html">그라데이션 꾸미기</a><a href="/qr/qr-reader.html">QR코드 스캔(읽기)</a></div>
<div class="qx-h">최근 만든 QR <span class="note" style="font-weight:400">— 누르면 다시 열어요 (이 기기에만 저장)</span></div>
<div class="qx-hist" id="qxHist"></div>
</div>
'''

JS = r'''<script>
(function(){var $=HL.$;if(!$('#cv'))return;
function fire(){['input','change'].forEach(function(ev){$('#fg').dispatchEvent(new Event(ev,{bubbles:true}))})}
var TPL=[['기본 검정','#111111','#ffffff','square','square'],['네이비','#1f2a5c','#ffffff','round','round'],['블루·바이올렛','#4b3fb8','#f4f3ff','dot','round'],['카페 브라운','#5a3b22','#fbf5ec','round','round'],['민트','#0f6e63','#effaf7','dot','round'],['로즈','#a2264a','#fff3f6','round','round'],['숲','#20502e','#f3f8f0','square','round'],['반전 (밝은 QR)','#ffffff','#222222','square','square']];
function has(sel,v){return [].some.call(sel.options,function(o){return o.value===v})}
$('#qxTpl').innerHTML=TPL.map(function(t,i){return'<button type="button" data-i="'+i+'"><i style="background:linear-gradient(135deg,'+t[1]+' 50%,'+t[2]+' 50%)"></i>'+t[0]+'</button>'}).join('');
$('#qxTpl').onclick=function(e){var b=e.target.closest('button');if(!b)return;var t=TPL[+b.dataset.i];$('#fg').value=t[1];$('#bg').value=t[2];$('#tr').checked=false;
 var d=$('#dot'),y=$('#eye');[].forEach.call(d.options,function(o){});if(has(d,t[3]))d.value=t[3];else d.selectedIndex=t[3]==='square'?0:Math.min(d.options.length-1,t[3]==='dot'?2:1);if(has(y,t[4]))y.value=t[4];else y.selectedIndex=t[4]==='square'?0:Math.min(y.options.length-1,1);
 if(t[0].indexOf('반전')>=0)HL.toast('밝은 QR은 못 읽는 스캐너가 있어요. 꼭 읽기 확인을 보세요');fire();frame()};
/* 프레임 */
function rr(c,x,y,w,h,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath()}
function wrap(c,t,max){var w=[...t],L=[''],i=0;w.forEach(function(ch){if(c.measureText(L[i]+ch).width>max){L.push(ch);i++}else L[i]+=ch});return L.slice(0,2)}
function frame(cv){cv=cv||$('#qxFr');var c=cv.getContext('2d'),W=720,H=880,src=$('#cv'),fc=$('#qxFc').value,st=$('#qxFs').value,tx=$('#qxTxt').value.trim();c.clearRect(0,0,W,H);
 var bgc=$('#tr').checked?'#ffffff':$('#bg').value;
 if(st==='n'){cv.height=720;c.fillStyle=bgc;c.fillRect(0,0,720,720);c.drawImage(src,40,40,640,640);return cv}
 cv.height=H;c.fillStyle='#ffffff';c.fillRect(0,0,W,H);
 if(st==='c'){c.fillStyle=fc;rr(c,10,10,W-20,H-20,44);c.fill();c.fillStyle=bgc;rr(c,40,40,W-80,640,28);c.fill();c.drawImage(src,70,70,580,580);c.fillStyle='#fff';txt(c,tx,W/2,770,'#fff')}
 else if(st==='t'){c.fillStyle=fc;rr(c,30,20,W-60,150,36);c.fill();c.beginPath();c.moveTo(W/2-26,168);c.lineTo(W/2+26,168);c.lineTo(W/2,200);c.closePath();c.fill();txt(c,tx,W/2,95,'#fff');c.strokeStyle=fc;c.lineWidth=10;rr(c,55,215,W-110,W-110,30);c.stroke();c.fillStyle=bgc;rr(c,60,220,W-120,W-120,26);c.fill();c.drawImage(src,85,245,W-170,W-170)}
 else{c.strokeStyle=fc;c.lineWidth=14;rr(c,17,17,W-34,H-34,40);c.stroke();c.fillStyle=bgc;rr(c,30,30,W-60,W-60,30);c.fill();c.drawImage(src,55,55,W-110,W-110);c.fillStyle=fc;rr(c,17,W-10,W-34,H-W+10-17,40);c.fill();c.fillRect(17,W-10,W-34,40);txt(c,tx,W/2,W+(H-W)/2-4,'#fff')}
 return cv}
function txt(c,t,x,y,col){if(!t)return;c.fillStyle=col;c.textAlign='center';c.textBaseline='middle';var fs=54;c.font='600 '+fs+'px "Pretendard Variable","Noto Sans KR",sans-serif';while(c.measureText(t).width>600&&fs>34){fs-=2;c.font='600 '+fs+'px "Pretendard Variable","Noto Sans KR",sans-serif'}var L=wrap(c,t,620);L.forEach(function(l,i){c.fillText(l,x,y+(i-(L.length-1)/2)*(fs*1.2))})}
['qxTxt','qxFs','qxFc'].forEach(function(i){$('#'+i).addEventListener('input',function(){frame()});$('#'+i).addEventListener('change',function(){frame()})});
$('#qxFrDl').onclick=async function(){var cv=frame(document.createElement('canvas'));cv.width=720;frame(cv);HL.download(await HL.canvasBlob(cv),'QR코드_프레임_'+HL.stamp()+'.png')};
/* 인쇄 */
$('#qxPrint').onclick=function(){var cm=+$('#qxCm').value,n=+$('#qxN').value,wf=$('#qxWithF').value==='f';var img;if(wf){var cv=document.createElement('canvas');cv.width=720;cv.height=880;frame(cv);img=cv.toDataURL('image/png')}else img=$('#cv').toDataURL('image/png');
 var w=cm*10,h=wf?w*880/720:w,gap=4,cols=Math.max(1,Math.floor((190+gap)/(w+gap))),rows=Math.max(1,Math.floor((277+gap)/(h+gap)));if(!n)n=cols*rows;n=Math.min(n,cols*rows*4);
 var win=window.open('','_blank');if(!win){HL.toast('팝업이 막혔어요. 팝업을 허용해 주세요');return}
 win.document.write('<!doctype html><meta charset="utf-8"><title>QR코드 인쇄</title><style>@page{size:A4;margin:10mm}body{margin:0}.g{display:flex;flex-wrap:wrap;gap:'+gap+'mm}.g img{width:'+w+'mm;height:'+h+'mm;display:block}</style><div class="g">'+Array(n+1).join('<img src="'+img+'">')+'</div><script>onload=function(){setTimeout(function(){print()},300)}<\/script>');win.document.close()};
/* 최근 기록 */
var HS=HL.store.get('qr:hist',[]);
function hist(){$('#qxHist').innerHTML=HS.length?HS.map(function(h,i){return'<button type="button" data-i="'+i+'" title="'+HL.esc(h.d)+'"><img src="'+h.img+'" alt=""><span>'+HL.esc(h.d.replace(/^(https?:\/\/|tel:|mailto:|SMSTO:|WIFI:S:)/,'').slice(0,30))+'</span></button>'}).join(''):'<p class="note" style="grid-column:1/-1;margin:0">만든 QR이 여기에 쌓여요.</p>'}
var HT;document.addEventListener('qrdone',function(e){frame();if(!e.detail.ok)return;clearTimeout(HT);HT=setTimeout(function(){var d=e.detail.d,t=document.createElement('canvas');t.width=t.height=120;t.getContext('2d').drawImage($('#cv'),0,0,120,120);HS=[{d:d,img:t.toDataURL('image/png'),tab:(document.querySelector('.tabs [aria-selected=true]')||{}).dataset}].concat(HS.filter(function(h){return h.d!==d})).slice(0,12);HS.forEach(function(h){if(h.tab&&h.tab.t)h.t=h.tab.t;delete h.tab});HL.store.set('qr:hist',HS);hist()},2500)});
$('#qxHist').onclick=function(e){var b=e.target.closest('button');if(!b)return;var h=HS[+b.dataset.i];if(!h)return;var d=h.d;
 if(/^https?:/i.test(d)){clickTab('url');$('#url').value=d}else if(/^tel:/.test(d)){clickTab('tel');$('#tel').value=d.slice(4)}else if(/^mailto:/.test(d)){clickTab('mail');$('#mto').value=d.slice(7).split('?')[0]}else if(/^(WIFI:|BEGIN:VCARD|SMSTO:)/.test(d)){HL.toast('와이파이·연락처·문자 QR은 해당 칸에 다시 입력해 주세요');return}else{clickTab('text');$('#txt').value=d}
 fire();window.scrollTo({top:$('#tool').getBoundingClientRect().top+scrollY-70,behavior:'smooth'})};
function clickTab(k){var b=document.querySelector('.tabs [data-t="'+k+'"]');if(b)b.click()}
hist();setTimeout(frame,600);
})();
</script>'''

BODY = [
('QR코드 만들기 — 30초면 끝나요',
 '<p>위쪽에서 종류(링크·글자·전화·문자·이메일·와이파이·연락처)를 고르고 내용을 넣으면 QR코드가 바로 만들어져요. 회원가입도, 광고를 봐야 하는 단계도 없어요. ‘PNG 내려받기’로 그림 파일을, ‘SVG 내려받기’로 아무리 키워도 깨지지 않는 인쇄용 파일을 받을 수 있어요. 큐알코드 만들기가 처음이라면 이렇게 하면 돼요.</p>'
 '<ol><li>링크 QR이면 웹 주소를 붙여 넣기(https:// 없이 넣어도 자동으로 붙여요)</li>'
 '<li>‘색 템플릿’에서 마음에 드는 색을 한 번 누르기 — 진한 점 + 밝은 바탕이 가장 잘 읽혀요</li>'
 '<li>가게 로고를 넣고 싶으면 ‘가운데 로고’에서 이미지 고르기(오류 복원이 자동으로 ‘최고’로 바뀌어요)</li>'
 '<li>아래에 “✓ 실제로 읽어 봤더니 내용이 정확히 나와요”가 뜨는지 확인하고 내려받기</li></ol>'
 '<p>이 QR코드는 만든 그림을 브라우저가 직접 다시 읽어 보고 입력한 내용과 똑같은지 확인해 줘요. 로고를 너무 크게 넣거나 색 대비가 낮아 못 읽는 QR을 인쇄하는 실수를 막을 수 있어요.</p>'),
('큐알코드 스티커·전단지 인쇄하기',
 '<p>‘인쇄하기’에서 QR 한 변의 크기(cm)와 개수를 고르면 A4 용지에 실제 크기대로 배치해 인쇄 창을 열어 줘요. 인쇄 대상에서 ‘PDF로 저장’을 고르면 PDF 파일로도 받을 수 있어요. 스티커 용지(라벨지)에 인쇄하면 큐알코드 스티커를 바로 만들 수 있어요. 배율은 꼭 ‘실제 크기(100%)’로 두세요. ‘페이지에 맞춤’을 켜면 크기가 달라져요.</p>'
 '<table class="tbl"><thead><tr><th>쓰는 곳</th><th>권장 크기</th></tr></thead><tbody>'
 '<tr><td>명함 구석</td><td>1.5~2cm</td></tr><tr><td>스티커·포장</td><td>2~3cm</td></tr><tr><td>전단지·메뉴판</td><td>3~5cm</td></tr>'
 '<tr><td>테이블 안내·POP</td><td>5~8cm</td></tr><tr><td>포스터·현수막(멀리서)</td><td>15cm 이상 (거리 ÷ 10 정도)</td></tr></tbody></table>'
 '<p>QR코드는 찍는 거리의 약 10분의 1 크기가 있어야 잘 읽혀요. 1m 떨어져서 찍을 포스터라면 10cm 이상이 좋아요. 내용이 길수록(긴 주소, 연락처) QR의 칸이 촘촘해지니 더 크게 인쇄하세요.</p>'),
('‘스캔하세요’ 프레임·문구 넣기',
 '<p>QR코드만 덩그러니 있으면 무엇을 위한 것인지 몰라 찍지 않는 사람이 많아요. ‘프레임·문구 넣기’에서 “QR 스캔하고 메뉴 보기”, “리뷰 남기고 음료 받기”, “와이파이 바로 연결” 같은 문구를 적으면 QR 아래 띠, 위 말풍선, 카드 테두리 중 하나로 문구가 들어간 이미지를 만들어 줘요. 프레임 색은 가게 색에 맞춰 바꿀 수 있고, 인쇄할 때도 ‘프레임·문구 포함’을 고르면 그대로 나와요.</p>'
 '<p>문구는 ‘무엇을 얻는지’가 드러나게 짧게 쓰는 것이 효과가 좋아요. “메뉴 보기”, “쿠폰 받기”, “예약하기”처럼 동사로 끝나는 말을 추천해요.</p>'),
('QR코드 스캔하는 법 (휴대폰)',
 '<ul><li><b>아이폰</b> — 기본 카메라 앱을 켜고 QR에 비추면 화면 위에 링크가 떠요. 제어 센터의 ‘코드 스캐너’도 있어요.</li>'
 '<li><b>갤럭시</b> — 기본 카메라에서 QR에 비추면 바로 인식돼요. 안 되면 카메라 설정의 ‘QR 코드 스캔’을 켜세요. 빠른 설정 창의 ‘QR 스캔’ 버튼도 있어요.</li>'
 '<li><b>네이버·카카오톡</b> — 네이버 앱 검색창 오른쪽의 렌즈 또는 QR 버튼, 카카오톡 더보기(…) 탭 위쪽 스캔 버튼으로 찍을 수 있어요.</li>'
 '<li><b>사진·캡처 속 QR</b> — 이미 받은 사진이나 화면 캡처에 있는 QR은 ‘QR코드 스캔(읽기)’ 도구에 사진을 넣으면 내용을 읽어 줘요.</li></ul>'
 '<p>QR을 찍으면 나오는 주소가 낯설거나 줄임 주소라면 바로 누르지 말고 주소를 확인하세요. 주차장·전단지에 가짜 QR을 덧붙여 개인정보를 빼가는 ‘큐싱’ 사기가 있어요.</p>'),
('QR코드가 안 읽힐 때 확인할 것',
 '<ol><li><b>색 대비</b> — 점은 진하게, 바탕은 밝게. 파스텔 점이나 어두운 바탕은 못 읽는 기기가 많아요.</li>'
 '<li><b>여백</b> — QR 바깥에 최소 2칸(권장 4칸) 흰 여백이 있어야 해요. 테두리에 바짝 붙여 인쇄하면 인식률이 떨어져요.</li>'
 '<li><b>로고 크기</b> — 로고는 전체의 20~25% 이하로. 오류 복원 ‘최고(30%)’일 때도 너무 크면 읽히지 않아요.</li>'
 '<li><b>내용 길이</b> — 긴 주소는 QR이 촘촘해져요. 가능하면 짧은 주소를 쓰거나 크게 인쇄하세요.</li>'
 '<li><b>인쇄 품질</b> — 번지거나 반사되는 코팅지는 인식이 어려워요. 무광 용지가 좋아요.</li></ol>'
 '<p>만든 직후 나오는 ‘읽기 확인’이 실패하면 로고를 줄이거나 점 모양·색을 기본으로 바꿔 보세요. 인쇄한 뒤에도 휴대폰 두세 대로 한 번씩 찍어 보는 것이 가장 확실해요.</p>'),
('QR코드 만들기, 무료로 계속 써도 되나요?',
 '<p>여기서 만든 QR은 내용이 그림 안에 그대로 담기는 ‘정적 QR’이라 유효기간이 없고, 사이트를 거치지 않아 스캔 횟수 제한이나 갑자기 끊기는 일이 없어요. 상업용 전단지·메뉴판·명함에도 자유롭게 써도 돼요. 다만 정적 QR은 인쇄한 뒤 내용을 바꿀 수 없으니, 링크가 바뀔 수 있다면 내 홈페이지의 고정 주소(예: 블로그 공지 글)를 넣어 두고 그 글 내용을 바꾸는 방법을 쓰세요.</p>'
 '<p>일부 사이트의 ‘동적 QR’은 가입 후 일정 기간이 지나면 유료로 바뀌거나, 해지하면 인쇄한 QR이 작동하지 않는 경우가 있어요. 오래 쓸 인쇄물에는 정적 QR이 안전해요.</p>'),
]

FAQ = [
('큐알코드 만들기 무료인가요?', '네, 가입 없이 무료이고 만든 QR은 기간·횟수 제한 없이 계속 작동해요. 상업용 인쇄물에도 쓸 수 있어요.'),
('QR코드를 A4에 여러 개 인쇄하려면요?', '‘인쇄하기’에서 크기(cm)와 개수(또는 A4에 맞는 만큼)를 고르고 ‘A4로 인쇄·PDF 저장’을 누르세요. 배율은 실제 크기(100%)로 두세요.'),
('QR코드에 문구를 넣을 수 있나요?', '‘프레임·문구 넣기’에서 문구와 모양(아래 띠·위 말풍선·카드)을 고르면 문구가 들어간 이미지를 PNG로 받을 수 있어요.'),
('만든 QR을 다시 고치고 싶어요', '‘최근 만든 QR’에서 누르면 그 내용이 다시 입력돼요. 다만 이미 인쇄한 QR의 내용은 바꿀 수 없어요.'),
('QR코드 스캔은 어디서 해요?', '휴대폰 기본 카메라로 비추면 돼요. 사진이나 캡처 속 QR은 ‘QR코드 스캔(읽기)’ 도구에 이미지를 넣으면 읽어 줘요.'),
('로고를 넣으면 잘 안 읽혀요', '로고 크기를 20% 안팎으로 줄이고 오류 복원을 ‘최고’로 두세요. 만든 뒤 ‘읽기 확인’이 성공하는지 보고 내려받으세요.'),
('인쇄용으로는 어떤 파일이 좋아요?', '크게 인쇄하거나 디자이너에게 넘길 때는 SVG, 문서·카톡에 넣을 때는 PNG가 편해요. PDF가 필요하면 인쇄 창에서 PDF로 저장하세요.'),
('QR코드 크기는 최소 몇 cm여야 해요?', '가까이서 찍는 명함·스티커는 2cm 이상을 권해요. 찍는 거리의 10분의 1 정도가 기준이라, 1m 떨어진 포스터는 10cm 이상이 좋아요.'),
('와이파이 QR코드도 만들 수 있나요?', '‘와이파이’ 칸에 이름(SSID)과 비밀번호를 넣으면 찍기만 해도 바로 연결되는 QR이 돼요. 가게에 붙일 안내 카드는 와이파이 QR 도구가 더 편해요.'),
]

H2 = 'QR코드 만들기 더 알아보기 — 큐알코드 스티커·프레임·스캔·인쇄 크기'

if __name__ == '__main__':
    print(boost('qr/qr-code.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2, subs=SUBS))
