#!/usr/bin/env python3
"""특수문자 모음(/text/special-chars.html) 보강 — 2027-01-02
경쟁 사이트 직접 확인(2027-01-02, 내장 브라우저):
 - SNS키보드: 52분류(1만+)·색 칩 탭·아래 고정 '미리보기' 바구니(초기화·복사)·인스타 폰트 92종(실시간 미리보기 5종)·
   인스타 줄바꾸기·공백문자·카오모지 별도 페이지. 단점: 들어가면 '광고 시청 후 계속' 팝업, 광고 많음.
 - devcomma: 16탭(인기·즐겨찾기·최근 복사·공백 문자·표정 이모티콘)·조합 바(전체 복사·비우기·공유)·Unicode/HTML 코드.
 - 서울스타트: 최근 복사 맨 위, 공백 문자 6종(코드·개수), 한글 이모티콘·텍스트 이모티콘.
우리 +10%: 분류 칩 바로가기 + 분류 12→23개, 아래 고정 바구니, 최근 복사·즐겨찾기, 누른 기호 정보(U+코드·HTML·분류·자음+한자키),
 인스타 폰트(영문 글씨체) 24종을 같은 페이지에서 실시간, 인스타 줄바꾸기(빈 줄 유지), 공백 문자 개수 지정 복사, 광고 시청 팝업 없음.
검색어(네이버, 2027-01): 특수문자 76,600 / 특수기호 29,200 / 특수문자이모티콘 21,950 / 하트특수문자 13,450 / 인스타폰트 11,770 /
 인스타줄바꾸기 7,720 / 영어필기체 5,890 / 별특수문자 4,780 / 화살표특수문자 4,660 / 귀여운특수문자 3,400 / 공백문자 2,840 / 카오모지 1,670."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

NEW_GROUPS = r"""['귀여운·감성','୨୧ ꒰ ꒱ ♡̷ ⋆ ˚ ｡ ⁺ ₊ ✧ ˖ ° ⊹ ☁︎ ⟡ ♡ ✿ ❀ ꕤ ❦ ❧ ღ ❥ ☾ ⋆⁺₊⋆ ⸝⸝ ᰔ ɞ ʚ ♬ ₍ᐢ. ̫.ᐢ₎ ᐡ ⑅ ⌒ ˘ ᵕ ׂ ⊂ ⊃ ˙ᵕ˙ ꒦꒷ ⋆｡ﾟ☁︎｡⋆','귀여운 감성 리본 구름 인스타 꾸미기 닉네임'],
['텍스트 이모티콘(카오모지)','(｡•̀ᴗ-)✧ (๑˃̵ᴗ˂̵)و ヽ(•‿•)ノ (づ｡◕‿‿◕｡)づ ʕ•ᴥ•ʔ (ง •̀_•́)ง (╯°□°）╯︵ ┻━┻ ¯\\_(ツ)_/¯ (ಥ﹏ಥ) (T_T) ( •̀ ω •́ )✧ (っ˘ω˘ς ) (⁄ ⁄•⁄ω⁄•⁄ ⁄) ٩(◕‿◕｡)۶ (ᵔᴥᵔ) (•ө•)♡ (*´▽`*) (´；ω；｀) (￣▽￣)ノ ( ˘ ³˘)♥ ◉‿◉ (ㆆ_ㆆ) ಠ_ಠ (⊙_☉) (^_^)v (≧∇≦)/ (ᗒᗨᗕ) ₍ᐢ•ﻌ•ᐢ₎ ( ´∀｀) (o^^)o (｡•́︿•̀｡)','이모티콘 카오모지 표정 얼굴 웃음 울음 텍스트이모티콘 특수문자이모티콘'],
['구분선·꾸미기 줄','─────── ━━━━━━━ ═══════ ┈┈┈┈┈┈ ⋯⋯⋯⋯⋯ ·····♡····· ⋆⋅☆⋅⋆ ˗ˏˋ ★ ˎˊ˗ ✧･ﾟ: *✧･ﾟ:* ❀·°·❀ ୨୧┈┈┈୨୧ ▬▬▬▬▬ ︶︶︶︶ ⊱ ────── ⊰ •───────• 〰〰〰 ～～～～ ◦•●◉✿ ✿◉●•◦','구분선 선 꾸미기 줄 테두리 블로그 인스타'],
['손·가리킴','☜ ☞ ☝ ☟ ✌ ✋ ✊ ✍ ☚ ☛ ☆ 👉 👈 👆 👇 👍 👎 👏 🙏 🤞 ✌️ 🤙 👌','손 손가락 가리킴 엄지'],
['별자리·행성','♈ ♉ ♊ ♋ ♌ ♍ ♎ ♏ ♐ ♑ ♒ ♓ ☉ ☽ ☿ ♀ ♁ ♂ ♃ ♄ ♅ ♆ ⛢ ☄ ☀ ★ ✶','별자리 행성 양자리 황소자리 쌍둥이 게자리 사자 처녀 천칭 전갈 사수 염소 물병 물고기'],
['음악','♩ ♪ ♫ ♬ ♭ ♮ ♯ 𝄞 𝄢 𝄡 𝄪 𝄫 ♯ 🎵 🎶 🎼 🎤 🎧','음악 음표 악보 높은음자리표'],
['게임·카드','♔ ♕ ♖ ♗ ♘ ♙ ♚ ♛ ♜ ♝ ♞ ♟ ♠ ♡ ♢ ♣ ♤ ♥ ♦ ♧ ⚀ ⚁ ⚂ ⚃ ⚄ ⚅ 🂡 🃏','게임 체스 카드 트럼프 주사위'],
['한글 자모·옛한글','ㄱ ㄲ ㄳ ㄴ ㄵ ㄶ ㄷ ㄸ ㄹ ㄺ ㄻ ㅀ ㅁ ㅂ ㅃ ㅄ ㅅ ㅆ ㅇ ㅈ ㅉ ㅊ ㅋ ㅌ ㅍ ㅎ ㅏ ㅑ ㅓ ㅕ ㅗ ㅛ ㅜ ㅠ ㅡ ㅣ ㆁ ㆆ ㆍ ㅿ ㆅ ㆀ ㉠ ㉮ ㈀ ㈎ ㉿','한글 자음 모음 옛한글 아래아 반치음'],
['점자·기타','⠁ ⠃ ⠉ ⠙ ⠑ ⠋ ⠛ ⠓ ⠊ ⠚ ⠅ ⠇ ⠍ ⠝ ⠕ ⠏ ⠟ ⠗ ⠎ ⠞ ⠥ ⠧ ⠺ ⠭ ⠽ ⠵ ☯ ☮ ✡ ☪ ☸ ⚕ ⚛ ♻ ⚜ ☢ ☣ ⚠','점자 평화 기호 재활용 방사능'],
['공백 문자','ㅤ ⠀ 　   ​','공백 빈칸 투명 인스타 줄바꾸기 닉네임 공백'],
['날짜·시간·약속','㏘ ㏂ ㋀ ㋁ ㋂ ㋃ ㋄ ㋅ ㋆ ㋇ ㋈ ㋉ ㋊ ㋋ ㏠ ㏡ ㏢ ㏣ ㏤ ㏥ ㏦ ㏧ ㏨ ㏩ ㍘ ㍙ ㍚ ⌚ ⏰ ⏳ ⌛ ☎ ✆ ✉ 📅','날짜 월 일 시간 시계 전화 편지'],
"""

SUBS = [
    ("['한자 숫자·간지',", NEW_GROUPS + "['한자 숫자·간지',"),
    ("function render(){var q=$('#q').value.trim();var h='';S.forEach(function(g){if(q&&(g[0]+g[2]).indexOf(q)<0)return;h+='<h3>'+g[0]+'</h3>",
     "window.SC_S=S;function render(){var q=$('#q').value.trim();var h='';S.forEach(function(g,gi){if(q&&(g[0]+g[2]+g[1]).indexOf(q)<0)return;h+='<h3 id=\"scg-'+gi+'\">'+g[0]+'</h3>"),
    ('<div class="f" style="margin-top:12px"><label for="bag">모은 기호</label>',
     '<div id="scBar"><div class="f" style="margin-top:12px"><label for="bag">모은 기호 <span class="note" id="scBagN"></span></label>'),
    ('누르면 아래에도 모으기</label></div>', '누르면 아래에도 모으기</label></div></div>'),
]

HTML = r'''
<style>
#scBar{position:sticky;bottom:0;z-index:5;background:#fff;border-top:1px solid #e3e6f3;box-shadow:0 -6px 16px rgba(30,40,90,.06);padding:4px 0 8px;margin-top:8px}
#scBar .f{margin-top:6px!important}#scBar textarea{min-height:40px!important;height:40px}#scBar .btns{margin-top:6px}
#box h3,#scFontH{scroll-margin-top:72px}
@media(max-width:560px){#scBar label[for=bag]{font-size:12.5px}#scBar .btns .btn{padding:7px 12px;font-size:14px}#scBar .chk{font-size:12.5px;margin:0}#scBar .btns{flex-wrap:nowrap;gap:6px;align-items:center}
.sc-chips{flex-wrap:nowrap!important;overflow-x:auto;-webkit-overflow-scrolling:touch;padding-bottom:4px;scrollbar-width:thin}}
.sc-chips{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0 4px}
.sc-chips a{border:1px solid #d7dbf0;background:#f7f8ff;border-radius:999px;padding:4px 10px;font-size:13px;color:#3a3f7a;text-decoration:none;white-space:nowrap}
.sc-row{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin:6px 0}
.sc-row b{font-size:13.5px;font-weight:600;color:#2b2f55;margin-right:4px}
.sc-row button{font:inherit;font-size:20px;min-width:40px;min-height:40px;border:1px solid #e1e4f0;background:#fff;border-radius:9px;cursor:pointer}
.sc-info{background:#f4f5ff;border-radius:12px;padding:10px 12px;font-size:14px;display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:8px 0}
.sc-info .g{font-size:40px;min-width:56px;text-align:center;line-height:1}
.sc-info code{background:#fff;border:1px solid #e1e4f0;border-radius:5px;padding:1px 6px;font-size:13px;cursor:pointer}
.sc-info .fav{border:1px solid #d7dbf0;background:#fff;border-radius:8px;padding:4px 10px;cursor:pointer;font-size:13px}
.sc-h{font-size:16px;font-weight:600;margin:18px 0 8px;color:#2b2f55}
.sc-fonts{display:grid;gap:6px}
.sc-fonts button{display:flex;justify-content:space-between;gap:10px;align-items:center;text-align:left;border:1px solid #e3e6f3;background:#fff;border-radius:10px;padding:9px 12px;cursor:pointer;font:inherit;font-size:17px;color:#222;overflow:hidden}
.sc-fonts button small{font-size:12px;color:#889;white-space:nowrap}
.sc-fonts button span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sc-ws{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.sc-ws select,.sc-ws input{width:auto}
</style>
<div class="sc-chips" id="scChips" aria-label="분류 바로가기"></div>
<div class="sc-row" id="scRecent" hidden><b>최근 복사</b></div>
<div class="sc-row" id="scFav" hidden><b>즐겨찾기</b></div>
<div class="sc-info" id="scInfo" hidden></div>
'''

HTML2 = r'''
<div class="sc-h" id="scFontH">인스타 폰트 · 영어 글씨체 바꾸기 <span class="note" style="font-weight:400">— 영문·숫자만 바뀌어요, 누르면 복사</span></div>
<input id="scFontIn" value="Hello Honglife 2027" aria-label="바꿀 영어 문장" style="width:100%">
<div class="sc-fonts" id="scFonts" style="margin-top:8px"></div>
<div class="sc-h">인스타 줄바꾸기 <span class="note" style="font-weight:400">— 빈 줄이 사라지지 않게</span></div>
<textarea id="scNl" rows="4" style="width:100%" placeholder="인스타 본문이나 프로필 소개를 여기에 쓰세요.&#10;&#10;빈 줄도 그대로 남아요."></textarea>
<div class="btns"><button class="btn" type="button" id="scNlGo">줄바꿈 유지해서 복사</button><label class="chk"><input type="checkbox" id="scNlLead">줄 앞 띄어쓰기도 유지</label></div>
<div class="sc-h">공백 문자(투명 글자) 복사</div>
<div class="sc-ws"><select id="scWs" aria-label="공백 종류"><option value="ㅤ">한글 채움 문자 U+3164 (닉네임 공백)</option><option value="⠀">빈 점자 U+2800 (인스타 빈 줄)</option><option value="　">전각 공백 U+3000 (한글 한 칸 너비)</option><option value="&#160;">줄바꿈 없는 공백 U+00A0</option><option value="&#8203;">폭 없는 공백 U+200B</option></select><input id="scWsN" type="number" min="1" max="200" value="1" aria-label="개수" style="width:80px"><span class="note">개</span><button class="btn ghost sm" type="button" id="scWsGo">복사</button></div>
'''

JS = r'''<script>
(function(){var $=HL.$;if(!window.SC_S||!$('#box'))return;var S=window.SC_S;
/* 칩·최근·즐겨찾기·정보 패널을 검색칸 아래에 */
var top=document.createElement('div');top.innerHTML=document.getElementById('scTopTpl').innerHTML;var q=$('#q').closest('.f');q.parentNode.insertBefore(top,q.nextSibling);
var fontBox=document.createElement('div');fontBox.innerHTML=document.getElementById('scFontTpl').innerHTML;$('#scBar').parentNode.insertBefore(fontBox,$('#scBar'));
$('#scChips').innerHTML=S.map(function(g,i){var f=g[1].split(' ')[0];f=g[0]==='공백 문자'?'␣':([...f].length<=2?f:'');return'<a href="#scg-'+i+'">'+(f?f+' ':'')+g[0]+'</a>'}).join('')+'<a href="#scFontH">𝓐 인스타 폰트</a>';
$('#scChips').onclick=function(e){var a=e.target.closest('a');if(!a)return;e.preventDefault();if($('#q').value){$('#q').value='';$('#q').dispatchEvent(new Event('input'))}var t=document.querySelector(a.getAttribute('href'));if(t)t.scrollIntoView({behavior:'smooth',block:'start'})};
var R=HL.store.get('sc:recent',[]),F=HL.store.get('sc:fav',[]);
function row(id,L){var el=$('#'+id);el.hidden=!L.length;el.innerHTML='<b>'+(id==='scRecent'?'최근 복사':'즐겨찾기')+'</b>'+L.map(function(c){return'<button type="button" data-c="'+HL.esc(c)+'" title="'+HL.esc(c)+' 복사">'+HL.esc(c)+'</button>'}).join('')}
function rows(){row('scRecent',R);row('scFav',F)}
function cat(c){for(var i=0;i<S.length;i++)if((' '+S[i][1]+' ').indexOf(' '+c+' ')>=0)return S[i][0];return''}
var HJ={'괄호·문장부호':'ㄱ·ㄷ','수학':'ㄷ','하트·별':'ㅁ','도형·선':'ㅁ·ㅂ','단위':'ㄹ','원문자·숫자':'ㅇ·ㅈ','그리스·라틴':'ㅎ','화살표':'ㅁ'};
function info(c){var cp=[...c].map(function(x){return'U+'+x.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')}).join(' '),h=[...c].map(function(x){return'&#'+x.codePointAt(0)+';'}).join(''),k=cat(c),on=F.indexOf(c)>=0;
 $('#scInfo').hidden=false;$('#scInfo').innerHTML='<div class="g">'+HL.esc(c)+'</div><div>'+(k?'<b>'+k+'</b> · ':'')+'유니코드 <code data-cp="'+cp+'">'+cp+'</code> · HTML <code data-cp="'+HL.esc(h)+'">'+HL.esc(h)+'</code>'+(HJ[k]&&[...c].length===1?'<br><span class="note">윈도우 한글 키보드: 자음 '+HJ[k]+' 입력 후 [한자] 키에서도 찾을 수 있어요</span>':'')+'</div><button type="button" class="fav" data-f="'+HL.esc(c)+'">'+(on?'★ 즐겨찾기 해제':'☆ 즐겨찾기')+'</button>'}
function used(c){R=[c].concat(R.filter(function(x){return x!==c})).slice(0,16);HL.store.set('sc:recent',R);rows();info(c);bagN()}
$('#box').addEventListener('click',function(e){var b=e.target.closest('button');if(b)used(b.textContent)});
document.addEventListener('click',function(e){var b=e.target.closest('#scRecent button,#scFav button');if(b){var c=b.dataset.c;HL.copy(c,c+' 복사했어요');if($('#collect').checked)$('#bag').value+=c;used(c);return}
 var f=e.target.closest('[data-f]');if(f){var c2=f.dataset.f;F=F.indexOf(c2)>=0?F.filter(function(x){return x!==c2}):[c2].concat(F).slice(0,40);HL.store.set('sc:fav',F);rows();info(c2);return}
 var cd=e.target.closest('#scInfo code');if(cd)HL.copy(cd.dataset.cp,'코드를 복사했어요')});
function bagN(){var n=[...$('#bag').value].length;$('#scBagN').textContent=n?'('+n+'자)':''}
$('#bag').addEventListener('input',bagN);$('#clr').addEventListener('click',function(){setTimeout(bagN,0)});
/* 인스타 폰트 */
function mk(U,l,d){return function(ch){var c=ch.codePointAt(0);if(c>=65&&c<=90&&U!=null)return String.fromCodePoint(U+c-65);if(c>=97&&c<=122&&l!=null)return String.fromCodePoint(l+c-97);if(c>=48&&c<=57&&d!=null)return String.fromCodePoint(d+c-48);return ch}}
function mapS(a,b){var m={};[...a].forEach(function(x,i){m[x]=[...b][i]});return function(ch){return m[ch]||ch}}
var EX={'ℬ':'B','ℰ':'E','ℱ':'F','ℋ':'H','ℐ':'I','ℒ':'L','ℳ':'M','ℛ':'R','ℯ':'e','ℊ':'g','ℴ':'o'};
var scriptFix=function(f){var A={B:'ℬ',E:'ℰ',F:'ℱ',H:'ℋ',I:'ℐ',L:'ℒ',M:'ℳ',R:'ℛ',e:'ℯ',g:'ℊ',o:'ℴ'};return function(ch){return A[ch]||f(ch)}};
var frakFix=function(f){var A={C:'ℭ',H:'ℌ',I:'ℑ',R:'ℜ',Z:'ℨ'};return function(ch){return A[ch]||f(ch)}};
var dsFix=function(f){var A={C:'ℂ',H:'ℍ',N:'ℕ',P:'ℙ',Q:'ℚ',R:'ℝ',Z:'ℤ'};return function(ch){return A[ch]||f(ch)}};
var itFix=function(f){return function(ch){return ch==='h'?'ℎ':f(ch)}};
var low='abcdefghijklmnopqrstuvwxyz';
var FS=[['굵게',mk(0x1D400,0x1D41A,0x1D7CE)],['기울임',itFix(mk(0x1D434,0x1D44E,null))],['굵은 기울임',mk(0x1D468,0x1D482,null)],['필기체',scriptFix(mk(0x1D49C,0x1D4B6,null))],['굵은 필기체(영어 필기체)',mk(0x1D4D0,0x1D4EA,null)],['고딕(프락투어)',frakFix(mk(0x1D504,0x1D51E,null))],['굵은 고딕',mk(0x1D56C,0x1D586,null)],['겹선(칠판)',dsFix(mk(0x1D538,0x1D552,0x1D7D8))],['산세리프',mk(0x1D5A0,0x1D5BA,0x1D7E2)],['굵은 산세리프',mk(0x1D5D4,0x1D5EE,0x1D7EC)],['산세리프 기울임',mk(0x1D608,0x1D622,null)],['타자기(고정폭)',mk(0x1D670,0x1D68A,0x1D7F6)],
 ['동그라미',mk(0x24B6,0x24D0,null)],['검은 동그라미',mk(0x1F150,0x1F150,null)],['네모',mk(0x1F130,0x1F130,null)],['검은 네모',mk(0x1F170,0x1F170,null)],['전각(넓게)',mk(0xFF21,0xFF41,0xFF10)],
 ['작은 대문자',mapS(low,'ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡxʏᴢ')],['위첨자',mapS(low+'0123456789','ᵃᵇᶜᵈᵉᶠᵍʰⁱʲᵏˡᵐⁿᵒᵖᵠʳˢᵗᵘᵛʷˣʸᶻ⁰¹²³⁴⁵⁶⁷⁸⁹')],
 ['뒤집기',null],['취소선',function(ch){return ch===' '?ch:ch+'\u0336'}],['밑줄',function(ch){return ch===' '?ch:ch+'\u0332'}],['하트 사이',null],['반짝 장식',null]];
var FLIP=mapS('abcdefghijklmnopqrstuvwxyz','ɐqɔpǝɟƃɥᴉɾʞlɯuodbɹsʇnʌʍxʎz');
function conv(t,i){var f=FS[i];if(f[0]==='뒤집기')return[...t.toLowerCase()].map(FLIP).reverse().join('');if(f[0]==='하트 사이')return[...t].join('♡');if(f[0]==='반짝 장식')return'⋆｡˚ '+t+' ˚｡⋆';return[...t].map(f[1]).join('')}
function fonts(){var t=$('#scFontIn').value||'Hello';HL.store.set('sc:font',t);$('#scFonts').innerHTML=FS.map(function(f,i){return'<button type="button" data-i="'+i+'"><span>'+HL.esc(conv(t,i))+'</span><small>'+f[0]+'</small></button>'}).join('')}
var sv=HL.store.get('sc:font','');if(sv)$('#scFontIn').value=sv;$('#scFontIn').addEventListener('input',fonts);fonts();
$('#scFonts').onclick=function(e){var b=e.target.closest('button');if(!b)return;var t=conv($('#scFontIn').value,+b.dataset.i);HL.copy(t,FS[+b.dataset.i][0]+' 글씨를 복사했어요')};
/* 줄바꾸기 */
$('#scNlGo').onclick=function(){var v=$('#scNl').value.replace(/\r/g,'');if(!v.trim()){HL.toast('글을 먼저 써 주세요');return}var L=v.split('\n').map(function(l){if(!l.trim())return'\u2800';if($('#scNlLead').checked)l=l.replace(/^ +/,function(s){return'\u3000'.repeat(Math.ceil(s.length/2))});return l.replace(/\s+$/,'')});HL.copy(L.join('\n'),'빈 줄을 살려서 복사했어요. 인스타에 붙여 넣으세요')};
$('#scWsGo').onclick=function(){var n=Math.min(200,Math.max(1,+$('#scWsN').value||1));HL.copy($('#scWs').value.repeat(n),'공백 문자 '+n+'개를 복사했어요')};
rows();bagN();
})();
</script>'''

BODY = [
('특수문자 복사, 가장 빠른 방법',
 '<p>위쪽 분류 칩(하트·별, 화살표, 귀여운·감성, 텍스트 이모티콘, 공백 문자 등)을 누르면 그 묶음으로 바로 내려가고, 기호를 한 번 누르면 바로 복사돼요. 카톡·인스타·블로그·문서에서 붙여넣기(Ctrl+V, 휴대폰은 길게 눌러 붙여넣기)하면 끝이에요. 찾는 기호의 이름을 알면 검색칸에 ‘하트’, ‘체크’, ‘구름’처럼 넣으세요.</p>'
 '<p>여러 기호를 섞어 쓰고 싶으면 ‘누르면 아래에도 모으기’를 켠 채로 차례로 누르세요. 화면 아래에 붙어 있는 바구니에 모이고, ‘모은 기호 복사’로 한 번에 복사돼요. 한 번 복사한 기호는 ‘최근 복사’에 남고, 자주 쓰는 기호는 ☆ 즐겨찾기로 맨 위에 고정할 수 있어요. 누른 기호의 유니코드 번호와 HTML 코드도 함께 나와서, 웹 문서나 코딩에 넣을 때 바로 쓸 수 있어요.</p>'),
('하트 특수문자·별 특수문자 모음',
 '<p>가장 많이 찾는 하트 특수문자는 ♡(빈 하트)와 ♥(채운 하트)이고, ❤ ❥ ❣ 같은 장식 하트와 💕 💖 같은 이모지 하트도 많이 써요. 별 특수문자는 ☆ ★를 기본으로 ✦ ✧ ✩ ✪ ✯ ✰처럼 모양이 다른 별과 반짝임(✨ ⁺₊) 기호가 있어요. ♡와 ♥는 글자라서 주변 글씨 색을 따라가고, 💖 같은 이모지는 기기마다 정해진 색으로 보여요. 카톡 프로필이나 블로그 제목처럼 분위기를 맞추고 싶을 때는 이모지보다 글자형 하트·별이 깔끔해요.</p>'),
('화살표 특수문자와 체크 표시',
 '<p>화살표 특수문자는 → ← ↑ ↓ 기본형, ⇒ ⇔ 겹화살표, ➔ ➜ ➡ 굵은 화살표, ↩ ↪ 꺾인 화살표, ↻ ↺ 돌아가는 화살표로 나눠 두었어요. 문서에서 순서나 결과를 나타낼 때는 →나 ⇒, 버튼처럼 눈에 띄게 할 때는 ➜ ▶를 많이 써요. 체크는 ✓ ✔ ☑, 표시는 ✕ ✗ ※ ⚠처럼 분류해 두어서 할 일 목록이나 점검표를 만들 때 바로 쓸 수 있어요.</p>'),
('특수문자 이모티콘 · 카오모지(텍스트 이모티콘)',
 '<p>카오모지는 (｡•̀ᴗ-)✧, ʕ•ᴥ•ʔ, ¯\\_(ツ)_/¯처럼 여러 글자를 조합해 표정을 만든 텍스트 이모티콘이에요. 그림 이모지와 달리 모든 기기에서 거의 같은 모양으로 보이고, 카톡·댓글·닉네임 어디에나 붙여 넣을 수 있어요. ‘텍스트 이모티콘(카오모지)’ 분류에 웃음·부끄러움·화남·울음·응원 표정을 모아 두었어요. 일부 카오모지는 위·아래에 붙는 결합 문자(̀ ̵ 같은 것)를 써서, 글꼴에 따라 살짝 어긋나 보일 수 있어요.</p>'),
('귀여운 특수문자로 인스타·닉네임 꾸미기',
 '<p>요즘 인스타 프로필이나 게임 닉네임에는 ୨୧, ꒰ ꒱, ⋆｡˚, ₍ᐢ. ̫.ᐢ₎ 같은 귀여운 특수문자가 많이 쓰여요. ‘귀여운·감성’ 분류에서 리본·구름·반짝임 기호를 모아 바구니에 차례로 담으면 “୨୧ 오늘도 맑음 ⋆｡˚☁︎” 같은 한 줄을 금방 만들 수 있어요. 게시물 사이를 나누는 ‘구분선·꾸미기 줄’도 함께 쓰면 블로그 글이나 인스타 캡션이 한결 정돈돼 보여요.</p>'
 '<p>닉네임에 특수문자를 넣을 때는 게임·앱마다 허용하는 문자가 달라요. 붙여 넣은 뒤 저장이 되는지 먼저 확인하고, 특수문자 하나가 두 글자로 계산되는 곳도 있으니 글자 수 제한을 함께 확인하세요.</p>'),
('인스타 폰트 · 영어 필기체 글씨 만들기',
 '<p>인스타 프로필의 𝓗𝓮𝓵𝓵𝓸, 𝐁𝐨𝐥𝐝 같은 글씨는 폰트 파일이 아니라 알파벳과 닮은 유니코드 문자예요. ‘인스타 폰트 · 영어 글씨체 바꾸기’ 칸에 영어를 쓰면 굵게, 기울임, 필기체, 굵은 필기체, 고딕, 겹선, 동그라미, 네모, 작은 대문자, 위첨자, 뒤집기, 취소선, 밑줄 등 24가지 모양이 바로 나오고, 누르면 복사돼요. 영어 필기체가 필요하면 ‘필기체’나 ‘굵은 필기체’를 고르세요.</p>'
 '<p>한글은 이런 유니코드 글꼴이 따로 없어서 그대로 남아요. 또 화면 읽기 프로그램(시각장애인용 음성 안내)은 꾸민 글씨를 제대로 읽지 못하니, 이름 전체보다는 강조할 한두 단어에만 쓰는 것이 좋아요.</p>'),
('인스타 줄바꾸기 · 공백 문자',
 '<p>인스타그램 본문이나 프로필에 빈 줄을 넣으면 올린 뒤 빈 줄이 사라지는 경우가 많아요. ‘인스타 줄바꾸기’에 글을 쓰고 ‘줄바꿈 유지해서 복사’를 누르면 빈 줄에 눈에 안 보이는 빈 점자 문자(U+2800)를 넣어 줘서, 붙여 넣어도 줄 간격이 그대로 남아요. ‘줄 앞 띄어쓰기도 유지’를 켜면 들여쓰기도 전각 공백으로 바꿔 살려 둬요.</p>'
 '<p>공백 문자는 눈에는 안 보이지만 실제로는 글자예요. 한글 채움 문자(U+3164)는 닉네임 빈칸, 전각 공백(U+3000)은 한글 한 글자 너비 띄우기, 폭 없는 공백(U+200B)은 줄이 안 바뀌게 단어를 붙일 때 써요. 개수를 정해 한 번에 복사할 수 있지만, 일부 서비스는 공백만으로 된 닉네임이나 글을 막으니 약관을 확인하고 쓰세요.</p>'),
('특수기호가 네모(□)나 물음표로 보일 때',
 '<p>붙여 넣은 특수기호가 네모 칸, 물음표, 빈칸으로 보이면 그 기기나 앱에 그 글자를 그릴 글꼴이 없다는 뜻이에요. 특히 점자·옛한글·고대 문자·최신 이모지는 오래된 휴대폰이나 일부 PC 프로그램에서 안 보일 수 있어요. 내 화면에서는 잘 보여도 받는 사람 화면에서는 다르게 보일 수 있으니, 중요한 공지나 문서에는 ★ ♥ → ✓ ①처럼 오래전부터 쓰인 기본 특수기호를 쓰는 게 안전해요.</p>'
 '<p>한글(HWP)이나 워드에 붙여 넣었을 때 모양이 바뀌면 글꼴 때문이에요. 기호 부분만 ‘맑은 고딕’이나 ‘Segoe UI Symbol’로 바꾸면 대부분 제대로 보여요. 엑셀에서는 셀 글꼴을 바꾸거나, 수식 =UNICHAR(번호)로 같은 기호를 넣을 수 있어요(번호는 정보 칸의 U+ 뒤 16진수를 10진수로 바꾼 값이에요).</p>'),
('카톡·인스타·유튜브·블로그 특수문자 활용 팁',
 '<ul><li><b>카카오톡</b> — 프로필 이름과 상태 메시지에 ♡ ✿ ☁︎ 같은 기호를 한두 개 넣으면 깔끔해요. 단톡방 공지에는 ▶ ■ ※로 항목을 나누면 읽기 쉬워요.</li>'
 '<li><b>인스타그램</b> — 프로필 소개(150자)는 줄마다 ✦ ♡ ⌁ 같은 기호로 시작하고, 인스타 폰트는 이름이나 한 줄 강조에만 쓰세요. 빈 줄은 ‘인스타 줄바꾸기’로 살려 두세요.</li>'
 '<li><b>유튜브</b> — 영상 제목에는 【 】 ▶ ★ 정도만 쓰고, 설명란 목차는 ▸ 00:00 형식으로 적으면 보기 좋아요. 제목에 특수문자를 너무 많이 쓰면 검색에서 불리할 수 있어요.</li>'
 '<li><b>블로그</b> — 소제목 앞에 ◆ ■ ✔를 붙이고, 문단 사이에 ‘구분선·꾸미기 줄’을 넣으면 글이 정돈돼 보여요. 검색어에는 특수문자를 섞지 않는 것이 좋아요.</li>'
 '<li><b>문서·보고서</b> — ① ② ③ 원문자, ※ 참고, → 결과 표시, ㈜ 같은 기호는 공문서에서도 흔히 써요.</li></ul>'),
('키보드로 특수문자 넣는 법 (자음 + 한자 키)',
 '<p>윈도우 한글 키보드에서는 자음을 하나 입력하고 [한자] 키를 누르면 특수문자 목록이 나와요. 대표적으로 ㄱ은 문장부호, ㄴ은 괄호, ㄷ은 수학 기호, ㄹ은 단위, ㅁ은 도형·화살표·하트, ㅂ은 선 그리기, ㅇ은 원문자·괄호 한글, ㅈ은 숫자·로마 숫자, ㅎ은 그리스 문자예요. 맥에서는 Control + Command + Space로 문자 뷰어를 열 수 있고, 휴대폰은 키보드의 기호(!#1) 탭에서 기본 기호를 고를 수 있어요.</p>'
 '<p>이 방법은 기호 위치를 외워야 해서 자주 쓰는 몇 개가 아니라면 이 페이지에서 찾아 누르는 편이 훨씬 빨라요. 누른 기호의 정보 칸에 자음 + 한자 키로 찾을 수 있는 묶음도 함께 알려 줘요.</p>'),
]

FAQ = [
('특수문자를 누르면 바로 복사되나요?', '네, 한 번 누르면 바로 복사되고 ‘최근 복사’에 남아요. ‘누르면 아래에도 모으기’가 켜져 있으면 화면 아래 바구니에도 차례로 모여요.'),
('즐겨찾기는 어디에 저장돼요?', '이 기기 브라우저에 저장돼요. 기호를 누른 뒤 정보 칸의 ☆ 즐겨찾기를 누르면 검색칸 아래에 늘 보여요.'),
('인스타 폰트가 한글에도 되나요?', '아니요. 유니코드에 한글용 꾸민 글꼴이 없어서 영어 알파벳과 일부 숫자만 바뀌고 한글은 그대로 남아요.'),
('인스타 빈 줄이 자꾸 사라져요', '‘인스타 줄바꾸기’에 글을 넣고 ‘줄바꿈 유지해서 복사’를 눌러 붙여 넣으세요. 빈 줄에 보이지 않는 문자를 넣어 줄 간격이 유지돼요.'),
('공백 닉네임을 만들 수 있나요?', '한글 채움 문자(U+3164)를 복사해 넣으면 빈칸처럼 보여요. 다만 게임·서비스에 따라 막혀 있거나 규칙 위반이 될 수 있으니 확인하고 쓰세요.'),
('유니코드 번호는 어디에 써요?', '웹 문서나 프로그램에 기호를 코드로 넣을 때 써요. 정보 칸의 코드를 누르면 U+번호나 HTML 코드(&#번호;)가 복사돼요.'),
('카오모지가 깨져 보여요', '결합 문자를 쓰는 카오모지는 글꼴에 따라 모양이 조금 어긋날 수 있어요. 붙여 넣을 곳에서 한 번 확인하고, 깨지면 더 단순한 표정을 고르세요.'),
('특수기호와 특수문자는 같은 말인가요?', '거의 같은 뜻으로 써요. 키보드에 없는 ★ ♥ → ※ 같은 문자를 흔히 특수문자 또는 특수기호라고 불러요. 이 페이지는 이모지와 카오모지까지 함께 모았어요.'),
('휴대폰에서도 복사가 되나요?', '네, 기호를 한 번 누르면 바로 복사돼요. 복사가 안 되는 브라우저라면 바구니 칸의 글자를 길게 눌러 직접 복사하세요.'),
]

H2 = '특수문자 더 알아보기 — 하트·별·화살표·카오모지·인스타 폰트·줄바꾸기'

HTMLALL = ('<template id="scTopTpl">' + HTML + '</template><template id="scFontTpl">' + HTML2 + '</template>')

if __name__ == '__main__':
    print(boost('text/special-chars.html', tool_add=(HTMLALL, JS), body=BODY, faq=FAQ, h2=H2, subs=SUBS))
