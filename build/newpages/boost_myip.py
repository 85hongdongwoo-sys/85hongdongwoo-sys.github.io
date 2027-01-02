#!/usr/bin/env python3
"""내 IP 주소 확인(/net/my-ip.html) 보강 — 2027-01-02
경쟁(네이버 '내 아이피', ip.pe.kr, whatismyip) 대비 더한 것:
 들어오자마자 자동 확인, 통신사·대략 지역·나라(Cloudflare 정보, 안 되면 ipwho.is), VPN·해외 접속 의심 안내,
 다른 IP 조회(종류·사설/공인·통신사), 내 기기·브라우저 정보, 고객센터 문의용 전체 복사,
 사설 IP 찾는 법(윈도우·맥·아이폰·안드로이드·공유기) 탭, 내 IP 바꾸는 법.
검색어(네이버, 2027-01): 내아이피 233,300 / 내아이피확인 18,600 / 아이피주소 10,140 / ip확인 3,880 / 아이피주소확인 3,570 /
 아이피조회 820 / 내아이피변경 390 / 아이피주소위치 50 / 아이피바꾸는법 40 / PC아이피 25 / 공인아이피조회 15 / VPN아이피 10."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

SUBS = [
    ('style="font-size:20px;word-break:break-all"', 'style="font-size:clamp(15px,4.2vw,20px);word-break:break-all;letter-spacing:-.2px"'),
    ("HL.$$('#tbl button').forEach(function(b){b.onclick=function(){HL.copy(b.dataset.c)}})},'확인하는 중…');",
     "HL.$$('#tbl button').forEach(function(b){b.onclick=function(){HL.copy(b.dataset.c)}});window.MYIP={v4:v4,v6:v6,pref:pref};document.dispatchEvent(new CustomEvent('myip',{detail:window.MYIP}))},'확인하는 중…');"),
    ('<p class="note">버튼을 누르면 IP 응답 서비스 ipify에 요청을 보내 그 서비스에 보이는 내 주소를 받아 와요. 다른 정보는 보내지 않아요.</p>',
     '<p class="note">페이지를 열면 IP 응답 서비스(ipify)와 홍라이프 서버에 한 번 요청해서, 그쪽에 보이는 내 주소와 통신사·대략 지역을 받아 와요. 따로 저장하지 않아요.</p>'),
]

HTML = r'''
<div class="ix">
<style>
.ix{margin-top:14px}
.ix-h{font-size:15px;font-weight:600;margin:16px 0 8px;color:#2b2f55}
.ix-isp{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.ix-isp div{background:#f6f7fc;border-radius:12px;padding:10px 12px}
.ix-isp small{display:block;font-size:12.5px;color:#667}
.ix-isp b{font-size:16px;font-weight:600;color:#2b2f55;word-break:keep-all}
.ix-warn{background:#fff7e8;border:1px solid #f4d9a6;border-radius:10px;padding:9px 12px;font-size:14px;color:#6b4a10;margin-top:8px}
.ix-row{display:flex;gap:8px;flex-wrap:wrap}
.ix-row input{flex:1;min-width:180px}
.ix-out{font-size:14px;margin-top:8px;line-height:1.7}
.ix-tabs{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px}
.ix-tabs button{border:1px solid #d7dbf0;background:#fff;border-radius:999px;padding:5px 12px;font-size:13.5px;color:#3a3f7a;cursor:pointer}
.ix-tabs button.on{background:#eceeff;border-color:#8b93e8}
.ix-pane{background:#f6f7fc;border-radius:12px;padding:12px 14px;font-size:14px;line-height:1.7}
.ix-pane ol{margin:0;padding-left:20px}
.ix-pane code{background:#fff;border:1px solid #e1e4f0;border-radius:5px;padding:1px 6px;font-size:13px}
@media(max-width:560px){.ix-isp{grid-template-columns:1fr 1fr}}
</style>
<div class="ix-h">통신사·대략 위치</div>
<div class="ix-isp" id="ixIsp"><div><small>통신사</small><b>확인 중…</b></div><div><small>나라</small><b>-</b></div><div><small>지역</small><b>-</b></div></div>
<div id="ixWarn"></div>
<p class="note">IP로 알 수 있는 위치는 통신사 장비가 있는 도시 수준이라 실제 집 주소와는 다르고, 수십 km 떨어지게 나오는 경우도 흔해요.</p>
<div class="ix-h">내 기기·브라우저</div>
<div class="tbl-wrap"><table class="tbl" id="ixDev"></table></div>
<div class="btns"><button class="btn ghost" type="button" id="ixCopy">모두 복사 (고객센터 문의용)</button></div>
<div class="ix-h">다른 IP 주소 조회</div>
<div class="ix-row"><input id="ixQ" placeholder="예: 8.8.8.8 또는 192.168.0.1" inputmode="decimal" aria-label="조회할 IP 주소"><button class="btn" type="button" id="ixGo">조회</button></div>
<div class="ix-out" id="ixOut"></div>
<div class="ix-h">내 사설 IP(내부 IP) 찾는 법</div>
<div class="ix-tabs" id="ixTabs"><button type="button" data-p="win" class="on">윈도우</button><button type="button" data-p="mac">맥</button><button type="button" data-p="ios">아이폰</button><button type="button" data-p="and">안드로이드</button><button type="button" data-p="rt">공유기</button></div>
<div class="ix-pane" id="ixPane"></div>
</div>
'''

JS = r'''<script>
(function(){var $=HL.$;if(!$('#go'))return;
var API=(window.HL_API||'https://hl-rate.85hongdongwoo.workers.dev');var GEO=null;
var ISP=[[/sk ?broadband|hanaro/i,'SK브로드밴드'],[/sk ?telecom/i,'SK텔레콤 (휴대폰)'],[/korea ?telecom|^kt\b|kt corp/i,'KT'],[/lg ?dacom|lg ?u\+|lg ?uplus|lguplus/i,'LG유플러스'],[/lg ?hellovision|cj ?hellovision/i,'LG헬로비전'],[/t-?broad|tbroad/i,'SK브로드밴드(옛 티브로드)'],[/d'?live|c&m/i,'딜라이브'],[/hcn/i,'HCN'],[/kakao/i,'카카오'],[/naver/i,'네이버'],[/google/i,'구글'],[/amazon|aws/i,'아마존(AWS)'],[/cloudflare/i,'클라우드플레어'],[/microsoft|azure/i,'마이크로소프트'],[/oracle/i,'오라클']];
function isp(o){o=o||'';for(var i=0;i<ISP.length;i++)if(ISP[i][0].test(o))return ISP[i][1]+(ISP[i][1].indexOf('(')<0&&!/^[가-힣]+$/.test(o)?'':'');return o||'알 수 없음'}
function cname(c){try{return new Intl.DisplayNames(['ko'],{type:'region'}).of(c)}catch(e){return c}}
var CITY={'Seoul':'서울','Busan':'부산','Incheon':'인천','Daegu':'대구','Daejeon':'대전','Gwangju':'광주','Ulsan':'울산','Sejong':'세종','Suwon':'수원','Seongnam':'성남','Goyang':'고양','Yongin':'용인','Bucheon':'부천','Ansan':'안산','Anyang':'안양','Cheongju':'청주','Jeonju':'전주','Cheonan':'천안','Changwon':'창원','Pohang':'포항','Jeju City':'제주','Gimhae':'김해','Hwaseong':'화성','Namyangju':'남양주','Pyeongtaek':'평택','Uijeongbu':'의정부','Paju':'파주','Gimpo':'김포','Siheung':'시흥','Gwangmyeong':'광명','Wonju':'원주','Chuncheon':'춘천','Gangneung':'강릉','Gumi':'구미','Jinju':'진주','Mokpo':'목포','Yeosu':'여수','Suncheon':'순천','Gunsan':'군산','Iksan':'익산'};
var REG={'Seoul':'서울','Busan':'부산','Incheon':'인천','Daegu':'대구','Daejeon':'대전','Gwangju':'광주','Ulsan':'울산','Sejong-si':'세종','Gyeonggi-do':'경기','Gangwon-do':'강원','Chungcheongbuk-do':'충북','Chungcheongnam-do':'충남','Jeollabuk-do':'전북','Jeollanam-do':'전남','Gyeongsangbuk-do':'경북','Gyeongsangnam-do':'경남','Jeju-do':'제주','North Chungcheong':'충북','South Chungcheong':'충남','North Jeolla':'전북','South Jeolla':'전남','North Gyeongsang':'경북','South Gyeongsang':'경남','Gangwon':'강원','Gyeonggi':'경기','Jeju':'제주'};
function kcity(c){return CITY[c]||c||''}function kreg(r){return REG[r]||r||''}
async function j(u,ms){var c=new AbortController(),t=setTimeout(function(){c.abort()},ms||6000);try{var r=await fetch(u,{cache:'no-store',signal:c.signal,credentials:'omit'});if(!r.ok)throw 0;return await r.json()}catch(e){return null}finally{clearTimeout(t)}}
async function geo(ip){var g=null;if(!ip){g=await j(API+'/ip');if(g&&g.ip)return{ip:g.ip,cc:g.country,reg:g.region,city:g.city,org:g.org,asn:g.asn,tz:g.tz}}
 var w=await j('https://ipwho.is/'+(ip?encodeURIComponent(ip):'')+'?fields=ip,success,country_code,region,city,connection,timezone');if(w&&w.success!==false&&w.ip)return{ip:w.ip,cc:w.country_code,reg:w.region,city:w.city,org:(w.connection||{}).isp||(w.connection||{}).org,asn:(w.connection||{}).asn,tz:(w.timezone||{}).id};return null}
function showGeo(g){var B=function(k,v){return'<div><small>'+k+'</small><b>'+HL.esc(v||'-')+'</b></div>'};
 if(!g){$('#ixIsp').innerHTML=B('통신사','확인하지 못했어요')+B('나라','-')+B('지역','-');return}
 $('#ixIsp').innerHTML=B('통신사',isp(g.org))+B('나라',(g.cc?cname(g.cc):'-'))+B('지역',[kreg(g.reg),kcity(g.city)].filter(function(x,i,a){return x&&a.indexOf(x)===i}).join(' ')||'-');
 var btz=Intl.DateTimeFormat().resolvedOptions().timeZone,w=[];
 if(g.cc&&g.cc!=='KR'&&/^Asia\/Seoul$/.test(btz))w.push('한국 시간대인데 IP는 '+cname(g.cc)+'로 보여요. VPN·해외 서버(프록시)를 거치고 있을 수 있어요.');
 if(/amazon|google|microsoft|oracle|digitalocean|ovh|hetzner|linode|vultr|m247|datacamp|cloudflare/i.test(g.org||''))w.push('통신사 대신 서버 회사('+HL.esc(g.org)+')로 보여요. VPN이나 회사·학교 프록시를 쓰는 중일 가능성이 높아요.');
 $('#ixWarn').innerHTML=w.map(function(x){return'<div class="ix-warn">'+x+'</div>'}).join('')}
function ua(){var u=navigator.userAgent,os=/Windows NT 10/.test(u)?'Windows 10/11':/Windows/.test(u)?'Windows':/iPhone|iPad|iPod/.test(u)?'iOS (아이폰·아이패드)':/Android ([\d.]+)/.test(u)?'Android '+RegExp.$1:/Mac OS X/.test(u)?'macOS':/CrOS/.test(u)?'ChromeOS':/Linux/.test(u)?'Linux':'알 수 없음';
 var br=/SamsungBrowser\/([\d.]+)/.test(u)?'삼성 인터넷 '+RegExp.$1:/Whale\/([\d.]+)/.test(u)?'네이버 웨일 '+RegExp.$1:/Edg\/([\d.]+)/.test(u)?'Edge '+RegExp.$1:/KAKAOTALK/.test(u)?'카카오톡 인앱 브라우저':/NAVER/.test(u)?'네이버 앱 브라우저':/Chrome\/([\d.]+)/.test(u)?'Chrome '+RegExp.$1:/Firefox\/([\d.]+)/.test(u)?'Firefox '+RegExp.$1:/Version\/([\d.]+).*Safari/.test(u)?'Safari '+RegExp.$1:'알 수 없음';
 return[['운영체제',os],['브라우저',br.replace(/(\d+\.\d+)[\d.]*/,'$1')],['화면 크기',screen.width+' × '+screen.height+' (배율 '+(window.devicePixelRatio||1)+')'],['언어',navigator.language||'-'],['시간대',Intl.DateTimeFormat().resolvedOptions().timeZone||'-'],['쿠키',navigator.cookieEnabled?'켜짐':'꺼짐']]}
var DEV=ua();$('#ixDev').innerHTML=DEV.map(function(x){return'<tr><th>'+x[0]+'</th><td>'+HL.esc(x[1])+'</td></tr>'}).join('');
document.addEventListener('myip',function(e){var d=e.detail;geo(null).then(function(g){GEO=g;showGeo(g)})});
$('#ixCopy').onclick=function(){var m=window.MYIP||{},L=['[내 IP 확인 · '+new Date().toLocaleString('ko-KR')+']','IPv4: '+(m.v4||'없음'),'IPv6: '+(m.v6||'없음')];if(GEO)L.push('통신사: '+isp(GEO.org)+(GEO.asn?' (AS'+GEO.asn+')':''),'나라·지역: '+(GEO.cc?cname(GEO.cc):'')+' '+kreg(GEO.reg)+' '+kcity(GEO.city));DEV.forEach(function(x){L.push(x[0]+': '+x[1])});HL.copy(L.join('\n'),'확인 결과를 모두 복사했어요')};
/* 다른 IP 조회 */
async function look(){var q=$('#ixQ').value.trim();if(!q)return;var t='';try{t=q.indexOf(':')>=0?HLNet.v6type(HLNet.v6(q).n):HLNet.v4type(HLNet.v4(q))}catch(e){$('#ixOut').innerHTML='<span style="color:#c23a3a">'+HL.esc(e.message||'IP 주소 형식이 아니에요')+'</span>';return}
 var pub=!/사설|루프백|링크 로컬|CGNAT|예약|문서|멀티캐스트|이 네트워크|브로드캐스트|고유 로컬|로컬/.test(t);
 $('#ixOut').innerHTML='<b>'+HL.esc(q)+'</b> · '+HL.esc(t||'공인 IP')+(pub?' · 통신사 조회 중…':' · 인터넷에서는 보이지 않는 내부 주소라 통신사·위치 조회가 안 돼요');if(!pub)return;
 var g=await geo(q);$('#ixOut').innerHTML='<b>'+HL.esc(q)+'</b> · '+HL.esc(t||'공인 IP')+'<br>'+(g?'통신사: '+HL.esc(isp(g.org))+(g.asn?' (AS'+g.asn+')':'')+' · '+HL.esc((g.cc?cname(g.cc):'')+' '+kreg(g.reg)+' '+kcity(g.city)):'통신사 정보를 가져오지 못했어요')}
$('#ixGo').onclick=look;$('#ixQ').addEventListener('keydown',function(e){if(e.key==='Enter')look()});
/* 사설 IP 찾는 법 */
var P={win:'<ol><li>키보드에서 <code>윈도우 키 + R</code>을 누르고 <code>cmd</code> 입력 후 엔터</li><li>검은 창에 <code>ipconfig</code> 입력 후 엔터</li><li>‘IPv4 주소’ 줄의 숫자(예: 192.168.0.12)가 내 PC의 사설 IP, ‘기본 게이트웨이’가 공유기 주소예요</li></ol><p style="margin:6px 0 0">설정으로 볼 때: 설정 → 네트워크 및 인터넷 → 사용 중인 연결(이더넷·Wi-Fi) → 속성 → ‘IPv4 주소’</p>',
 mac:'<ol><li>화면 왼쪽 위 사과 메뉴 → 시스템 설정 → 네트워크</li><li>연결된 Wi-Fi 또는 이더넷 → ‘세부사항’</li><li>‘TCP/IP’에서 IP 주소(사설 IP)와 라우터(공유기 주소)를 확인해요</li></ol><p style="margin:6px 0 0">터미널이라면 <code>ipconfig getifaddr en0</code></p>',
 ios:'<ol><li>설정 → Wi-Fi</li><li>연결된 와이파이 이름 옆 ⓘ 누르기</li><li>‘IP 주소’가 사설 IP, ‘라우터’가 공유기 주소예요</li></ol><p style="margin:6px 0 0">LTE·5G로 연결 중이면 사설 IP 대신 통신사가 정한 주소를 써서 설정에 따로 나오지 않아요.</p>',
 and:'<ol><li>설정 → 연결(또는 네트워크 및 인터넷) → Wi-Fi</li><li>연결된 와이파이의 톱니바퀴 ⚙ 누르기</li><li>‘IP 주소’ 항목을 확인해요 (기종에 따라 ‘고급’ 또는 ‘더보기’ 안에 있어요)</li></ol><p style="margin:6px 0 0">삼성 갤럭시: 설정 → 휴대전화 정보 → 상태 정보 → ‘IP 주소’에서도 볼 수 있어요.</p>',
 rt:'<ol><li>공유기 주소(보통 <code>192.168.0.1</code>, <code>192.168.1.1</code>, ipTIME은 <code>192.168.0.1</code>)를 브라우저 주소창에 입력</li><li>공유기 관리자 비밀번호로 로그인</li><li>‘연결 장치’·‘DHCP 클라이언트 목록’에서 집 안 기기마다 받은 사설 IP를 한 번에 볼 수 있어요</li></ol><p style="margin:6px 0 0">공유기 관리 화면의 ‘인터넷 연결 정보’에 나오는 주소가 이 페이지 위쪽의 공인 IP와 같아요.</p>'};
function pane(k){$('#ixPane').innerHTML=P[k];[].forEach.call($('#ixTabs').children,function(b){b.classList.toggle('on',b.dataset.p===k)})}
$('#ixTabs').onclick=function(e){var b=e.target.closest('button');if(b)pane(b.dataset.p)};
var u=navigator.userAgent;pane(/iPhone|iPad/.test(u)?'ios':/Android/.test(u)?'and':/Mac OS X/.test(u)?'mac':'win');
/* 열자마자 확인 */
setTimeout(function(){if(!window.MYIP)$('#go').click()},300);
})();
</script>'''

BODY = [
('내 아이피 확인, 들어오면 바로 보여요',
 '<p>이 페이지를 열면 자동으로 내 공인 IP 주소를 확인해서 맨 위에 보여 줘요. IPv4 주소(예: 211.234.xx.xx)와 IPv6 주소(예: 2001:2d8:…)를 따로 보여 주고, 사이트에 접속할 때 기본으로 어느 쪽이 쓰이는지도 알려 줘요. 숫자 옆 ‘복사’ 버튼을 누르면 바로 붙여 넣을 수 있어요.</p>'
 '<p>아래 ‘통신사·대략 위치’에는 이 IP를 관리하는 통신사(SK브로드밴드, KT, LG유플러스 등)와 나라·도시가 나와요. 게임·은행·회사 VPN 고객센터에서 “지금 IP 주소 알려 주세요”라고 할 때는 ‘모두 복사’를 누르면 IP·통신사·운영체제·브라우저 정보가 한 번에 복사돼서 그대로 보내면 돼요.</p>'),
('공인 IP와 사설 IP, 무엇을 확인해야 할까',
 '<p>IP 주소에는 두 가지가 있어요. <b>공인 IP</b>는 인터넷 바깥에서 나를 가리키는 주소로, 통신사가 집 공유기(또는 휴대폰)에 줘요. 이 페이지 맨 위에 나오는 주소가 공인 IP예요. <b>사설 IP</b>는 공유기 안쪽에서 기기마다 나눠 주는 주소(192.168.x.x, 10.x.x.x, 172.16~31.x.x)로, 집 밖에서는 보이지 않아요.</p>'
 '<table class="tbl"><thead><tr><th>이럴 때</th><th>확인할 IP</th></tr></thead><tbody>'
 '<tr><td>게임·사이트 접속 차단 문의, 회사 VPN 허용 등록</td><td>공인 IP (이 페이지 위쪽)</td></tr>'
 '<tr><td>프린터·NAS·CCTV 연결, 포트포워딩 설정</td><td>사설 IP (아래 ‘찾는 법’)</td></tr>'
 '<tr><td>원격 접속(집 PC를 밖에서)</td><td>둘 다 — 공인 IP + 포트포워딩할 사설 IP</td></tr>'
 '<tr><td>공유기 관리 화면 들어가기</td><td>기본 게이트웨이 (보통 192.168.0.1)</td></tr></tbody></table>'
 '<p>같은 집 와이파이에 연결된 휴대폰과 컴퓨터는 공인 IP가 똑같이 나와요. 공유기 하나가 바깥에 한 주소로 대표해서 나가기 때문이에요. 반대로 휴대폰 데이터(LTE·5G)로 바꾸면 통신사 주소로 바뀌어 다른 공인 IP가 나와요.</p>'),
('IP 주소로 위치를 알 수 있나요?',
 '<p>IP 주소로 알 수 있는 것은 ‘어느 통신사의, 대략 어느 도시에 있는 장비’ 정도예요. 통신사는 지역마다 주소 묶음을 나눠 쓰기 때문에 도시나 시도까지는 비슷하게 맞는 경우가 많지만, 동네·집 주소까지는 알 수 없어요. 실제로는 통신사 중앙 장비가 있는 서울·대전·부산 등으로 나오거나, 수십 km 떨어진 도시로 나오는 일이 흔해요.</p>'
 '<p>집 주소 같은 개인정보는 통신사만 가지고 있고, 수사기관이 법적 절차를 밟아야 받을 수 있어요. 휴대폰 데이터로 접속하면 위치는 더 부정확해져서, 전국이 한두 도시로 나오기도 해요.</p>'),
('VPN·프록시를 쓰면 IP가 어떻게 보여요?',
 '<p>VPN을 켜면 이 페이지에 나오는 공인 IP가 VPN 서버의 주소로 바뀌어요. 그래서 통신사 칸에 SK브로드밴드·KT 같은 국내 통신사 대신 해외 서버 회사 이름이 나오거나, 나라가 일본·미국 등으로 나와요. 브라우저 시간대는 한국인데 IP 나라가 다르면 ‘VPN·해외 서버를 거치고 있을 수 있어요’라고 알려 줘요.</p>'
 '<p>VPN을 켠 상태에서 은행·정부 사이트에 접속이 안 되거나, 해외 IP로 보여서 본인 인증이 막히는 경우가 있어요. 이런 문제가 있을 때 먼저 이 페이지로 지금 어떤 IP로 나가는지 확인해 보세요. 회사·학교 네트워크는 프록시 서버를 거쳐 회사 이름이 나오기도 해요.</p>'),
('내 IP 주소 바꾸는 법 (내아이피 변경)',
 '<ul><li><b>공유기 껐다 켜기</b> — 가정용 인터넷은 공유기(모뎀)를 10분 이상 꺼 두었다가 켜면 통신사가 새 공인 IP를 주는 경우가 많아요. 다만 통신사·상품에 따라 같은 IP가 오래 유지되기도 해요.</li>'
 '<li><b>휴대폰 비행기 모드</b> — LTE·5G는 비행기 모드를 켰다 끄면 새 주소를 받는 경우가 많아요.</li>'
 '<li><b>와이파이 ↔ 데이터 바꾸기</b> — 연결을 바꾸면 전혀 다른 통신사 주소가 돼요.</li>'
 '<li><b>사설 IP 바꾸기</b> — 공유기 관리 화면에서 ‘DHCP 고정 할당’을 바꾸거나, 기기에서 IP를 수동으로 지정해요. 바깥에 보이는 공인 IP는 그대로예요.</li></ul>'
 '<p>바꾼 뒤에는 이 페이지를 새로고침해서 주소가 바뀌었는지 확인하세요. 게임이나 사이트에서 IP 차단을 당했을 때 주소를 바꿔 차단을 피하는 것은 그 서비스 약관 위반이 될 수 있으니 고객센터에 먼저 문의하는 게 좋아요.</p>'),
('IPv4와 IPv6 차이',
 '<p>IPv4는 0~255 숫자 네 개로 된 주소(예: 121.134.56.78)라서 전 세계에 약 43억 개밖에 없어요. 주소가 모자라서 만든 것이 IPv6로, 콜론(:)으로 구분한 16진수 8묶음(예: 2001:2d8:e1b4::1)이고 사실상 무한에 가까운 수가 있어요. 우리나라 휴대폰 데이터(SKT·KT·LGU+)는 IPv6를 많이 쓰고, 가정용 인터넷은 아직 IPv4만 주는 경우가 많아요.</p>'
 '<p>IPv6가 ‘없음’으로 나와도 인터넷 사용에는 아무 문제가 없어요. 둘 다 나온다면 ‘사이트에 기본으로 보이는 주소’가 실제로 사이트들이 보게 되는 주소예요. 방화벽 허용 목록에 등록할 때는 IPv4와 IPv6를 모두 등록해야 접속이 끊기지 않아요.</p>'),
('고정 IP와 유동 IP',
 '<p>가정용 인터넷과 휴대폰 데이터는 대부분 <b>유동 IP</b>예요. 통신사가 가진 주소 묶음에서 그때그때 하나를 빌려주는 방식이라, 공유기를 오래 껐다 켜거나 통신사 장비가 바뀌면 주소가 달라져요. 반대로 <b>고정 IP</b>는 늘 같은 주소를 쓰는 상품으로, 회사 서버·CCTV 원격 감시·매장 POS처럼 바깥에서 항상 같은 주소로 찾아와야 할 때 따로 신청해요(보통 월 요금이 더 붙어요).</p>'
 '<p>회사 VPN이나 거래소·관공서 시스템에 ‘허용 IP’를 등록했는데 어느 날 갑자기 접속이 막혔다면, 집 인터넷의 유동 IP가 바뀐 경우가 많아요. 이 페이지에서 지금 주소를 다시 확인해 새로 등록하면 돼요. 주소가 자주 바뀌어 번거롭다면 공유기의 DDNS(동적 DNS) 기능으로 ‘내집.iptime.org’ 같은 이름을 붙여 쓰는 방법도 있어요.</p>'),
('특수한 IP 주소 한눈에',
 '<table class="tbl"><thead><tr><th>주소 범위</th><th>뜻</th></tr></thead><tbody>'
 '<tr><td>10.0.0.0 ~ 10.255.255.255</td><td>사설 IP (회사·큰 공유기)</td></tr>'
 '<tr><td>172.16.0.0 ~ 172.31.255.255</td><td>사설 IP</td></tr>'
 '<tr><td>192.168.0.0 ~ 192.168.255.255</td><td>사설 IP (가정용 공유기)</td></tr>'
 '<tr><td>100.64.0.0 ~ 100.127.255.255</td><td>통신사 공유 주소(CGNAT)</td></tr>'
 '<tr><td>127.0.0.1</td><td>내 컴퓨터 자신(루프백)</td></tr>'
 '<tr><td>169.254.x.x</td><td>주소를 못 받았을 때 자동 주소 — 인터넷 연결 문제 신호</td></tr>'
 '<tr><td>fe80::로 시작</td><td>IPv6 링크 로컬(같은 네트워크 안에서만)</td></tr></tbody></table>'
 '<p>내 PC의 IP가 169.254로 시작하면 공유기에서 주소를 받지 못한 상태예요. 랜선·와이파이 연결을 확인하고 공유기를 다시 켜 보세요. 공유기 관리 화면에 나오는 인터넷 주소가 100.64로 시작하면 통신사가 여러 집이 한 공인 IP를 나눠 쓰게 하는 방식(CGNAT)이라 포트포워딩이 안 될 수 있어요.</p>'),
('포트포워딩·원격 접속할 때 IP 쓰는 법',
 '<ol><li>밖에서 들어올 기기(PC·NAS·CCTV)의 <b>사설 IP</b>를 확인하고, 공유기에서 그 주소를 고정(DHCP 고정 할당)해요.</li>'
 '<li>공유기 관리 화면 → 포트포워드(또는 가상 서버)에서 외부 포트와 그 사설 IP·내부 포트를 연결해요.</li>'
 '<li>밖에서는 이 페이지에 나온 <b>공인 IP:포트</b>(예: 211.234.xx.xx:8080)로 접속해요.</li>'
 '<li>접속이 안 되면 공유기 인터넷 주소와 이 페이지의 공인 IP가 같은지 확인하세요. 다르면 공유기 앞에 장비가 하나 더 있거나 CGNAT 환경이에요.</li></ol>'
 '<p>원격 데스크톱(3389)이나 NAS 관리 포트를 그대로 열어 두면 해킹 시도가 많이 들어와요. 비밀번호를 길게 바꾸고, 가능하면 공유기 VPN 서버 기능을 켜서 VPN으로 들어오는 방식을 권해요.</p>'),
('내 IP 확인이 필요한 흔한 상황',
 '<ul><li><b>게임·커뮤니티 차단 문의</b> — “해당 IP에서 접속이 제한되었습니다”가 뜨면 고객센터에 지금 공인 IP를 알려 줘야 해요. ‘모두 복사’로 한 번에 보내면 편해요.</li>'
 '<li><b>재택근무 VPN·사내 시스템</b> — 회사에서 집 IP를 허용 목록에 등록해 달라고 할 때. 유동 IP라면 바뀔 때마다 다시 알려야 해요.</li>'
 '<li><b>증권·코인 거래소 API</b> — API 키를 만들 때 허용 IP를 적는 칸이 있어요. IPv6로 접속 중이면 IPv6도 함께 등록해야 해요.</li>'
 '<li><b>홈캠·NAS·CCTV 원격 보기</b> — 밖에서 집 장비에 접속하려면 공인 IP와 포트포워딩이 필요해요.</li>'
 '<li><b>이상한 로그인 알림</b> — “새로운 IP에서 로그인했습니다” 메일을 받았다면, 메일에 적힌 IP를 ‘다른 IP 조회’에 넣어 내 주소인지, 어느 나라 통신사인지 확인해 보세요. 내 주소가 아니고 해외로 나오면 바로 비밀번호를 바꾸세요.</li>'
 '<li><b>인터넷 속도·연결 문제</b> — 통신사 고객센터에 문의할 때 공인 IP와 통신사 이름을 알려 주면 확인이 빨라요.</li></ul>'),
('휴대폰(LTE·5G) IP의 특징',
 '<p>휴대폰 데이터로 접속하면 통신사(SKT·KT·LG유플러스)가 주는 주소가 보여요. 휴대폰 통신망은 많은 사용자가 같은 공인 IPv4를 나눠 쓰는 경우가 많아서, 내 IPv4가 다른 사람과 같을 수 있어요. 대신 IPv6는 기기마다 따로 받는 경우가 많아요. 그래서 휴대폰에서는 IPv4 위치가 전국적으로 한두 도시로만 나오기도 하고, 이동 중에는 같은 날에도 주소가 여러 번 바뀌어요.</p>'
 '<p>휴대폰 핫스팟에 노트북을 연결하면 노트북도 휴대폰과 같은 공인 IP로 보여요. 알뜰폰은 망을 빌려준 통신사 이름으로 나오는 게 정상이에요.</p>'),
('다른 IP 주소 조회하기',
 '<p>‘다른 IP 주소 조회’ 칸에 주소를 넣으면 그 주소가 사설 IP인지, 공인 IP인지, 루프백(127.0.0.1)·통신사 공유 주소(CGNAT, 100.64.x.x) 같은 특수 주소인지 알려 줘요. 공인 IP라면 통신사와 대략 나라·지역도 함께 보여 줘요. 서버 접속 기록(로그)에 찍힌 낯선 IP가 어디 것인지, 메일 헤더의 발신 IP가 어느 나라인지 확인할 때 쓰면 돼요.</p>'),
]

FAQ = [
('내 아이피는 어디서 확인해요?', '이 페이지를 열면 맨 위에 바로 나와요. 버튼을 누를 필요 없이 자동으로 IPv4·IPv6 주소를 확인하고, 아래에 통신사와 대략 지역까지 보여 줘요.'),
('PC 아이피와 휴대폰 아이피가 왜 같아요?', '같은 공유기(와이파이)에 연결되어 있으면 바깥에 보이는 공인 IP가 같아요. 휴대폰을 데이터로 바꾸면 다른 주소가 나와요.'),
('사설 IP는 어떻게 확인해요?', '윈도우는 cmd에서 ipconfig, 아이폰은 설정 → Wi-Fi → ⓘ, 안드로이드는 와이파이 톱니바퀴에서 볼 수 있어요. 페이지 아래 ‘사설 IP 찾는 법’ 탭에 기기별 순서가 있어요.'),
('통신사가 엉뚱하게 나와요', 'VPN이나 회사·학교 프록시, 클라우드 서버를 거치면 그 회사 이름이 나와요. 알뜰폰은 실제 망을 빌려준 통신사(SKT·KT·LGU+)로 나오는 경우가 많아요.'),
('위치가 실제와 달라요', 'IP 위치는 통신사 장비 위치를 기준으로 어림한 값이라 다른 도시로 나오는 일이 흔해요. 특히 휴대폰 데이터는 정확도가 더 낮아요.'),
('아이피를 바꾸고 싶어요', '공유기를 10분 이상 껐다 켜거나, 휴대폰은 비행기 모드를 켰다 끄면 새 주소를 받는 경우가 많아요. 바꾼 뒤 이 페이지를 새로고침해 확인하세요.'),
('IPv6가 없음으로 나와요', '지금 연결이 IPv4만 쓰고 있다는 뜻이고 사용에는 문제가 없어요. 가정용 인터넷은 IPv4만 주는 경우가 많아요.'),
('확인한 IP가 저장되나요?', '홍라이프는 확인한 주소를 따로 저장하지 않아요. 통신사·위치 확인을 위해 한 번 요청할 뿐이고, 결과는 이 화면에만 보여요.'),
('공인 IP 조회가 안 돼요', '광고 차단 프로그램이나 회사 방화벽이 IP 응답 서비스를 막으면 ‘연결하지 못했어요’가 나와요. 차단 프로그램을 잠시 끄거나 다른 네트워크에서 다시 열어 보세요.'),
('공유기 주소 192.168.0.1이 안 열려요', '공유기마다 주소가 달라요. 윈도우 ipconfig의 ‘기본 게이트웨이’, 아이폰 와이파이 ⓘ의 ‘라우터’에 나온 주소를 주소창에 넣으세요. ipTIME은 192.168.0.1, 통신사 공유기는 192.168.1.1이나 172.30.1.254인 경우가 많아요.'),
('해외 IP로 나와서 사이트가 막혀요', 'VPN이나 해외 서버를 거치는 브라우저 기능(프라이버시 릴레이 등)을 끄고 다시 열어 보세요. 통신사 칸에 국내 통신사가 나오면 정상이에요.'),
('IP 주소로 해킹당할 수 있나요?', '공인 IP만으로 바로 해킹되지는 않아요. 다만 공유기 관리 비밀번호가 기본값이거나, 포트포워딩으로 원격 접속 포트를 열어 두면 위험해요. 공유기 펌웨어 업데이트와 비밀번호 변경을 권해요.'),
]

H2 = '내 아이피 더 알아보기 — 공인·사설 IP, 위치, VPN, IP 바꾸는 법'

if __name__ == '__main__':
    print(boost('net/my-ip.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2, subs=SUBS))
