#!/usr/bin/env python3
"""이모지 뜻 사전(/text/emoji-meaning.html) 보강 — 2027-01-02
경쟁 확인: 인싸티콘(텍스트 이모티콘 1,700개·조합 만들기), MyMoji(카오모지·꾸미기 텍스트·나만의 이모지 만들기·즐겨찾기),
 밤티(테마별 모음), coddy 귀여운 카오모지(얼굴마다 뜻), seoulstart 특수문자(한글 이모티콘·텍스트 이모티콘 탭).
+10%: 감정별 특수문자 이모티콘 330여 개(각 묶음마다 언제 쓰는지), 한글 이모티콘·이모지 조합·꾸미기 줄,
 이모티콘 만들기(팔·눈·입·볼·효과 조합), 최근·즐겨찾기, 검색, 이모지 페이지와 한 화면.
검색어(네이버 2027-01): 이모티콘 30,200 / 특수문자이모티콘 21,950 / 이모지 20,920 / 이모지뜻 5,870 / 귀여운이모티콘 4,000 /
 이모티콘모음 2,640 / 문자이모티콘 1,910 / 이모티콘복사 1,430 / 움직이는이모티콘 430."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

K = [
 ('기쁨·웃음', '반가울 때, 좋은 소식에 답할 때', '(≧▽≦)|(＾▽＾)|(*^▽^*)|ヽ(・∀・)ﾉ|(｡◕‿◕｡)|(◕‿◕)|(•‿•)|(^▽^)|٩(◕‿◕｡)۶|(ﾉ◕ヮ◕)ﾉ*:･ﾟ✧|(๑˃ᴗ˂)ﻭ|(✿◠‿◠)|＼(^o^)／|(≧∇≦)/|o(≧▽≦)o|(*≧ω≦)|(´▽`)|(＾ｖ＾)|ヾ(≧▽≦*)o|(^_^)|(^^)|^ㅡ^|(๑•̀ㅂ•́)و✧|(｡•̀ᴗ-)✧|٩(ˊᗜˋ*)و'),
 ('사랑·하트', '고마울 때, 애정 표현, 칭찬에 답할 때', '(♡˙︶˙♡)|(づ￣ ³￣)づ|(っ˘з(˘⌣˘ ) ♡|(*˘︶˘*).｡.:*♡|(´｡• ᵕ •｡`) ♡|(◍•ᴗ•◍)❤|(灬º‿º灬)♡|(๑♡⌓♡๑)|(*♡∀♡)|(ɔˆ ³(ˆ⌣ˆc)|♡＼(￣▽￣)／♡|(´ε｀ )♡|( ˘ ³˘)♥|(≧◡≦) ♡|♡´･ᴗ･`♡|( ˶ˆ꒳ˆ˵ )♡|(ෆ˙ᵕ˙ෆ) ♡|( ◜‿◝ )♡|(づ｡◕‿‿◕｡)づ ♡|( ˘͈ ᵕ ˘͈♡)'),
 ('슬픔·눈물', '아쉬울 때, 서운할 때, 감동받았을 때', '(╥﹏╥)|(ಥ﹏ಥ)|(T_T)|(ㅠ_ㅠ)|(;_;)|(´；ω；`)|(｡•́︿•̀｡)|(｡╯︵╰｡)|(っ˘̩╭╮˘̩)っ|(ノ_<。)|(｡ŏ﹏ŏ)|( ≧Д≦)|｡ﾟ･ (>﹏<) ･ﾟ｡|(ᗒᗣᗕ)՞|(இ﹏இ`｡)|(T▽T)|( ; ω ; )|( •̯́ ₃ •̯̀)|(⋟﹏⋞)|(ㅠㅠ)|ㅜㅜ|ㅠ.ㅠ|(´°̥̥̥ω°̥̥̥｀)'),
 ('화남·삐짐', '장난스럽게 삐졌을 때, 농담처럼 화낼 때', '(╬ಠ益ಠ)|(ノಠ益ಠ)ノ彡┻━┻|(╯°□°）╯︵ ┻━┻|(｀Д´)|(｀ε´)|(￣^￣)|(¬_¬)|(눈_눈)|(ー_ー゛)|ヽ(`Д´)ﾉ|(#｀皿´)|(╯‵□′)╯|(ꐦ°᷄д°᷅)|(`へ´)|(•ˋ _ ˊ•)|( ｰ̀εｰ́ )|(๑•̀ㅁ•́๑)✧|┬─┬ノ( º _ ºノ)|(-_-メ)|(ಠ_ಠ)|(ಠ‿ಠ)'),
 ('당황·놀람', '깜짝 놀랐을 때, 어이없을 때, 민망할 때', '(⊙_⊙)|(°ロ°)|Σ(°△°|||)|(ﾟДﾟ;)|(O_O)|(◎_◎;)|(・_・;)|(＠_＠)|(°o°)|(⊙﹏⊙)|∑(O_O;)|(;ﾟдﾟ)|(・□・;)|Σ(っ °Д °;)っ|╰(°ㅂ°)╯|(ㅇ_ㅇ)|(ㅇㅁㅇ)|ㄷㄷ|(ーー;)|(^_^;)|(๑°⌓°๑)|(ﾟ∀ﾟ)'),
 ('부끄·수줍', '칭찬받았을 때, 쑥스러울 때', '(〃▽〃)|(*/ω＼)|(⁄ ⁄•⁄ω⁄•⁄ ⁄)|(/ω＼)|(〃ω〃)|(*ﾉωﾉ)|(#^.^#)|(￣▽￣*)ゞ|(๑•́ ₃ •̀๑)|(,,>﹏<,,)|(*´꒳`*)|(⸝⸝⸝°_°⸝⸝⸝)|(//▽//)|(*μ_μ)|(〃ノωノ)|(⸝⸝ᵕᴗᵕ⸝⸝)|( ˶ˊᵕˋ˵ )|(ㅅ´ ˘ `)'),
 ('인사·손', '처음 인사, 헤어질 때, 확인했다는 뜻', '(^_^)/|(・ω・)ノ|ヾ(^-^)ノ|(｡･∀･)ﾉﾞ|(*・ω・)ﾉ|ヾ(＾∇＾)|(^_^)v|✌(◕‿-)✌|(•̀ᴗ•́)و|(ゝ∀･)|╰(*°▽°*)╯|(^o^)丿|(づ｡◕‿‿◕｡)づ|(｡･ω･)ﾉﾞ|( ´ ▽ ` )ﾉ|(っ◔◡◔)っ|( •̀ ω •́ )✧|(＾＾)ゞ|(*^▽^)/|(`・ω・´)ゞ|(｡•ᴗ•｡)ﾉ'),
 ('동물', '곰·고양이·강아지·토끼·새 얼굴', 'ʕ•ᴥ•ʔ|ʕ·ᴥ·ʔ|ʕ￫ᴥ￩ʔ|ʕ っ•ᴥ•ʔっ|ʕ ᵔᴥᵔ ʔ|(=^･ω･^=)|(=^･ｪ･^=)|ฅ^•ﻌ•^ฅ|(ฅ^･ω･^ ฅ)|≽^•⩊•^≼|▼・ᴥ・▼|U・ᴥ・U|(ᵔᴥᵔ)|∪･ω･∪|/(^ x ^)\\|(\\_/)|(•ㅅ•)|/) /)\n( •.• )\n/ > ♡|(*・ө・*)|( ･ө･)|＜(｀^´)＞|(・⊝・)|>°))))彡|(ᵔᴥᵔ)ゞ'),
 ('잠·피곤', '졸릴 때, 지쳤을 때, 잘 자라는 인사', '(－_－) zzZ|(￣o￣) zzZZ|(∪｡∪)｡｡｡zzZ|(_ _)。゜zｚＺ|(－ω－) zzZ|(´～｀)|( ˘ω˘ )ｽﾔｧ|(ᴗ˳ᴗ)|(ᴗ_ᴗ。)|(ーー゛)|_(:3 」∠)_|(×_×)|(✖╭╮✖)|(｡-ω-)zzz|(－.－)...zzz|(._.)|( ◡̀_◡́)ᕤ|(っ- ‸ – ς)'),
 ('응원·파이팅', '시험·면접 앞둔 친구에게, 힘내라는 말', '(ง •̀_•́)ง|ᕦ(ò_óˇ)ᕤ|٩(๑•̀ω•́๑)۶|(ﾉ>ω<)ﾉ|(๑•̀ㅂ•́)و✧|ᕙ(`▿´)ᕗ|☆*:.｡.o(≧▽≦)o.｡.:*☆|(•̀o•́)ง|(๑•̀ᴗ•́)૭|୧(๑•̀ᄇ•́)૭|٩( ᐛ )و|(ง°ل͜°)ง|ᕙ(⇀‸↼‶)ᕗ|＼(≧▽≦)／|٩(＾◡＾)۶|(ノ≧∀≦)ノ|٩(ˊᗜˋ*)و ♪|ファイト ٩(•̤̀ᵕ•̤́๑)'),
 ('신남·춤', '신날 때, 축하할 때, 금요일', '♪(´▽｀)|ヾ(⌐■_■)ノ♪|┏(･o･)┛♪┗ (･o･) ┓|(~˘▾˘)~|~(˘▾˘~)|ヽ(⌐■_■)ノ♪♬|(ﾉ´ヮ`)ﾉ*: ･ﾟ|٩(๑❛ᴗ❛๑)۶|♪～(´ε｀ )|ヘ(￣ω￣ヘ)|(〜￣▽￣)〜|〜(￣▽￣〜)|ƪ(˘⌣˘)ʃ|└(＾＾)┐|┌(＾＾)┘|\\(ﾟｰﾟ\\)|(/ﾟｰﾟ)/|(ﾉ≧∀≦)ﾉ|✧*｡٩(ˊᗜˋ*)و✧*｡|☆彡(ノ^ ^)ノ'),
 ('먹기·음식', '밥 먹자, 맛있다, 배고프다', '(っ˘ڡ˘ς)|( ˘▽˘)っ♨|(*´ч`*)|ヾ(´〇`)ﾉ♪|(๑´ڡ`๑)|(ღ˘ڡ˘ღ)|(*￣з￣)♨|(o˘◡˘o)🍰|( ˙꒳˙ )🍙|ψ(｀∇´)ψ|(人´∀`)🍩|₍₍ ◝(●˙꒳˙●)◜ ₎₎|(ᵔ⤙ᵔ)☕|( ・ω・)⊃🍪|( ˘ᵕ˘)🍜|ヽ(°〇°)ﾉ🍕|(*˘ᵕ˘*)☕'),
 ('한글 이모티콘', '자음·모음으로 만든 한국식 표정', 'ㅇㅅㅇ|ㅇㅂㅇ|ㅎㅅㅎ|ㅎㅂㅎ|ㅇㅁㅇ|ㅇ_ㅇ|ㅍ_ㅍ|ㅡ_ㅡ|ㅡㅡ|ㅠㅠ|ㅜㅜ|ㅠㅅㅠ|ㅠㅂㅠ|ㅎㅎ|ㅋㅋ|ㅋㅋㅋ|ㅎ_ㅎ|^ㅅ^|^ㅂ^|^ㅁ^|ㅇㅅㅇ)b|ㅇㅅㅇ)/|ㅇㅁㅇ!!|ㄱㅅ|ㅈㅅ|ㅊㅋ|ㅇㅋ|ㄱㄱ|ㄷㄷ|ㅂㅂ|ㅇㅈ'),
 ('이모지 조합', '카톡·인스타에서 많이 쓰는 이모지 묶음', '🥹🫶|✨🤍✨|🐰🥕|🐻🍯|🌷🌿|🍓🍰|☁️🌙⭐|💐🎀|🌸🌸🌸|🫧🫧|🍀✨|🎂🎉🥳|👉👈|🙏✨|💪🔥|🥺👉👈|🤍🤍🤍|🌈☀️|🍑💕|☕🍪|✈️🌏|📚✏️|🎄❄️⛄|🧸🎀'),
 ('꾸미기 줄', '프로필·공지·블로그 구분선', '˚₊‧꒰ა ☆ ໒꒱ ‧₊˚|⋆｡°✩|✧･ﾟ: *✧･ﾟ:*|─── ⋆⋅☆⋅⋆ ───|･ ｡ﾟ☆: *.☽ .* :☆ﾟ.|₊‧.°.⋆✮⋆.°.‧₊|꒰ ᐢ. .ᐢ ꒱|‿︵‿︵‿︵|⊹₊⋆|⋆.˚✮🎧✮˚.⋆|✿˚･ﾟ✧|˗ˋˏ ♡ ˎˊ˗|⌒⌒⌒|♪♫•*¨*•.¸¸♪|꒦꒷꒦꒷|─⊱✿⊰─|୨୧|⋆˙⟡|₊˚⊹♡|⟡ ◌ ⟡'),
]
OPEN = '(（ʕ<＜⊂'; CLOSE = ')）ʔ>＞⊃'
def bal(t):
    return sum(t.count(c) for c in OPEN) - sum(t.count(c) for c in CLOSE)
def smart(items):
    items = items.replace('/) /)\n( •.• )\n/ > ♡', '\x00')
    toks = [t for t in items.split(' ') if t]
    out = []
    i = 0
    while i < len(toks):
        t = toks[i]; i += 1
        while bal(t) > 0 and i < len(toks):
            t += ' ' + toks[i]; i += 1
        out.append(t)
    res = []
    for t in out:
        brk = any(c in t for c in OPEN + CLOSE)
        if res and not brk and len(t) <= 6 and t != '\x00' and not t[0] in 'ㄱㅇㅎㅋㅍㅡㅠㅜ^':
            res[-1] += ' ' + t      # 꼬리 장식(♡, zzZ 등)은 앞 얼굴에 붙임
        else:
            res.append(t)
    fin = []
    for t in res:
        if fin and not any(c in fin[-1] for c in OPEN + CLOSE) and fin[-1] != '\x00' and len(fin[-1]) <= 6 and t.startswith('('):
            fin[-1] += ' ' + t      # 앞 장식(｡ﾟ･ 등)
        else:
            fin.append(t)
    return ['/) /)\n( •.• )\n/ > ♡' if t == '\x00' else t for t in fin]
DATA = []
for name, use, items in K:
    if True:
        parts = [x.replace('\x01', '|||') for x in items.replace('|||)', '\x01)').split('|')]
    elif name in ('한글 이모티콘', '이모지 조합'):
        parts = items.split(' ')
    else:
        parts = smart(items)
    DATA.append([name, use, parts])

ARMS = [['',''],['(',')'],['ヽ(',')ﾉ'],['٩(',')۶'],['(ง ',')ง'],['ʕ','ʔ'],['(っ',')っ'],['⊂(',')⊃'],['＼(',')／'],['ᕦ(',')ᕤ'],['(づ',')づ'],['o(',')o']]
EYES = [['^','^'],['•','•'],['◕','◕'],['≧','≦'],['´','`'],['T','T'],['ಥ','ಥ'],['⊙','⊙'],['ᵔ','ᵔ'],['˃','˂'],['-','-'],['ㅇ','ㅇ'],['눈','눈'],['°','°'],['♡','♡'],['✧','✧']]
MOUTH = ['▽','ω','‿','ᴗ','ㅅ','ㅂ','ㅁ','_','o','Д','﹏','ε','ڡ','꒳','ᴥ','3']
CHEEK = [['',''],['*','*'],['〃','〃'],['๑','๑'],['灬','灬'],['｡','｡'],['⸝⸝','⸝⸝']]
FX = ['','✧','♡','☆','♪','💦','✨','zzZ','ﾉ彡┻━┻','~','!!','?']

HTML = r'''
<div class="km">
<style>
.km{margin-top:18px;border-top:1px dashed #dfe3ee;padding-top:12px}
.km-h{font-size:16px;font-weight:600;color:#2b2f55;margin:4px 0 8px}
.km-tabs{display:flex;gap:6px;overflow-x:auto;padding-bottom:4px;scrollbar-width:none;flex-wrap:nowrap}
.km-tabs::-webkit-scrollbar{display:none}
.km-tabs button{flex:0 0 auto;border:1px solid #d9ddf2;background:#fff;border-radius:999px;padding:5px 11px;font-size:13.5px;color:#4a4f7a;cursor:pointer;white-space:nowrap}
.km-tabs button.on{background:#eceeff;border-color:#b9bff0;color:#3b3fa8;font-weight:600}
.km-use{font-size:13px;color:#667;margin:8px 0 6px}
.km-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:6px}
.km-grid button{border:1px solid #e6e8f4;background:#fff;border-radius:10px;padding:10px 6px;font-size:15px;cursor:pointer;white-space:pre;overflow:hidden;text-overflow:ellipsis;color:#262a4a;line-height:1.35;position:relative}
.km-grid button:active{background:#f1f2ff}
.km-grid .st{position:absolute;right:4px;top:2px;font-size:11px;color:#c9cbe0}
.km-grid .st.on{color:#f0a;}
.km-q{width:100%;box-sizing:border-box;border:1px solid #d9ddf2;border-radius:10px;padding:8px 10px;font-size:15px;margin-bottom:8px}
.km-mk{margin-top:16px;background:#f7f8ff;border-radius:14px;padding:12px}
.km-mk .row{display:flex;gap:6px;align-items:center;margin:5px 0;overflow-x:auto;scrollbar-width:none}
.km-mk .row::-webkit-scrollbar{display:none}
.km-mk .row b{flex:0 0 34px;font-size:12.5px;font-weight:600;color:#555b8a}
.km-mk .row button{flex:0 0 auto;border:1px solid #dcdff3;background:#fff;border-radius:8px;padding:4px 8px;font-size:14px;cursor:pointer;white-space:nowrap}
.km-mk .row button.on{background:#e6e8ff;border-color:#9ea5ea}
.km-out{display:flex;gap:8px;align-items:center;margin-top:10px;flex-wrap:wrap}
.km-out output{flex:1 1 180px;font-size:24px;background:#fff;border-radius:10px;padding:10px 12px;border:1px solid #e1e4f5;text-align:center;min-width:0;overflow-x:auto;white-space:nowrap}
</style>
<div class="km-h">특수문자 이모티콘 <span class="note" style="font-weight:400">— 감정별 텍스트 이모티콘, 누르면 복사</span></div>
<input class="km-q" id="kmQ" type="search" placeholder="찾기: 웃음, 곰, 하트, ㅠㅠ, 파이팅…" aria-label="특수문자 이모티콘 찾기">
<div class="km-tabs" id="kmTabs"></div>
<p class="km-use" id="kmUse"></p>
<div class="km-grid" id="kmGrid"></div>
<div class="km-mk">
<div class="km-h" style="font-size:15px">이모티콘 만들기 <span class="note" style="font-weight:400">— 팔·눈·입·볼·효과를 골라 나만의 얼굴</span></div>
<div class="row" id="mkA"><b>팔</b></div><div class="row" id="mkE"><b>눈</b></div><div class="row" id="mkM"><b>입</b></div><div class="row" id="mkC"><b>볼</b></div><div class="row" id="mkF"><b>효과</b></div>
<div class="km-out"><output id="mkOut"></output><button type="button" class="btn sm" id="mkCp">복사</button><button type="button" class="btn sm ghost" id="mkRnd">무작위</button><button type="button" class="btn sm ghost" id="mkSv">★ 저장</button></div>
</div>
</div>
'''

JS = r'''<script>
(function(){var $=HL.$;var K=@K@,A=@A@,E=@E@,M=@M@,C=@C@,F=@F@;
function ld(k){try{return JSON.parse(localStorage.getItem(k)||'[]')}catch(e){return[]}}
function sv(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}
var fav=ld('km:fav'),rec=ld('km:rec'),tab=0;
function tabs(){var h='<button type="button" data-t="r">최근</button><button type="button" data-t="f">★ 즐겨찾기</button>';K.forEach(function(k,i){h+='<button type="button" data-t="'+i+'">'+k[0]+'</button>'});$('#kmTabs').innerHTML=h;mark()}
function mark(){[].forEach.call($('#kmTabs').children,function(b){b.classList.toggle('on',String(b.dataset.t)===String(tab))})}
function cell(s){var on=fav.indexOf(s)>=0;return'<button type="button" data-k="'+HL.esc(s)+'" title="'+HL.esc(s)+'">'+HL.esc(s)+'<span class="st'+(on?' on':'')+'" data-fv="1">★</span></button>'}
function draw(){var q=$('#kmQ').value.trim(),L=[],use='';
 if(q){K.forEach(function(k){var hit=k[0].indexOf(q)>=0||k[1].indexOf(q)>=0;k[2].forEach(function(s){if(hit||s.indexOf(q)>=0)L.push(s)})});use='‘'+q+'’ 검색 결과 '+L.length+'개'}
 else if(tab==='r'){L=rec;use=rec.length?'최근에 복사한 이모티콘이에요.':'아직 복사한 이모티콘이 없어요.'}
 else if(tab==='f'){L=fav;use=fav.length?'★를 눌러 모은 이모티콘이에요.':'이모티콘 오른쪽 위 ★를 누르면 여기에 모여요.'}
 else{L=K[tab][2];use=K[tab][1]+' · '+L.length+'개'}
 $('#kmUse').textContent=use;$('#kmGrid').innerHTML=L.map(cell).join('')}
$('#kmTabs').onclick=function(e){var b=e.target.closest('button');if(!b)return;tab=isNaN(+b.dataset.t)?b.dataset.t:+b.dataset.t;$('#kmQ').value='';mark();draw()};
$('#kmQ').addEventListener('input',draw);
function copy(s){HL.copy(s,s.split('\n')[0]+' 복사했어요');rec=[s].concat(rec.filter(function(x){return x!==s})).slice(0,30);sv('km:rec',rec)}
$('#kmGrid').onclick=function(e){var b=e.target.closest('[data-k]');if(!b)return;var s=b.dataset.k;
 if(e.target.dataset.fv){var i=fav.indexOf(s);if(i>=0)fav.splice(i,1);else fav.unshift(s);sv('km:fav',fav);draw();return}copy(s);if(tab==='r')draw()};
var st={a:0,e:0,m:0,c:0,f:0};
function row(id,arr,key,lab){var h='<b>'+lab+'</b>';arr.forEach(function(x,i){var t=Array.isArray(x)?(x[0]+'·'+x[1]):x;if(t==='·'||t==='')t='없음';h+='<button type="button" data-i="'+i+'">'+HL.esc(t)+'</button>'});$(id).innerHTML=h;
 $(id).onclick=function(e){var b=e.target.closest('[data-i]');if(!b)return;st[key]=+b.dataset.i;mk()}}
function face(){var a=A[st.a],e=E[st.e],m=M[st.m],c=C[st.c],f=F[st.f];return a[0]+c[0]+e[0]+m+e[1]+c[1]+a[1]+f}
function mk(){$('#mkOut').textContent=face();[['#mkA','a'],['#mkE','e'],['#mkM','m'],['#mkC','c'],['#mkF','f']].forEach(function(p){[].forEach.call($(p[0]).querySelectorAll('[data-i]'),function(b){b.classList.toggle('on',+b.dataset.i===st[p[1]])})})}
row('#mkA',A,'a','팔');row('#mkE',E,'e','눈');row('#mkM',M,'m','입');row('#mkC',C,'c','볼');row('#mkF',F,'f','효과');st.a=1;mk();
$('#mkCp').onclick=function(){copy(face())};
$('#mkRnd').onclick=function(){function r(n){return Math.floor(Math.random()*n)}st={a:r(A.length),e:r(E.length),m:r(M.length),c:r(C.length),f:r(F.length)};mk()};
$('#mkSv').onclick=function(){var s=face();if(fav.indexOf(s)<0){fav.unshift(s);sv('km:fav',fav)}HL.toast?HL.toast('즐겨찾기에 저장했어요'):0;if(tab==='f')draw()};
tabs();tab=0;mark();draw();
})();
</script>'''
for k, v in (('@K@', DATA), ('@A@', ARMS), ('@E@', EYES), ('@M@', MOUTH), ('@C@', CHEEK), ('@F@', FX)):
    JS = JS.replace(k, json.dumps(v, ensure_ascii=False).replace('</', '<\\/'))

BODY = [
('이모지와 특수문자 이모티콘, 무엇이 다를까',
 '<p><b>이모지</b>(😀❤️🐶)는 유니코드에 정해진 그림 문자예요. 휴대폰·PC가 각자 그림을 그려서 보여 주기 때문에 아이폰, 갤럭시, 윈도우에서 모양이 조금씩 달라요. 이 페이지 위쪽의 이모지 사전은 3,700개가 넘는 이모지의 이름·키워드·뜻을 한국어로 찾고 바로 복사할 수 있게 만든 것이에요.</p>'
 '<p><b>특수문자 이모티콘</b>((≧▽≦), ʕ•ᴥ•ʔ, ㅠㅠ)은 일반 글자와 특수문자를 조합해 얼굴을 만든 텍스트 이모티콘이에요. 일본에서는 카오모지(顔文字)라고 불러요. 그림이 아니라 글자라서 글자 색과 크기를 그대로 따라가고, 문자 메시지·게임 채팅·닉네임처럼 이모지가 안 되는 곳에서도 쓸 수 있어요. 카카오톡 이모티콘(유료 스티커)과는 달리 전부 무료로 복사해 쓸 수 있어요.</p>'),
('감정별 특수문자 이모티콘 고르는 법',
 '<p>특수문자 이모티콘은 크게 <b>눈</b>과 <b>입</b>, <b>팔</b>로 감정을 표현해요. 같은 웃음이라도 눈이 ≧ ≦처럼 찡그리면 크게 웃는 느낌, ◕ ◕처럼 동그라면 귀엽고 순한 느낌, ´ `처럼 내려가면 흐뭇한 느낌이에요. 입이 ω(오메가)면 고양이처럼 귀엽고, Д는 크게 벌린 입이라 놀람·화남에 많이 써요.</p>'
 '<ul><li><b>기쁨·웃음</b> — 좋은 소식에 답하거나 분위기를 밝게 할 때.</li><li><b>사랑·하트</b> — 고마움, 칭찬에 대한 답, 애정 표현.</li>'
 '<li><b>슬픔·눈물</b> — 장난스러운 아쉬움부터 감동까지. 진지하게 위로할 때는 이모티콘보다 말로 먼저 전하는 게 좋아요.</li>'
 '<li><b>화남·삐짐</b> — 친한 사이의 농담용. 상사·고객에게는 피하세요.</li><li><b>응원·파이팅</b> — 시험, 면접, 운동 전 친구에게.</li></ul>'),
('귀여운 이모티콘 — 동물·한글·이모지 조합',
 '<p>귀여운 이모티콘을 찾는다면 <b>동물</b> 묶음의 곰(ʕ•ᴥ•ʔ), 고양이(=^･ω･^=), 토끼(•ㅅ•) 얼굴과, 볼 표시(〃, ๑, ⸝⸝)가 들어간 얼굴을 먼저 보세요. 볼 표시는 발그레한 볼을 뜻해서 수줍고 귀여운 느낌을 줘요. 한국식으로는 ㅇㅅㅇ, ㅎㅅㅎ, ㅠㅅㅠ처럼 자음·모음으로 만든 <b>한글 이모티콘</b>이 가장 익숙하고, 인스타그램이나 카카오톡 프로필에는 🐰🥕, ✨🤍✨처럼 <b>이모지 조합</b>을 많이 써요.</p>'
 '<p>프로필·공지·블로그 글을 꾸밀 때는 ‘꾸미기 줄’ 묶음의 ˚₊‧꒰ა ☆ ໒꒱ ‧₊˚, ─── ⋆⋅☆⋅⋆ ───, ୨୧ 같은 구분선을 제목 위아래에 넣으면 깔끔해 보여요. 더 많은 하트·별·화살표 특수문자는 하트 특수문자 페이지에 따로 모아 두었어요.</p>'),
('이모티콘 만들기 — 나만의 얼굴 조합',
 '<p>마음에 딱 맞는 얼굴이 없으면 ‘이모티콘 만들기’에서 팔, 눈, 입, 볼, 효과를 하나씩 골라 조합하세요. 예를 들어 팔 ٩( )۶ + 눈 ◕ ◕ + 입 ‿ + 볼 ๑ + 효과 ✧를 고르면 ٩(๑◕‿◕๑)۶✧ 같은 응원 얼굴이 돼요. ‘무작위’를 누르면 새 조합을 만들어 주고, ‘★ 저장’을 누르면 즐겨찾기에 들어가서 다음에 바로 꺼내 쓸 수 있어요.</p>'
 '<p>눈은 좌우를 맞춰 고르는 게 기본이지만, 일부러 한쪽만 다른 문자를 쓰면 윙크(｡•̀ᴗ-)✧처럼 색다른 표정이 나와요. 만든 이모티콘을 복사할 때는 얼굴 전체가 한 줄로 들어가는지 메신저에서 한 번 확인하세요.</p>'),
('카톡·인스타·문자에서 쓰는 방법',
 '<ol><li>원하는 이모티콘을 누르면 복사돼요. ★ 표시는 즐겨찾기, ‘최근’ 탭에는 최근 복사한 30개가 남아요.</li>'
 '<li>카카오톡·인스타그램·문자 입력창을 길게 눌러 붙여넣기 하세요. PC에서는 Ctrl+V, 맥에서는 Command+V예요.</li>'
 '<li>여러 개를 한 번에 보내려면 위쪽 이모지 사전의 ‘모은 이모지’에 담아 한꺼번에 복사할 수 있어요.</li></ol>'
 '<p>일부 특수문자(ᴥ, ꒳, ᗜ 등)는 오래된 휴대폰이나 게임 채팅 글꼴에서 네모(□)로 보일 수 있어요. 받는 사람에게 네모로 보인다면 ( ^_^ ), ㅇㅅㅇ처럼 기본 문자로 만든 이모티콘을 쓰세요. 닉네임에 넣을 때는 글자 수 제한에 특수문자가 2~3자로 세어질 수 있어요.</p>'),
('이모지 뜻 자주 헷갈리는 것',
 '<table class="tbl"><thead><tr><th>이모지</th><th>흔한 오해</th><th>실제로 많이 쓰는 뜻</th></tr></thead><tbody>'
 '<tr><td>🙏</td><td>하이파이브</td><td>부탁해요, 감사해요(두 손 모음)</td></tr><tr><td>🥹</td><td>슬픔</td><td>감동해서 눈물이 그렁그렁</td></tr>'
 '<tr><td>😅</td><td>기쁨</td><td>민망함, 식은땀 나는 웃음</td></tr><tr><td>🙃</td><td>물구나무</td><td>어이없음, 반어적 웃음</td></tr>'
 '<tr><td>💀</td><td>죽음·무서움</td><td>너무 웃겨서 죽겠다(젊은 층)</td></tr><tr><td>😤</td><td>화남</td><td>의기양양, 해냈다는 콧김</td></tr>'
 '<tr><td>🫠</td><td>녹는 아이스크림</td><td>민망해서 녹아내림, 더위</td></tr><tr><td>👉👈</td><td>가리키기</td><td>쭈뼛쭈뼛, 부탁하기 전 망설임</td></tr></tbody></table>'
 '<p>이모지의 뜻은 나이·나라·커뮤니티마다 다르게 쓰이기도 해요. 처음 대화하는 사람이나 업무 메시지에는 👍, 🙏, 😊처럼 뜻이 분명한 이모지를 쓰는 게 안전해요. 위의 이모지 사전에서 ‘뜻·쓰임 설명이 있는 이모지만 보기’를 켜면 쓰임 설명이 붙은 이모지만 모아 볼 수 있어요.</p>'),
('상황별 이모티콘 모음 — 바로 쓰는 추천',
 '<table class="tbl"><thead><tr><th>상황</th><th>이모티콘</th><th>이모지</th></tr></thead><tbody>'
 '<tr><td>고마워요</td><td>(´｡• ᵕ •｡`) ♡</td><td>🙏🥹</td></tr><tr><td>축하해요</td><td>☆*:.｡.o(≧▽≦)o.｡.:*☆</td><td>🎉🥳🎂</td></tr>'
 '<tr><td>힘내요</td><td>(ง •̀_•́)ง</td><td>💪🔥</td></tr><tr><td>미안해요</td><td>(｡•́︿•̀｡)</td><td>🥺🙏</td></tr>'
 '<tr><td>잘 자요</td><td>(－ω－) zzZ</td><td>🌙⭐</td></tr><tr><td>배고파요</td><td>(っ˘ڡ˘ς)</td><td>🍜🤤</td></tr>'
 '<tr><td>깜짝이야</td><td>Σ(っ °Д °;)っ</td><td>😳😱</td></tr><tr><td>좋아요</td><td>(๑˃ᴗ˂)ﻭ</td><td>👍✨</td></tr></tbody></table>'
 '<p>같은 말이라도 이모티콘 하나로 말투가 부드러워져요. 특히 짧은 답장(“네”, “알겠어요”) 뒤에 (^_^)나 😊를 붙이면 딱딱한 느낌이 줄어요. 반대로 사과나 진지한 부탁에는 이모티콘을 너무 많이 붙이지 않는 게 좋아요. 움직이는 이모티콘이 필요하다면 하트 특수문자 페이지의 움직이는 하트 GIF를 써 보세요.</p>'),
]

FAQ = [
('특수문자 이모티콘은 어디서 복사해요?', '이 페이지의 ‘특수문자 이모티콘’에서 감정 묶음을 고르고 이모티콘을 누르면 바로 복사돼요. 검색창에 웃음, 곰, 하트처럼 입력해도 찾을 수 있어요.'),
('귀여운 이모티콘 추천해 주세요', '동물(ʕ•ᴥ•ʔ, (=^･ω･^=)), 부끄·수줍((⁄ ⁄•⁄ω⁄•⁄ ⁄)), 한글(ㅇㅅㅇ) 묶음이 가장 많이 쓰이는 귀여운 이모티콘이에요.'),
('이모티콘을 직접 만들 수 있나요?', '‘이모티콘 만들기’에서 팔·눈·입·볼·효과를 골라 조합하면 돼요. 무작위 버튼과 즐겨찾기 저장도 있어요.'),
('카카오톡 유료 이모티콘도 있나요?', '카카오톡 이모티콘은 카카오 이모티콘샵에서 사는 그림 스티커라 여기서는 복사할 수 없어요. 대신 무료로 쓸 수 있는 특수문자 이모티콘과 이모지를 모아 두었어요.'),
('이모티콘이 네모로 보여요', '받는 기기의 글꼴이 그 문자를 지원하지 않아서예요. ^_^, ㅠㅠ처럼 기본 문자로 만든 이모티콘을 쓰면 어디서나 잘 보여요.'),
]

H2 = '이모티콘 더 알아보기 — 특수문자 이모티콘·귀여운 이모티콘·이모지 뜻'

if __name__ == '__main__':
    print(boost('text/emoji-meaning.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2))
