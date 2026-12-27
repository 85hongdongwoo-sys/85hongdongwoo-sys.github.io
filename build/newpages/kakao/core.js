function HLKK(){
'use strict';
/* 카톡 대화 분석 — 파서·통계 (브라우저·Web Worker·node 공통). 밖으로 아무것도 보내지 않음. */
var H6=6*3600000, M30=30*60000, DAY=86400000;
var MON={jan:1,feb:2,mar:3,apr:4,may:5,jun:6,jul:7,aug:8,sep:9,sept:9,oct:10,nov:11,dec:12,january:1,february:2,march:3,april:4,june:6,july:7,august:8,september:9,october:10,november:11,december:12};
function mon(s){return MON[String(s).toLowerCase().replace('.','')]||0}
function H24(ap,h){h=+h;if(!ap)return h;ap=String(ap).toUpperCase();var pm=(ap==='오후'||ap==='PM');if(pm&&h<12)h+=12;if(!pm&&h===12)h=0;return h}
function mk(y,m,d,h,mi,s){var t=new Date(+y,+m-1,+d,+h,+mi,+(s||0)).getTime();return isNaN(t)?null:t}
var SEP='\\s*(?:,|:)\\s?';
// 메시지 줄 맨 앞 '날짜 시각' 패턴들 [이름, 정규식, 변환함수]
var STAMPS=[
 ['kr',new RegExp('^(\\d{4})년\\s*(\\d{1,2})월\\s*(\\d{1,2})일\\s*(?:[월화수목금토일]요일\\s*)?(오전|오후)?\\s*(\\d{1,2}):(\\d{2})(?::(\\d{2}))?'+SEP),function(m){return mk(m[1],m[2],m[3],H24(m[4],m[5]),m[6],m[7])}],
 ['dot',new RegExp('^(\\d{4})\\.\\s*(\\d{1,2})\\.\\s*(\\d{1,2})\\.?\\s*(오전|오후|AM|PM|am|pm)?\\s*(\\d{1,2}):(\\d{2})(?::(\\d{2}))?\\s*(AM|PM|am|pm)?'+SEP),function(m){return mk(m[1],m[2],m[3],H24(m[4]||m[8],m[5]),m[6],m[7])}],
 ['dash',new RegExp('^(\\d{4})-(\\d{1,2})-(\\d{1,2})[ T](\\d{1,2}):(\\d{2})(?::(\\d{2}))?\\s*(AM|PM|am|pm)?'+SEP),function(m){return mk(m[1],m[2],m[3],H24(m[7],m[4]),m[5],m[6])}],
 ['en',new RegExp('^(?:[A-Za-z]+,\\s*)?([A-Za-z]{3,9})\\.?\\s+(\\d{1,2}),\\s*(\\d{4})(?:,|\\s+at)?\\s+(\\d{1,2}):(\\d{2})(?::(\\d{2}))?\\s*(AM|PM|am|pm)?'+SEP),function(m){var mo=mon(m[1]);return mo?mk(m[3],mo,m[2],H24(m[7],m[4]),m[5],m[6]):null}],
 ['en',new RegExp('^(\\d{1,2})\\s+([A-Za-z]{3,9})\\.?,?\\s+(\\d{4})(?:,|\\s+at)?\\s+(\\d{1,2}):(\\d{2})(?::(\\d{2}))?\\s*(AM|PM|am|pm)?'+SEP),function(m){var mo=mon(m[2]);return mo?mk(m[3],mo,m[1],H24(m[7],m[4]),m[5],m[6]):null}]
];
// 날짜만 있는 줄 (PC 구분선, 휴대폰 날짜 줄)
var DATES=[
 [/^-{2,}\s*(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일.*?-{2,}\s*$/,function(m){return[+m[1],+m[2],+m[3]]}],
 [/^-{2,}\s*(?:[A-Za-z]+,\s*)?([A-Za-z]{3,9})\.?\s+(\d{1,2}),\s*(\d{4})\s*-{2,}\s*$/,function(m){return[+m[3],mon(m[1]),+m[2]]}],
 [/^-{2,}\s*(?:[A-Za-z]+,\s*)?(\d{1,2})\s+([A-Za-z]{3,9})\.?,?\s+(\d{4})\s*-{2,}\s*$/,function(m){return[+m[3],mon(m[2]),+m[1]]}],
 [/^-{2,}\s*(\d{4})[.\-\/]\s*(\d{1,2})[.\-\/]\s*(\d{1,2})\.?.*?-{2,}\s*$/,function(m){return[+m[1],+m[2],+m[3]]}],
 [/^(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일\s*(?:[월화수목금토일]요일)?\s*(?:(?:오전|오후)\s*\d{1,2}:\d{2})?\s*$/,function(m){return[+m[1],+m[2],+m[3]]}],
 [/^(?:[A-Za-z]+,\s*)?([A-Za-z]{3,9})\s+(\d{1,2}),\s*(\d{4})\s*$/,function(m){return mon(m[1])?[+m[3],mon(m[1]),+m[2]]:null}],
 [/^(\d{4})\.\s*(\d{1,2})\.\s*(\d{1,2})\.?\s*(?:[월화수목금토일]요일)?\s*$/,function(m){return[+m[1],+m[2],+m[3]]}]
];
var PCMSG=/^\[([^\]]+)\]\s*\[(오전|오후|AM|PM|am|pm)?\s*(\d{1,2}):(\d{2})\s*(AM|PM|am|pm)?\]\s?([\s\S]*)$/;
var HEAD=/님과 카카오톡 대화|카카오톡 대화$|^저장한 날짜|^Date Saved|^KakaoTalk Chats? with|^Talk_|^Saved on|^카카오톡 대화 내용/;

// 시스템(입장·퇴장 등) 줄 분류 → {e:'join'|'leave'|'kick'|'invite'|'etc', names:[]}
function sys(x){
 var m, s=x.trim();
 if(m=s.match(/^(.+?)님이 (.+?)님?을 초대(?:했습니다|하였습니다)/)){return{e:'invite',by:m[1],names:m[2].split(/님,\s*|님과\s*|,\s*|와\s+|과\s+/).map(function(v){return v.replace(/님$/,'').trim()}).filter(Boolean)}}
 if(m=s.match(/^(.+?)님이 (?:들어왔습니다|입장했습니다|들어왔어요|입장하셨습니다)/))return{e:'join',names:[m[1]]};
 if(m=s.match(/^(.+?)님이 (?:나갔습니다|퇴장했습니다|나갔어요|퇴장하셨습니다)/))return{e:'leave',names:[m[1]]};
 if(m=s.match(/^(.+?)님을 내보냈습니다/)||s.match(/^(?:방장이|운영자가) (.+?)님을 내보냈/))return{e:'kick',names:[m[1]]};
 if(m=s.match(/^(.+?) invited (.+?)(?: to the chatroom)?\.?$/i))return{e:'invite',by:m[1],names:m[2].split(/,\s*|\s+and\s+/).filter(Boolean)};
 if(m=s.match(/^(.+?) (?:joined|entered) (?:this|the) chat ?room\.?$/i))return{e:'join',names:[m[1]]};
 if(m=s.match(/^(.+?) left (?:this|the) chat ?room\.?$/i))return{e:'leave',names:[m[1]]};
 if(m=s.match(/^(.+?) (?:was|has been) (?:removed|kicked)/i))return{e:'kick',names:[m[1]]};
 if(/채팅방 관리자|방장|가려졌습니다|메시지를 가렸습니다|공지|투표|일정|삭제되었습니다|operator|admin/i.test(s))return{e:'etc',names:[]};
 return null;
}
// 메시지 종류: 0글 1사진 2동영상 3이모티콘 4음성 5파일 6삭제 7통화 8샵검색 9링크(글로도 셈)
function kind(x){
 var s=x.trim(), m;
 if(m=s.match(/^사진\s*(\d+)장$/))return[1,+m[1]];
 if(/^(사진|Photo|Image|이미지)$/i.test(s))return[1,1];
 if(m=s.match(/^(\d+)\s*(?:photos|images)$/i))return[1,+m[1]];
 if(/^(동영상|Video)$/i.test(s))return[2,1];
 if(/^(이모티콘|Emoticons?|Sticker|스티커)$/i.test(s))return[3,1];
 if(/^(음성메시지|음성 메시지|Voice ?message)$/i.test(s))return[4,1];
 if(/^(파일|File)\s*[:：]/i.test(s))return[5,1];
 if(/^(삭제된 메시지입니다\.?|메시지가 삭제되었습니다\.?|This message (?:was|has been) deleted\.?|Deleted message\.?)$/i.test(s))return[6,1];
 if(/^(보이스톡|페이스톡|Voice ?Talk|Face ?Talk|그룹콜|라이브톡)/i.test(s))return[7,1];
 if(/^(샵검색|#검색)\s*[:：]?/.test(s))return[8,1];
 if(/https?:\/\/|www\.[a-z0-9-]+\./i.test(s))return[9,1];
 return[0,0];
}

/* ── 파싱: 여러 파일 텍스트 → DB ── */
function newDB(){return{f:[],t:[],s:[],k:[],n:[],x:[],names:[],idx:{},ev:[],info:{lines:0,msgs:0,cont:0,sys:0,bad:0,head:0,fmt:{}}}}
function who(D,n){n=n.trim();var i=D.idx[n];if(i===undefined){i=D.idx[n]=D.names.length;D.names.push(n)}return i}
function push(D,t,name,x,f){var k=kind(x);D.t.push(t);D.f.push(D.cf|0);D.s.push(who(D,name));D.k.push(k[0]);D.n.push(k[1]);D.x.push(x);D.info.msgs++;D.info.fmt[f]=(D.info.fmt[f]||0)+1}
function ev(D,t,o){o.t=t;D.ev.push(o);D.info.sys++}
function parseCSV(D,text){
 // 맥 카카오톡: Date,User,Message
 var rows=[],row=[],f='',q=false,i=0,c;
 for(;i<text.length;i++){c=text[i];
  if(q){if(c==='"'){if(text[i+1]==='"'){f+='"';i++}else q=false}else f+=c}
  else if(c==='"')q=true;else if(c===','){row.push(f);f=''}else if(c==='\n'||c==='\r'){if(c==='\r'&&text[i+1]==='\n')i++;row.push(f);rows.push(row);row=[];f=''}else f+=c}
 if(f||row.length){row.push(f);rows.push(row)}
 var h=(rows[0]||[]).map(function(v){return v.trim().toLowerCase()}), di=h.indexOf('date'), ui=h.indexOf('user'), mi=h.indexOf('message');
 if(di<0){di=0;ui=1;mi=2}
 for(var r=1;r<rows.length;r++){var R=rows[r];D.info.lines++;if(R.length<2){D.info.bad++;continue}
  var m=String(R[di]).trim().match(/^(\d{4})[-.\/]\s*(\d{1,2})[-.\/]\s*(\d{1,2})\.?\s*(오전|오후|AM|PM)?\s*(\d{1,2}):(\d{2})(?::(\d{2}))?\s*(AM|PM)?/i);
  if(!m){D.info.bad++;continue}
  var t=mk(m[1],m[2],m[3],H24(m[4]||m[8],m[5]),m[6],m[7]);if(t===null){D.info.bad++;continue}
  var u=String(R[ui]||'').trim(), x=String(R[mi]==null?'':R[mi]);
  if(!u){var so=sys(x);if(so){ev(D,t,so)}else D.info.sys++;continue}
  push(D,t,u,x,'mac')}
}
function parseText(D,text,prog){
 text=String(text).replace(/^\uFEFF/,'');
 if(/^\s*"?Date"?,\s*"?User"?,\s*"?Message"?/i.test(text.slice(0,200))){parseCSV(D,text);return}
 var lines=text.split(/\r\n|\n|\r/), cur=null, curT=null, last=-1, n=lines.length;
 for(var i=0;i<n;i++){
  var ln=lines[i];
  if(prog&&(i&16383)===0)prog(i,n);
  if(!ln||!ln.trim()){if(last>=0&&i+1<n&&lines[i+1]&&!looksStamp(lines[i+1])){/*빈 줄도 여러 줄 메시지 안일 수 있음*/D.x[last]+='\n'}continue}
  D.info.lines++;
  var m=null,j,hit=false;
  // 1) 날짜 시각이 맨 앞에 붙은 줄 (휴대폰)
  for(j=0;j<STAMPS.length;j++){m=ln.match(STAMPS[j][1]);if(m){var t=STAMPS[j][2](m);if(t===null){m=null;continue}
    var rest=ln.slice(m[0].length), p=rest.indexOf(' : ');
    if(p>0&&p<80){push(D,t,rest.slice(0,p),rest.slice(p+3),STAMPS[j][0]);last=D.t.length-1}
    else{var so=sys(rest);if(so)ev(D,t,so);else if(/ :$/.test(rest)){push(D,t,rest.slice(0,-2),'',STAMPS[j][0]);last=D.t.length-1}else{D.info.sys++}last=(so||!/ :$/.test(rest))?-1:last}
    curT=t;hit=true;break}}
  if(hit)continue;
  // 2) 날짜만 있는 줄
  for(j=0;j<DATES.length;j++){m=ln.match(DATES[j][0]);if(m){var d=DATES[j][1](m);if(d&&d[1]){cur=d;hit=true}break}}
  if(hit){last=-1;continue}
  // 3) PC: [이름] [오후 3:24] 내용
  if(cur&&(m=ln.match(PCMSG))){var t2=mk(cur[0],cur[1],cur[2],H24(m[2]||m[5],m[3]),m[4]);if(t2!==null){push(D,t2,m[1],m[6],/[A-Za-z]/.test((m[2]||'')+(m[5]||''))?'pc-en':'pc');last=D.t.length-1;curT=t2;continue}}
  // 4) PC 시스템 줄
  if(cur){var so2=sys(ln);if(so2){ev(D,curT||mk(cur[0],cur[1],cur[2],0,0),so2);last=-1;continue}}
  // 5) 머리말
  if(D.t.length===0&&last<0&&(HEAD.test(ln)||i<4)){D.info.head++;continue}
  // 6) 여러 줄 메시지의 다음 줄
  if(last>=0){D.x[last]+='\n'+ln;D.info.cont++;continue}
  var so3=sys(ln);if(so3){ev(D,curT,so3);continue}
  D.info.bad++;
 }
}
function looksStamp(l){for(var j=0;j<STAMPS.length;j++)if(STAMPS[j][1].test(l))return true;if(PCMSG.test(l))return true;for(j=0;j<DATES.length;j++)if(DATES[j][0].test(l))return true;return false}
function finish(D){
 // 여러 파일 합치기: 시간순 정렬 + 완전히 같은 메시지(겹친 파일) 지우기
 var N=D.t.length, o=new Array(N);for(var i=0;i<N;i++)o[i]=i;
 o.sort(function(a,b){return D.t[a]-D.t[b]||a-b});
 var E={t:[],s:[],k:[],n:[],x:[]}, seen={}, allow={}, dup=0, a, key;
 // 겹쳐 내보낸 파일: 같은 시각·사람·내용은 '한 파일 안에서 나온 최대 개수'까지만 남김 (같은 말 연달아 친 건 살림)
 if(D.files>1){var per={};for(i=0;i<N;i++){key=D.t[i]+'\u0001'+D.s[i]+'\u0001'+D.x[i];var fk=key+'\u0002'+D.f[i];per[fk]=(per[fk]||0)+1;if(!allow[key]||per[fk]>allow[key])allow[key]=per[fk]}}
 for(i=0;i<N;i++){a=o[i];key=D.t[a]+'\u0001'+D.s[a]+'\u0001'+D.x[a];
  if(D.files>1){seen[key]=(seen[key]||0)+1;if(seen[key]>allow[key]){dup++;continue}}
  E.t.push(D.t[a]);E.s.push(D.s[a]);E.k.push(D.k[a]);E.n.push(D.n[a]);E.x.push(D.x[a].replace(/\n+$/,''))}
 D.t=E.t;D.s=E.s;D.k=E.k;D.n=E.n;D.x=E.x;D.info.dup=dup;D.info.msgs=D.t.length;
 D.ev=D.ev.filter(function(e){return e.t!=null}).sort(function(a,b){return a.t-b.t});
 var f=D.info.fmt, best='', bv=-1;for(var k in f)if(f[k]>bv){bv=f[k];best=k}
 D.info.format={kr:'안드로이드 (한국어)',dot:'아이폰 (한국어)',dash:'24시간 형식',en:'영어 설정',pc:'PC 카카오톡 (윈도우)','pc-en':'PC 카카오톡 (영어)',mac:'맥 카카오톡 (CSV)'}[best]||'알 수 없음';
 var cnt=new Array(D.names.length).fill(0);for(i=0;i<D.s.length;i++)cnt[D.s[i]]++;
 D.cnt=cnt;
 return D;
}
function parseAll(texts,prog){var D=newDB();D.files=texts.length;for(var i=0;i<texts.length;i++){D.cf=i;parseText(D,texts[i],prog&&(function(fi){return function(a,b){prog(a,b,fi)}})(i))}return finish(D)}

/* ── 말 ── */
var STOP={};('ㅋㅋ ㅎㅎ ㅠㅠ ㅜㅜ 그래 근데 그리고 그럼 그거 이거 저거 진짜 그냥 너무 우리 아니 그게 그런 해서 하고 있는 없는 이제 인데 한테 에서 까지 부터 사진 이모티콘 동영상 삭제된 메시지입니다 네네 그러 하는 했어 했는데 하면 해요 했어요 있어 있어요 없어 없어요 그건 이건 저건 뭐야 뭐지 근데요 아니야 아냐 응응 ㅇㅇ ㅇㅋ 그치 맞아 같아 같은 이렇게 저렇게 그렇게 많이 조금 좀더 정말 완전 약간 그래서 그러면 그러니까 근까 그니까 아까 지금 오늘 내일 어제 하나 요즘 나도 너도 나는 너는 내가 니가 네가 제가 저는 저도 다들 혹시 일단 먼저 이제 계속 다시 the and you that this for are with have but not was what just like can http https www com co kr').split(' ').forEach(function(w){STOP[w]=1});
var JOSA=/(으로|에서|에게|한테|까지|부터|이랑|이나|이라|이고|이에요|예요|입니다|이야|은|는|이|가|을|를|에|의|도|로|와|과|랑|만|요)$/;
var SWEAR=/(씨발|시발|씨바|시바|ㅅㅂ|ㅆㅂ|ㅅ1ㅂ|병신|ㅂㅅ|븅신|개새끼|개새|새끼|존나|졸라|ㅈㄴ|좆|지랄|ㅈㄹ|미친놈|미친년|닥쳐|꺼져|fuck|shit|bitch)/gi;
var LOVE=/(사랑해|사랑행|보고\s?싶|좋아해|자기야|자기|애기야|여보|베이비|baby|허니|귀여워|귀엽|이뻐|예뻐|잘자|굿밤|♥|❤|💕|😘|🥰|😍)/g;
var EMO=null;try{EMO=new RegExp('\\p{Extended_Pictographic}(?:\\uFE0F|\\u200D\\p{Extended_Pictographic})*','gu')}catch(e){EMO=/[\u2600-\u27BF]|[\uD83C-\uD83E][\uDC00-\uDFFF]/g}
var MINI=/\((하트|웃음|최고|굿|윙크|감동|사랑|부끄|씨익|눈물|우와|헉|짱|축하|선물|박수|좋아|브이|꺄|흑흑|화남|짜증|놀람|잘자|안녕|감사|미안|최고|으쓱|덜덜|하하|크크|별|불|음표|ok|OK)\)/g;
function toks(x){var a=x.replace(/https?:\/\/\S+/g,' ').toLowerCase().match(/[0-9]*[가-힣]{2,}|[a-z]{3,}/g);if(!a)return[];var o=[];
 for(var i=0;i<a.length;i++){var w=a[i];if(/^[0-9]/.test(w))continue;if(w.length>=3&&/[가-힣]/.test(w)){var v=w.replace(JOSA,'');if(v.length>=2)w=v}
  if(STOP[w]||/^ㅋ|^ㅎ/.test(w))continue;o.push(w)}return o}
function dkey(t){var d=new Date(t);return d.getFullYear()*10000+(d.getMonth()+1)*100+d.getDate()}
function med(a){if(!a.length)return null;a=a.slice().sort(function(x,y){return x-y});var h=a.length>>1;return a.length%2?a[h]:(a[h-1]+a[h])/2}
function avg(a){if(!a.length)return null;var s=0;for(var i=0;i<a.length;i++)s+=a[i];return s/a.length}
function top(map,n){return Object.keys(map).map(function(k){return[k,map[k]]}).sort(function(a,b){return b[1]-a[1]||(a[0]<b[0]?-1:1)}).slice(0,n)}
function clamp(v){return Math.max(0,Math.min(100,v))}
function bal(a,b){return a+b?100*(1-Math.abs(a-b)/(a+b)):0}

/* ── 통계 ── opts:{from,to,people:[idx...] 또는 null} */
function analyze(D,opts){
 opts=opts||{};var from=opts.from==null?-Infinity:opts.from, to=opts.to==null?Infinity:opts.to;
 var sel=null;if(opts.people&&opts.people.length){sel={};opts.people.forEach(function(i){sel[i]=1})}
 var NP=D.names.length, P=[], i;
 for(i=0;i<NP;i++)P.push({i:i,n:D.names[i],c:0,ch:0,txt:0,ph:0,vd:0,em:0,emo:0,lk:0,fl:0,dl:0,call:0,vo:0,sharp:0,kk:0,hh:0,tt:0,q:0,sw:0,love:0,night:0,st:0,en:0,rep:[],burst:0,bursts:0,maxB:0,days:{},w:{},emoji:{},first:null,last:null});
 var all={}, emoji={}, swW={}, heat=[], h24=new Array(24).fill(0), dow=new Array(7).fill(0), month={}, days={}, pair={};
 for(i=0;i<7;i++)heat.push(new Array(24).fill(0));
 var prevT=null, prevS=-1, run=0, total=0, first=null, last=null, sil={g:0,a:0,b:0}, sessions=0, msgIdx=[];
 for(var k=0;k<D.t.length;k++){
  var t=D.t[k], s=D.s[k];if(t<from||t>to)continue;if(sel&&!sel[s])continue;
  var p=P[s], x=D.x[k], kd=D.k[k];total++;msgIdx.push(k);
  if(first===null)first=t;last=t;if(p.first===null)p.first=t;p.last=t;
  p.c++;var dt=new Date(t), hr=dt.getHours(), wd=dt.getDay(), dk=dkey(t), mk2=dt.getFullYear()*100+dt.getMonth()+1;
  h24[hr]++;dow[wd]++;heat[wd][hr]++;days[dk]=(days[dk]||0)+1;p.days[dk]=(p.days[dk]||0)+1;
  var mo=month[mk2]||(month[mk2]={});mo[s]=(mo[s]||0)+1;mo.all=(mo.all||0)+1;
  if(hr<6)p.night++;
  if(kd===1)p.ph+=D.n[k];else if(kd===2)p.vd++;else if(kd===3)p.em++;else if(kd===4)p.vo++;else if(kd===5)p.fl++;else if(kd===6)p.dl++;else if(kd===7)p.call++;else if(kd===8)p.sharp++;
  if(kd===0||kd===9){
   if(kd===9)p.lk++;
   p.txt++;p.ch+=x.length;
   var mm;
   if(mm=x.match(/ㅋ{2,}/g))p.kk+=mm.length;if(mm=x.match(/ㅎ{2,}/g))p.hh+=mm.length;if(mm=x.match(/[ㅠㅜ]{2,}/g))p.tt+=mm.length;
   if(/[?？]/.test(x))p.q++;
   if(mm=x.match(SWEAR)){p.sw+=mm.length;for(var z=0;z<mm.length;z++){var sv=mm[z].toLowerCase();swW[sv]=(swW[sv]||0)+1}}
   if(mm=x.match(LOVE))p.love+=mm.length;
   if(mm=x.match(EMO))for(z=0;z<mm.length;z++){emoji[mm[z]]=(emoji[mm[z]]||0)+1;p.emo++;p.emoji[mm[z]]=(p.emoji[mm[z]]||0)+1}
   if(mm=x.match(MINI))for(z=0;z<mm.length;z++){emoji[mm[z]]=(emoji[mm[z]]||0)+1;p.emo++;p.emoji[mm[z]]=(p.emoji[mm[z]]||0)+1}
   var tk=toks(x);for(z=0;z<tk.length;z++){all[tk[z]]=(all[tk[z]]||0)+1;p.w[tk[z]]=(p.w[tk[z]]||0)+1}
  }
  // 대화 시작·끊기·답장·연속
  if(prevT===null||t-prevT>=H6){p.st++;sessions++;if(prevS>=0)P[prevS].en++;if(prevT!==null&&t-prevT>sil.g)sil={g:t-prevT,a:prevT,b:t}}
  else if(s!==prevS){if(dkey(prevT)===dk||t-prevT<M30){p.rep.push(t-prevT)}var pk=prevS+'>'+s;pair[pk]=(pair[pk]||0)+1}
  if(prevT!==null&&t-prevT>sil.g)sil={g:t-prevT,a:prevT,b:t};
  if(s===prevS&&prevT!==null&&t-prevT<H6){run++}else{if(prevS>=0){P[prevS].bursts++;P[prevS].burst+=run;if(run>P[prevS].maxB)P[prevS].maxB=run}run=1}
  prevT=t;prevS=s;
 }
 if(prevS>=0){P[prevS].bursts++;P[prevS].burst+=run;if(run>P[prevS].maxB)P[prevS].maxB=run}
 var act=P.filter(function(p){return p.c>0}).sort(function(a,b){return b.c-a.c});
 var spanD=first===null?0:Math.max(1,Math.round((new Date(last).setHours(0,0,0,0)-new Date(first).setHours(0,0,0,0))/DAY)+1);
 // 사람별 정리
 var people=act.map(function(p){
  var md=med(p.rep), mean=avg(p.rep), fast=p.rep.filter(function(g){return g<=M30}).length;
  var bd=top(p.days,1)[0], mw={};
  // 말버릇: 그 사람이 남보다 유독 많이 쓰는 말 (상대 빈도 비)
  var pt=0;for(var w in p.w)pt+=p.w[w];var at=0;for(w in all)at+=all[w];
  for(w in p.w){var c=p.w[w];if(c<3)continue;var other=(all[w]-c+1)/(at-pt+1), mine=c/pt;mw[w]=c*Math.log(1+mine/other)}
  return{i:p.i,n:p.n,c:p.c,ch:p.ch,avgLen:p.txt?p.ch/p.txt:0,ph:p.ph,vd:p.vd,em:p.em,emo:p.emo,lk:p.lk,fl:p.fl,dl:p.dl,call:p.call,vo:p.vo,sharp:p.sharp,kk:p.kk,hh:p.hh,tt:p.tt,q:p.q,sw:p.sw,love:p.love,
   night:p.night,nightR:p.c?p.night/p.c:0,st:p.st,en:p.en,repN:p.rep.length,repMed:md,repAvg:mean,fastR:p.rep.length?fast/p.rep.length:null,maxB:p.maxB,avgB:p.bursts?p.burst/p.bursts:0,
   bestDay:bd?{d:+bd[0],c:bd[1]}:null,activeDays:Object.keys(p.days).length,first:p.first,last:p.last,
   words:top(p.w,8),habit:top(mw,6).map(function(a){return[a[0],p.w[a[0]]]}),emoji:top(p.emoji,5)}});
 var months=Object.keys(month).map(Number).sort(function(a,b){return a-b});
 // 빈 달 채우기
 var mlist=[];if(months.length){var y=Math.floor(months[0]/100),m=months[0]%100,ye=Math.floor(months[months.length-1]/100),me=months[months.length-1]%100;
  while(y<ye||(y===ye&&m<=me)){mlist.push(y*100+m);m++;if(m>12){m=1;y++}}}
 var mseries=mlist.map(function(key){var o=month[key]||{};return{m:key,all:o.all||0,by:people.map(function(p){return o[p.i]||0})}});
 var topDays=top(days,5).map(function(a){return{d:+a[0],c:a[1]}});
 var R={total:total,first:first,last:last,spanD:spanD,activeDays:Object.keys(days).length,sessions:sessions,people:people,h24:h24,dow:dow,heat:heat,months:mseries,topDays:topDays,
  silence:sil.g?{g:sil.g,a:sil.a,b:sil.b}:null,words:top(all,40),emoji:top(emoji,12),swear:top(swW,8).length,
  ph:sum(people,'ph'),vd:sum(people,'vd'),em:sum(people,'em'),lk:sum(people,'lk'),fl:sum(people,'fl'),dl:sum(people,'dl'),call:sum(people,'call'),emo:sum(people,'emo'),
  pair:pair,info:D.info,names:D.names};
 // 입장·퇴장 기록 + 잠수
 var evs=D.ev.filter(function(e){return e.t>=from&&e.t<=to&&e.e!=='etc'});
 R.events=evs.slice(-200).map(function(e){return{t:e.t,e:e.e,names:e.names,by:e.by||''}});
 R.evCount={join:0,leave:0,kick:0,invite:0};evs.forEach(function(e){R.evCount[e.e]=(R.evCount[e.e]||0)+(e.e==='invite'?e.names.length:1)});
 if(last!==null){
  var mem={};people.forEach(function(p){mem[p.n]={n:p.n,last:p.last,c:p.c}});
  D.ev.forEach(function(e){if(e.t>to)return;e.names.forEach(function(n){if(e.e==='join'||e.e==='invite'){if(!mem[n])mem[n]={n:n,last:null,c:0,joined:e.t};mem[n].gone=false}else if(e.e==='leave'||e.e==='kick'){if(mem[n])mem[n].gone=true;else mem[n]={n:n,last:null,c:0,gone:true}}})});
  var cut=last-30*DAY;
  R.ghosts=Object.keys(mem).map(function(k){return mem[k]}).filter(function(m){return !m.gone&&(m.last===null||m.last<cut)&&(!sel||m.c>0)}).sort(function(a,b){return(a.last||0)-(b.last||0)}).slice(0,60)
   .map(function(m){return{n:m.n,last:m.last,c:m.c,days:m.last?Math.floor((last-m.last)/DAY):null}});
 }else R.ghosts=[];
 // 최근 3개월 vs 이전
 R.trend=null;
 if(last!==null&&spanD>=120){
  var cut2=last-90*DAY, A={c:0,d:{},rep:[],st:{}}, B={c:0,d:{},rep:[],st:{}}, pt2=null, ps2=-1;
  for(var q=0;q<msgIdx.length;q++){var kk=msgIdx[q], tt=D.t[kk], ss=D.s[kk], W=tt>=cut2?A:B;W.c++;W.d[dkey(tt)]=1;
   if(pt2===null||tt-pt2>=H6)W.st[ss]=(W.st[ss]||0)+1;else if(ss!==ps2&&tt-pt2<H6)W.rep.push(tt-pt2);pt2=tt;ps2=ss}
  var dA=90, dB=Math.max(1,Math.round((cut2-first)/DAY));
  R.trend={a:{perDay:A.c/dA,actR:Object.keys(A.d).length/dA,rep:med(A.rep)},b:{perDay:B.c/dB,actR:Object.keys(B.d).length/dB,rep:med(B.rep)}};
  var r=R.trend.b.perDay?R.trend.a.perDay/R.trend.b.perDay:1;R.trend.ratio=r;
  R.trend.label=r>=1.25?'뜨거워졌어요':r<=0.75?'식었어요':'비슷해요';
 }
 // 1:1 썸·친밀도 (재미용)
 if(people.length===2)R.ssum=ssum(R,people[0],people[1]);
 return R;
}
function sum(a,k){var s=0;for(var i=0;i<a.length;i++)s+=a[i][k]||0;return s}
function ssum(R,a,b){
 var c=[];
 function add(key,label,v,w,how){c.push({k:key,l:label,v:Math.round(clamp(v)),w:w,how:how})}
 add('vol','대화량 균형',bal(a.c,b.c),15,'두 사람 메시지 수가 비슷할수록 높아요');
 add('st','먼저 연락 균형',bal(a.st,b.st),15,'6시간 넘게 조용하다가 먼저 말 건 횟수가 비슷할수록 높아요');
 var ma=a.repMed, mb=b.repMed;
 add('rb','답장 속도 균형',(ma&&mb)?100*Math.min(ma,mb)/Math.max(ma,mb):(ma||mb)?30:0,10,'두 사람 답장 중앙값이 비슷할수록 높아요');
 var mm=med([ma,mb].filter(function(v){return v!=null}))||H6;
 add('rs','답장 속도',100*(1-Math.log(Math.max(mm,30000)/30000)/Math.log(H6/30000)),15,'답장 중앙값 30초 이하 100점, 6시간 0점(로그 비례)');
 add('ac','꾸준함',100*R.activeDays/Math.max(1,R.spanD)*1.4,15,'대화한 날 ÷ 전체 기간 × 1.4 (70% 이상이면 100점)');
 var nr=(a.night+b.night)/Math.max(1,R.total);
 add('nt','밤 대화',nr*400,10,'0~6시 메시지 비율 × 4 (25% 이상이면 100점)');
 var ex=(a.love+b.love)*3+(a.hh+b.hh)+(a.emo+b.emo)*0.5+(a.kk+b.kk)*0.3;
 add('ex','다정한 표현',ex/Math.max(1,R.total)*100*2.5,20,'(애정 표현×3 + ㅎㅎ + 이모지×0.5 + ㅋㅋ×0.3) ÷ 메시지 수 × 250');
 var score=0,ws=0;c.forEach(function(o){score+=o.v*o.w;ws+=o.w});score=Math.round(score/ws);
 // 누가 더 좋아하나: 메시지 비중·먼저 연락·답장 속도·글 길이·애정 표현
 function share(x,y){return x+y?x/(x+y):0.5}
 var spd=(ma&&mb)?share(1/ma,1/mb):0.5;
 var g=0.25*share(a.c,b.c)+0.3*share(a.st,b.st)+0.2*spd+0.1*share(a.avgLen,b.avgLen)+0.15*share(a.love+a.hh+1,b.love+b.hh+1);
 var lab=score>=80?'거의 연인 수준':score>=65?'썸 확실':score>=50?'호감 있음':score>=35?'친한 사이':'아직 서먹';
 return{score:score,label:lab,parts:c,lean:g,a:a.n,b:b.n};
}

/* ── 연말 결산: 데이터 마지막 해(1/1~12/31) 기준 ── */
function wrap(D,year){
 if(!D.t.length)return null;
 var y=year||new Date(D.t[D.t.length-1]).getFullYear(), from=new Date(y,0,1).getTime(), to=new Date(y+1,0,1).getTime()-1;
 var R=analyze(D,{from:from,to:to}), o={year:y,R:R,prev:0,prevFull:D.t[0]<=new Date(y-1,0,15).getTime()};
 var pf=new Date(y-1,0,1).getTime();for(var i=0;i<D.t.length;i++){var t=D.t[i];if(t>=pf&&t<from)o.prev++}
 if(R.months.length){var b=R.months[0];R.months.forEach(function(m){if(m.all>b.all)b=m});o.hotMonth={m:b.m%100,c:b.all}}
 o.hotDay=R.topDays[0]||null;
 o.night=0;R.people.forEach(function(p){o.night+=p.night});
 if(R.ssum){o.q=[];for(var q=0;q<4;q++){var a=new Date(y,q*3,1).getTime(),e=new Date(y,q*3+3,1).getTime()-1;
  if(a>D.t[D.t.length-1]){o.q.push(null);continue}var Rq=analyze(D,{from:a,to:e});o.q.push(Rq.ssum&&Rq.total>=30?Rq.ssum.score:null)}}
 return o;
}

/* ── 시험·예시용 가짜 대화 만들기 ── */
function demo(kind,n,fmt,seed,start){
 var S=seed||7;function rnd(){S=(S*1103515245+12345)&0x7fffffff;return S/0x7fffffff}
 function pick(a){return a[Math.floor(rnd()*a.length)]}
 var names=kind==='group'?['김민지','이서준','박하은','최도윤','정유나','강시우']:['민지','준호'];
 var W=[['ㅋㅋㅋㅋ 진짜?','오늘 뭐해?','밥 먹었어?','ㅎㅎ 좋아','나 지금 퇴근 중','주말에 영화 볼래?','헐 대박','그거 어디서 샀어?','보고싶다 ㅎㅎ','잘자 😴','아 배고파','내일 몇 시에 만나?','ㅠㅠ 너무 피곤해','사진','이모티콘','https://naver.me/x1y2','오 맛있겠다 😍','회의 끝났다','커피 마실래?','ㅇㅋ 알겠어','그럼 7시에 강남역','동영상','삭제된 메시지입니다.','샵검색: 강남 맛집','진짜 웃기다 ㅋㅋㅋ','오늘 날씨 좋다','시험 망했어 ㅠㅠ','자기야 뭐해','파일: 회의록.pdf','보이스톡 해요','사진 3장']];
 var lines=[], t=start||new Date(2024,0,1,9,0).getTime(), out=[], lastDate='';
 function ap(h){return h<12?'오전':'오후'}function h12(h){h=h%12;return h===0?12:h}
 function pad(v){return(v<10?'0':'')+v}
 var MN=['January','February','March','April','May','June','July','August','September','October','November','December'], WD=['일','월','화','수','목','금','토'], WDE=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
 if(fmt==='pc')out.push(names[0]+' 님과 카카오톡 대화','저장한 날짜 : 2025-06-30 21:10:00','');
 else if(fmt==='mac')out.push('Date,User,Message');
 else out.push(kind==='group'?'우리 모임 님과 카카오톡 대화':names[1]+' 님과 카카오톡 대화','저장한 날짜 : 2025. 6. 30. 오후 9:10','');
 var cur=0, quiet=kind==='group'?5:-1;
 for(var i=0;i<n;i++){
  var r=rnd();
  t+= r<0.55?Math.floor(rnd()*90000):r<0.85?Math.floor(rnd()*1800000):r<0.97?Math.floor(rnd()*14400000):Math.floor(rnd()*86400000*(rnd()<0.05?20:2));
  var d=new Date(t), h=d.getHours();
  if(h>=2&&h<8&&rnd()<0.8){t+=6*3600000;d=new Date(t);h=d.getHours()}
  if(rnd()<0.45)cur=kind==='group'?Math.floor(Math.pow(rnd(),1.6)*names.length):1-cur;
  if(cur===quiet&&t>(start?start+240*86400000:new Date(2025,4,15).getTime()))cur=0;
  var nm=names[cur], x=pick(W[0]);
  if(kind!=='group'&&cur===0&&rnd()<0.2)x+=' 💕';
  if(rnd()<0.03)x='오늘 있었던 일인데\n진짜 길게 얘기할게\n세 줄짜리 메시지야';
  var ds=d.getFullYear()+'년 '+(d.getMonth()+1)+'월 '+d.getDate()+'일';
  if(fmt==='android'){if(ds!==lastDate){out.push('',ds+' '+WD[d.getDay()]+'요일');lastDate=ds}out.push(ds+' '+ap(h)+' '+h12(h)+':'+pad(d.getMinutes())+', '+nm+' : '+x)}
  else if(fmt==='ios'){if(ds!==lastDate){out.push('',ds+' '+WD[d.getDay()]+'요일');lastDate=ds}out.push(d.getFullYear()+'. '+(d.getMonth()+1)+'. '+d.getDate()+'. '+ap(h)+' '+h12(h)+':'+pad(d.getMinutes())+', '+nm+' : '+x)}
  else if(fmt==='ios24'){out.push(d.getFullYear()+'. '+(d.getMonth()+1)+'. '+d.getDate()+'. '+pad(h)+':'+pad(d.getMinutes())+', '+nm+' : '+x)}
  else if(fmt==='en'){out.push(MN[d.getMonth()].slice(0,3)+' '+d.getDate()+', '+d.getFullYear()+' at '+h12(h)+':'+pad(d.getMinutes())+' '+(h<12?'AM':'PM')+', '+nm+' : '+x)}
  else if(fmt==='pc'){if(ds!==lastDate){out.push('--------------- '+ds+' '+WD[d.getDay()]+'요일 ---------------');lastDate=ds}out.push('['+nm+'] ['+ap(h)+' '+h12(h)+':'+pad(d.getMinutes())+'] '+x)}
  else if(fmt==='pcen'){var de=WDE[d.getDay()]+', '+MN[d.getMonth()]+' '+d.getDate()+', '+d.getFullYear();if(de!==lastDate){out.push('--------------- '+de+' ---------------');lastDate=de}out.push('['+nm+'] ['+h12(h)+':'+pad(d.getMinutes())+' '+(h<12?'AM':'PM')+'] '+x)}
  else if(fmt==='mac'){out.push(d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate())+' '+pad(h)+':'+pad(d.getMinutes())+':00,"'+nm+'","'+x.replace(/"/g,'""')+'"')}
  if(kind==='group'&&i%700===350){var who2=pick(['한지민','오세훈','윤채원']), dd=new Date(t+1000), sx=(i%1400===350)?who2+'님이 나갔습니다.':names[0]+'님이 '+who2+'님을 초대했습니다.';
   if(fmt==='pc'||fmt==='pcen')out.push(sx);else if(fmt==='mac')out.push(dd.getFullYear()+'-'+pad(dd.getMonth()+1)+'-'+pad(dd.getDate())+' '+pad(dd.getHours())+':'+pad(dd.getMinutes())+':00,"","'+sx+'"');
   else if(fmt==='android')out.push(ds+' '+ap(h)+' '+h12(h)+':'+pad(d.getMinutes())+', '+sx);
   else out.push(d.getFullYear()+'. '+(d.getMonth()+1)+'. '+d.getDate()+'. '+ap(h)+' '+h12(h)+':'+pad(d.getMinutes())+': '+sx)}
 }
 return out.join(fmt==='pc'?'\r\n':'\n');
}
return{parseAll:parseAll,analyze:analyze,wrap:wrap,demo:demo,kind:kind,sys:sys,dkey:dkey};
}
if(typeof module!=='undefined')module.exports=HLKK;
