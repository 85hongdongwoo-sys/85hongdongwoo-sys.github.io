# -*- coding: utf-8 -*-
"""카톡 대화 분석기 — 유료앱(아이폰 전용)을 무료 웹으로. 전부 브라우저에서 처리."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G

BASE = """<style>
/* 카톡 대화 분석기 — 카카오 옐로 테마 */
.tk{--k:#FEE500;--k2:#FFD400;--amber:#E8830C;--amber2:#C2410C;--ink:#2A1E12;--sub:#8A7B68;--line:#EFE7D6;--soft:#FFF8D6;--card:#fff;font-family:inherit;color:var(--ink)}
.tk,.tk *{box-sizing:border-box}
.tk-wrap{margin:14px 0}
.ka-hero{background:linear-gradient(135deg,#FEE500,#FFD400);border-radius:22px;padding:24px 20px;color:#3B2512;position:relative;overflow:hidden}
.ka-hero:after{content:"";position:absolute;right:-36px;top:-36px;width:170px;height:170px;background:radial-gradient(circle,rgba(255,255,255,.4),transparent 70%)}
.ka-hero .pill{display:inline-flex;align-items:center;gap:7px;background:rgba(59,37,18,.1);border:1px solid rgba(59,37,18,.18);border-radius:999px;padding:6px 13px;font-size:13px;font-weight:800}
.ka-hero h2{margin:13px 0 6px;font-size:22px;font-weight:800;line-height:1.28;letter-spacing:-.01em}
.ka-hero p{margin:0;font-size:14px;line-height:1.55;max-width:34em;color:#5A4020}
.ka-drop{margin-top:16px;background:#fff;border:2px dashed #E7C84A;border-radius:16px;padding:26px 18px;text-align:center;cursor:pointer;transition:.15s;display:block}
.ka-drop:hover{border-color:var(--amber);background:var(--soft)}
.ka-drop .em{font-size:30px}
.ka-drop b{display:block;margin:8px 0 3px;font-size:16px;color:var(--ink)}
.ka-drop span{font-size:13px;color:var(--sub)}
.ka-btn{border:0;background:linear-gradient(135deg,var(--amber),var(--amber2));color:#fff;border-radius:12px;padding:12px 18px;font-size:15px;font-weight:800;cursor:pointer;font-family:inherit}
.ka-btn.gh{background:#fff;color:var(--amber2);border:1.5px solid #F0D9B0}
.ka-btn:active{transform:scale(.97)}
.ka-row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.ka-toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%) translateY(16px);background:#2A1E12;color:#fff;padding:11px 18px;border-radius:12px;font-size:14px;opacity:0;pointer-events:none;transition:.25s;z-index:70}
.ka-toast.on{opacity:1;transform:translateX(-50%) translateY(0)}
.ka-mono{font-variant-numeric:tabular-nums}
.ka-steps{margin-top:12px;border:1px solid var(--line);border-radius:14px;overflow:hidden}
.ka-steps summary{cursor:pointer;padding:13px 15px;font-weight:800;font-size:14px;color:var(--amber2);list-style:none}
.ka-steps summary::-webkit-details-marker{display:none}
.ka-steps summary:before{content:"▸ ";color:var(--amber)}
.ka-steps details[open] summary:before{content:"▾ "}
.ka-steps .bd{padding:0 16px 15px;font-size:13.5px;line-height:1.75;color:#5A4a38}
.ka-card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px;margin:14px 0;box-shadow:0 2px 12px rgba(120,90,20,.06),0 1px 2px rgba(120,90,20,.04)}
.ka-h{font-weight:800;font-size:16px;margin:0 0 14px;display:flex;align-items:center;gap:8px}
.ka-sum{display:grid;grid-template-columns:repeat(2,1fr);gap:11px}
.ka-s{background:linear-gradient(135deg,#FFFCEC,#FFF6CF);border:1px solid #F3E6B0;border-radius:14px;padding:15px 12px;text-align:center}
.ka-s b{display:block;font-size:27px;font-weight:800;color:var(--amber2);line-height:1.05;font-variant-numeric:tabular-nums}
.ka-s span{font-size:12px;color:var(--sub);font-weight:600}
.ka-bar{display:flex;align-items:center;gap:11px;margin:9px 0}
.ka-bar .nm{width:88px;font-size:13.5px;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:none}
.ka-bar .tr{flex:1;background:#FBF4D8;border-radius:13px 13px 13px 4px;overflow:hidden;height:26px;min-width:26px}
.ka-bar .fl{height:100%;background:linear-gradient(90deg,var(--amber2),var(--amber));border-radius:13px 13px 13px 4px;min-width:6px}
.ka-bar .vl{width:70px;text-align:right;font-size:12px;color:var(--sub);flex:none;font-variant-numeric:tabular-nums}
.ka-cols{display:flex;align-items:flex-end;gap:3px;height:112px;margin-top:4px}
.ka-cols .c{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;gap:4px}
.ka-cols .c i{width:100%;background:linear-gradient(180deg,var(--amber),var(--amber2));border-radius:4px 4px 0 0;min-height:2px}
.ka-cols .c u{font-size:9px;color:var(--sub);font-style:normal}
.ka-badge{display:flex;align-items:center;gap:12px;background:linear-gradient(90deg,#FFFBEA,#fff);border:1px solid #F3E6B0;border-radius:14px;padding:12px 14px;margin:9px 0}
.ka-badge .e{font-size:24px}
.ka-badge .t{font-size:13px;color:var(--sub);line-height:1.4}
.ka-badge .t b{display:block;color:var(--ink);font-size:15.5px;font-weight:800}
.ka-kw{display:flex;flex-wrap:wrap;gap:7px}
.ka-kw span{background:var(--soft);border:1px solid #F0DF9E;border-radius:999px;padding:6px 12px;font-size:13px}
.ka-kw span b{color:var(--amber2)}
</style>"""

tool_html = BASE + """<div class="tk tk-wrap">
<div class="ka-hero">
  <span class="pill">🔒 전부 내 기기에서만 분석 · 서버 전송 없음</span>
  <h2>단톡방에 숨은 이야기를 한눈에.</h2>
  <p>사람별 메시지 수, 언제 활발한지, 자주 쓰는 말, 그리고 수다왕 👑·잠수왕 🤿 같은 재미 배지까지 — 파일 하나면 끝.</p>
  <label class="ka-drop" id="kaDrop">
    <span class="em">💬</span>
    <b>카톡 대화 .txt를 올리거나·끌어다 놓으세요</b>
    <span>분할 저장된 여러 파일도 한 번에 · 내 기기에서만 처리</span>
    <input id="kaFile" type="file" accept=".txt,text/plain" multiple hidden>
  </label>
</div>
<div class="ka-steps">
  <details><summary>카톡 대화 내보내는 방법 (안드로이드·아이폰·PC)</summary>
    <div class="bd"><b>휴대폰</b> — 채팅방 → 오른쪽 위 ☰ → <b>대화 내용</b> → <b>대화 내용 내보내기</b> → "텍스트만 보내기" → 저장한 <b>.txt</b>를 올리세요.<br>
    <b>PC(카카오톡)</b> — 채팅방 메뉴 → <b>대화 내용 → 대화 내보내기</b>로 저장한 .txt를 올리면 돼요.<br>
    <span style="color:#A08C6E">※ 이름(별명)은 내보낼 당시의 표시 이름 그대로 분석돼요.</span></div>
  </details>
</div>
<div id="kaProg" style="display:none;font-size:13.5px;color:#8A7B68;margin-top:12px">분석 중…</div>
<div id="kaResult" style="display:none"></div>
<div class="ka-row" id="kaExport" style="display:none;margin-top:4px">
  <button class="ka-btn gh" id="kaCsv">📊 사람별 통계 CSV</button>
  <button class="ka-btn gh" id="kaReset">다른 대화 분석</button>
</div>
<div class="ka-toast" id="kaToast">완료</div>
</div>"""

tool_js = r"""<script>
(function(){
  var $=function(i){return document.getElementById(i)};
  function toast(m){var t=$('kaToast');t.textContent=m;t.classList.add('on');setTimeout(function(){t.classList.remove('on')},1800)}
  var WD=['일','월','화','수','목','금','토'];
  var STOP={'ㅋㅋ':1,'ㅋㅋㅋ':1,'ㅎㅎ':1,'ㅠㅠ':1,'ㅜㅜ':1,'그래':1,'근데':1,'그리고':1,'그럼':1,'그거':1,'이거':1,'저거':1,'진짜':1,'그냥':1,'너무':1,'우리':1,'근까':1,'아니':1,'그게':1,'그런':1,'해서':1,'하고':1,'있는':1,'없는':1,'네네':1,'예예':1,'그러':1,'하는':1,'이제':1,'인데':1,'한테':1,'에서':1,'까지':1,'부터':1,'사진':1,'이모티콘':1,'동영상':1,'삭제된':1,'메시지입니다':1};
  var MEDIA={'사진':1,'이모티콘':1,'동영상':1,'음성메시지':1,'삭제된 메시지입니다.':1,'(파일)':1};
  var msgs=[];

  function toDate(y,mo,d,ap,h,mi){ h=+h; if(ap==='오후'&&h<12)h+=12; if(ap==='오전'&&h===12)h=0; return new Date(y,mo-1,d,h,+mi); }
  // 한 줄을 파싱 → {date, name, text} 또는 날짜헤더면 {dateOnly} 또는 null(이어쓰기)
  var reMobile=/^(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일\s*(오전|오후)\s*(\d{1,2}):(\d{2}),\s*(.+?)\s:\s([\s\S]*)$/;
  var reMobileIOS=/^(\d{4})\.\s*(\d{1,2})\.\s*(\d{1,2})\.\s*(오전|오후)?\s*(\d{1,2}):(\d{2}),\s*(.+?)\s:\s([\s\S]*)$/;
  var reHeaderPC=/^-+\s*(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일[^-]*-+$/;
  var rePC=/^\[(.+?)\]\s*\[(오전|오후)\s*(\d{1,2}):(\d{2})\]\s([\s\S]*)$/;

  function parse(text){
    var lines=text.split(/\r?\n/), curDate=null, out=[];
    for(var i=0;i<lines.length;i++){
      var ln=lines[i]; if(ln==='') continue;
      var m;
      if(m=ln.match(reHeaderPC)){ curDate={y:+m[1],mo:+m[2],d:+m[3]}; continue; }
      if(m=ln.match(rePC)){ // PC: [이름] [오후 3:24] 내용 (날짜는 직전 헤더)
        if(!curDate){continue}
        out.push({t:toDate(curDate.y,curDate.mo,curDate.d,m[2],m[3],m[4]),n:m[1].trim(),x:m[5]}); continue;
      }
      if(m=ln.match(reMobile)){ out.push({t:toDate(+m[1],+m[2],+m[3],m[4],m[5],m[6]),n:m[7].trim(),x:m[8]}); continue; }
      if(m=ln.match(reMobileIOS)){ var ap=m[4]||((+m[5])<12?'오전':'오후'); out.push({t:toDate(+m[1],+m[2],+m[3],ap,m[5],m[6]),n:m[7].trim(),x:m[8]}); continue; }
      // 그 외: 직전 메시지의 이어쓰기(여러 줄 메시지)
      if(out.length) out[out.length-1].x+='\n'+ln;
    }
    return out;
  }

  function analyze(all){
    // 시스템 라인 제거(들어왔습니다/나갔습니다/방장 등)
    msgs=all.filter(function(m){ return m.n && !/님이 (들어왔습니다|나갔습니다|들어왔어요|나갔어요)|방장이 되었습니다|내보냈습니다/.test(m.x) && !/^\d{4}년 \d/.test(m.n); });
    if(msgs.length<2){ $('kaProg').textContent='대화를 인식하지 못했어요. 카카오톡 "대화 내용 내보내기"로 만든 .txt가 맞는지 확인해 주세요.'; return; }
    var per={}, order=[], hour=new Array(24).fill(0), dow=new Array(7).fill(0), words={}, media=0, link=0;
    var firstT=msgs[0].t, lastT=msgs[0].t, lastSender=null, lastTime=null, gapStart=true;
    function P(n){ if(!per[n]){per[n]={n:n,c:0,ch:0,night:0,starts:0,gaps:[]};order.push(n)} return per[n] }
    for(var i=0;i<msgs.length;i++){
      var m=msgs[i], d=m.t; if(isNaN(d)) continue;
      if(d<firstT)firstT=d; if(d>lastT)lastT=d;
      var p=P(m.n); p.c++;
      var tx=m.x.trim();
      // 미디어/링크
      if(MEDIA[tx]||/^사진\s*\d+장$/.test(tx)){ media++; }
      else if(/https?:\/\//.test(tx)){ link++; }
      else { p.ch+=tx.length;
        var toks=tx.toLowerCase().replace(/[^0-9a-z가-힣\s]/g,' ').split(/\s+/);
        for(var k=0;k<toks.length;k++){var w=toks[k]; if(w.length>=2&&!STOP[w]&&!/^\d+$/.test(w)) words[w]=(words[w]||0)+1;}
      }
      var hh=d.getHours(); hour[hh]++; dow[d.getDay()]++;
      if(hh>=0&&hh<6)p.night++;
      // 대화 시작왕: 직전 메시지와 1시간 이상 간격이면 '시작'
      if(lastTime===null||(d-lastTime)>3600000){ p.starts++; }
      // 답장: 직전 발신자와 다르면 반응속도
      if(lastSender&&lastSender!==m.n&&lastTime){ var g=d-lastTime; if(g>0&&g<3*3600000)p.gaps.push(g); }
      lastSender=m.n; lastTime=d;
    }
    var people=order.map(function(n){return per[n]}).filter(function(p){return p.c>0});
    people.sort(function(a,b){return b.c-a.c});
    var total=msgs.length, days=Math.max(1,Math.round((lastT-firstT)/86400000)+1);
    render({people:people,total:total,days:days,first:firstT,last:lastT,hour:hour,dow:dow,words:words,media:media,link:link});
  }

  function median(a){ if(!a.length)return null; a=a.slice().sort(function(x,y){return x-y}); var h=Math.floor(a.length/2); return a.length%2?a[h]:(a[h-1]+a[h])/2; }
  function fmtGap(ms){ if(ms==null)return '-'; var s=Math.round(ms/1000); if(s<60)return s+'초'; var mi=Math.round(s/60); if(mi<60)return mi+'분'; return (mi/60).toFixed(1)+'시간'; }
  function esc(s){return String(s).replace(/[<>&]/g,function(c){return{'<':'&lt;','>':'&gt;','&':'&amp;'}[c]})}

  function render(R){
    var P=R.people, maxC=P[0].c, H='';
    var f=R.first, l=R.last;
    function dstr(d){return d.getFullYear()+'.'+(d.getMonth()+1)+'.'+d.getDate()}
    // 요약
    H+='<div class="ka-card"><div class="ka-sum">'
      +'<div class="ka-s"><b>'+R.total.toLocaleString()+'</b><span>총 메시지</span></div>'
      +'<div class="ka-s"><b>'+P.length+'</b><span>참여자</span></div>'
      +'<div class="ka-s"><b>'+R.days+'</b><span>기간(일)</span></div>'
      +'<div class="ka-s"><b>'+Math.round(R.total/R.days).toLocaleString()+'</b><span>하루 평균</span></div>'
      +'</div><p style="font-size:12px;color:#8A90A0;margin:10px 0 0;text-align:center">'+dstr(f)+' ~ '+dstr(l)+'</p></div>';
    // 재미 뱃지
    var talk=P[0];
    var starter=P.slice().sort(function(a,b){return b.starts-a.starts})[0];
    var night=P.slice().sort(function(a,b){return b.night-a.night})[0];
    var repliers=P.filter(function(p){return p.gaps.length>=5});
    var fast=repliers.length?repliers.map(function(p){return{n:p.n,m:median(p.gaps)}}).sort(function(a,b){return a.m-b.m})[0]:null;
    var quiet=P[P.length-1];
    H+='<div class="ka-card"><p class="ka-h">🏆 우리 대화방 캐릭터</p>';
    H+='<div class="ka-badge"><span class="e">👑</span><span class="t">수다왕 &nbsp;<b>'+esc(talk.n)+'</b> · '+talk.c.toLocaleString()+'개</span></div>';
    if(starter&&starter.starts>0)H+='<div class="ka-badge"><span class="e">🌅</span><span class="t">대화 시작왕 &nbsp;<b>'+esc(starter.n)+'</b> · '+starter.starts+'번 먼저 말 걸음</span></div>';
    if(fast)H+='<div class="ka-badge"><span class="e">⚡</span><span class="t">답장왕 &nbsp;<b>'+esc(fast.n)+'</b> · 보통 '+fmtGap(fast.m)+' 안에 답장</span></div>';
    if(night&&night.night>0)H+='<div class="ka-badge"><span class="e">🌙</span><span class="t">새벽형 &nbsp;<b>'+esc(night.n)+'</b> · 0~6시 '+night.night+'개</span></div>';
    if(P.length>1)H+='<div class="ka-badge"><span class="e">🤿</span><span class="t">잠수왕 &nbsp;<b>'+esc(quiet.n)+'</b> · '+quiet.c.toLocaleString()+'개</span></div>';
    H+='</div>';
    // 사람별 막대
    H+='<div class="ka-card"><p class="ka-h">🗣️ 사람별 메시지 수</p>';
    P.slice(0,15).forEach(function(p){ var pct=Math.round(p.c/R.total*100);
      H+='<div class="ka-bar"><span class="nm">'+esc(p.n)+'</span><span class="tr"><span class="fl" style="width:'+Math.max(2,p.c/maxC*100)+'%"></span></span><span class="vl">'+p.c.toLocaleString()+' · '+pct+'%</span></div>';
    });
    H+='</div>';
    // 시간대별
    var mh=Math.max.apply(null,R.hour)||1;
    H+='<div class="ka-card"><p class="ka-h">⏰ 시간대별 활동</p><div class="ka-cols">';
    for(var h=0;h<24;h++){ H+='<div class="c"><i style="height:'+(R.hour[h]/mh*100)+'%"></i>'+(h%3===0?'<u>'+h+'</u>':'<u></u>')+'</div>'; }
    H+='</div></div>';
    // 요일별
    var md=Math.max.apply(null,R.dow)||1;
    H+='<div class="ka-card"><p class="ka-h">📅 요일별 활동</p><div class="ka-cols">';
    for(var w=0;w<7;w++){ H+='<div class="c"><i style="height:'+(R.dow[w]/md*100)+'%"></i><u>'+WD[w]+'</u></div>'; }
    H+='</div></div>';
    // 키워드
    var kw=Object.keys(R.words).map(function(k){return[k,R.words[k]]}).sort(function(a,b){return b[1]-a[1]}).slice(0,24);
    if(kw.length){ H+='<div class="ka-card"><p class="ka-h">🔤 자주 쓴 말 TOP '+kw.length+'</p><div class="ka-kw">';
      kw.forEach(function(k){H+='<span>'+esc(k[0])+' <b>'+k[1]+'</b></span>'}); H+='</div></div>'; }
    // 미디어
    H+='<div class="ka-card"><p class="ka-h">📎 사진·링크</p><div class="ka-sum">'
      +'<div class="ka-s"><b>'+R.media.toLocaleString()+'</b><span>사진·이모티콘</span></div>'
      +'<div class="ka-s"><b>'+R.link.toLocaleString()+'</b><span>링크</span></div></div></div>';
    $('kaResult').innerHTML=H; $('kaResult').style.display='block';
    $('kaExport').style.display='flex';
    window.__kaPeople=P;
  }

  function loadFiles(files){
    if(!files.length)return; $('kaProg').style.display='block'; $('kaProg').textContent='파일 읽는 중…';
    var all=[], done=0;
    Array.prototype.forEach.call(files,function(f){
      var r=new FileReader();
      r.onload=function(){ all.push(parse(r.result)); if(++done===files.length){ var merged=[].concat.apply([],all).filter(function(m){return m.t&&!isNaN(m.t)}); merged.sort(function(a,b){return a.t-b.t}); $('kaProg').textContent='분석 중…'; setTimeout(function(){analyze(merged);$('kaProg').style.display='none';toast('분석 완료!')},30); } };
      r.onerror=function(){ $('kaProg').textContent='파일을 읽지 못했어요.'; };
      r.readAsText(f,'utf-8');
    });
  }
  $('kaFile').addEventListener('change',function(e){loadFiles(e.target.files)});
  var dz=$('kaDrop');
  ['dragenter','dragover'].forEach(function(ev){dz.addEventListener(ev,function(e){e.preventDefault();dz.style.borderColor='#2563EB';dz.style.background='#F0F4FF'})});
  ['dragleave','drop'].forEach(function(ev){dz.addEventListener(ev,function(e){e.preventDefault();dz.style.borderColor='#C6CDE6';dz.style.background=''})});
  dz.addEventListener('drop',function(e){ var fs=(e.dataTransfer&&e.dataTransfer.files)||[]; if(fs.length)loadFiles(fs); });
  $('kaReset').addEventListener('click',function(){ $('kaResult').style.display='none'; $('kaResult').innerHTML=''; $('kaExport').style.display='none'; $('kaFile').value=''; window.scrollTo(0,0); });
  $('kaCsv').addEventListener('click',function(){
    var P=window.__kaPeople||[]; if(!P.length)return;
    var rows=[['이름','메시지수','글자수','새벽(0-6시)','먼저말건횟수']];
    P.forEach(function(p){rows.push([p.n,p.c,p.ch,p.night,p.starts])});
    var csv='\ufeff'+rows.map(function(r){return r.map(function(c){return '"'+String(c).replace(/"/g,'""')+'"'}).join(',')}).join('\n');
    var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));a.download='카톡분석.csv';a.click();
  });
})();
</script>"""

P = dict(slug='kakao-chat-analysis', url='/life/kakao-chat-analysis.html', sec=('생활·행정','/life/'),
  nosafe=True, crumb3=' › 분석',
  warn='대화 파일은 서버로 전송되지 않고 내 기기(브라우저)에서만 분석돼요. 새로고침하면 깨끗이 사라집니다.',
  name='카톡 대화 분석기 (단톡방 통계·누가 수다왕)',
  h1='<b>카톡 대화 분석기</b>',
  lead='카카오톡 대화 내보내기 파일(.txt)을 올리면 누가 제일 많이 말하는지, 언제 활발한지, 자주 쓰는 말까지 분석해줘요. 설치·가입 없이, 전부 내 폰·PC 안에서.',
  desc='카카오톡 단톡방·오픈채팅 대화 내보내기(.txt)를 분석해 사람별 메시지 수, 시간대·요일별 활동, 자주 쓰는 키워드, 수다왕·잠수왕·답장왕까지 보여주는 무료 웹 도구. 안드로이드·아이폰·PC 모두, 서버 전송 없이 브라우저에서.',
  tool=(tool_html, tool_js),
  body=[('카톡 대화 분석기가 알려주는 것들','<p>단톡방 대화는 수천 개의 작은 순간이 쌓인 거예요. 그 안의 숫자를 들여다보면 우리 방이 어떤 사이인지가 의외로 또렷하게 보입니다. 카카오톡에서 내보낸 대화 파일(.txt)을 올리면, 이 분석기가 <b>내 기기 안에서</b> 모든 줄을 읽어 아래 통계를 뽑아줘요.</p><ul><li><b>사람별 메시지 수와 비율</b> — 가장 많이 찾는 카톡 통계예요. 누가 대화를 이끌고 누가 조용한지 한눈에. 커플은 "너가 먼저 연락 안 하잖아" 논쟁이 바로 정리되고, 단톡방은 방을 살려두는 한두 명이 누군지 드러납니다.</li><li><b>시간대·요일별 활동</b> — 24시간·요일별로 우리 방이 언제 가장 활발한지. 새벽 수다방, 점심시간 직장 단톡, 주말 가족방이 각자 다른 모양을 그려요.</li><li><b>자주 쓰는 말 TOP</b> — 이 방을 정의하는 단어들: 유행어, 별명, 입에 붙은 말. 흔한 조사·감탄사는 걸러서 의미 있는 단어만 보여줘요.</li><li><b>캐릭터 배지</b> — 행동 기반 재미 타이틀: <b>수다왕</b>(최다 메시지), <b>대화 시작왕</b>(오래 조용하다 먼저 말 거는 사람), <b>답장왕</b>(평균 답장이 빠른 사람), <b>새벽형</b>(0~6시 메시지 많은 사람), <b>잠수왕</b>(가장 조용한 사람).</li><li>사진·이모티콘·링크 개수와 대화 전체 기간(첫 메시지~마지막)까지.</li></ul>'),
    ('카톡 대화 내보내는 방법 (안드로이드·아이폰·PC)','<p>카카오톡에는 대화를 <b>텍스트 파일(.txt)</b>로 저장하는 "대화 내용 내보내기" 기능이 있어요. 사진 없이 텍스트만 내보내면 파일이 가벼우면서도 사진 개수는 그대로 집계됩니다.</p><h3 style="font-size:16px;margin:14px 0 6px">휴대폰(안드로이드·아이폰)</h3><ol><li>분석할 채팅방을 열어요.</li><li>오른쪽 위 <b>☰(메뉴)</b> → <b>대화 내용</b>으로 들어가요.</li><li><b>대화 내용 내보내기</b> → "<b>텍스트만 보내기</b>"를 선택해요.</li><li>메일·파일·카톡 등으로 저장한 <b>.txt</b>를 이 페이지에 올리면 끝.</li></ol><h3 style="font-size:16px;margin:14px 0 6px">PC(카카오톡)</h3><ol><li>채팅방 오른쪽 위 메뉴를 열어요.</li><li><b>대화 내용 → 대화 내보내기</b>로 .txt를 저장해요.</li><li>저장한 파일을 올리면 바로 분석됩니다.</li></ol><p>대화가 많은 방은 파일이 여러 개로 나뉘기도 하는데, <b>전부 한 번에 선택</b>하면 날짜순으로 알아서 합쳐요. 이 모든 과정은 내 브라우저 안에서만 일어나고, 파일은 밖으로 나가지 않습니다.</p>'),
    ('단톡방·커플·오픈채팅 어디든','<p>두 명 대화든 200명 단톡방이든 똑같이 분석돼요. <b>커플 대화</b>는 메시지 균형과 답장 속도가 가장 재밌는 포인트 — 누가 먼저 연락하고 누가 더 빨리 답하는지 보여요. <b>친구·가족 단톡</b>은 배지와 시간대 그래프가 하이라이트라, 방을 주도하는 사람과 새벽형이 바로 눈에 띕니다. <b>업무·모임 단톡이나 오픈채팅</b>은 사람별 비중과 자주 쓰는 말로 누가 논의를 이끌고 어떤 주제가 많은지 파악할 수 있어요. 이름은 내보낼 당시 저장된 그대로 표시됩니다.</p>'),
    ('대화 내용은 안전한가요 (프라이버시)','<p>대화 기록은 가장 민감한 개인정보라, 이 분석기는 <b>그 내용을 아예 보지 않도록</b> 만들었어요. 파일을 고르면 브라우저가 표준 기능으로 파일을 읽고, 분석·집계·그래프 모두 <b>내 기기 안의 자바스크립트</b>로 처리됩니다. <b>업로드가 없고</b>, 서버로 전송되지 않으며, 저장·기록도 하지 않아요. 탭을 닫거나 새로고침하면 메모리에서 사라집니다. 로컬 처리라 페이지를 한 번 연 뒤에는 인터넷을 꺼도 동작해요 — 걱정되면 연결을 끊고 올려서 확인해 보셔도 됩니다.</p>'),
    ('유료 앱과 뭐가 다른가요','<p>같은 기능의 앱들은 대부분 <b>유료(7,700~9,700원)에 아이폰 전용</b>이고, 일부는 대화를 서버에 올려야 해요. 이 도구는 반대예요 — <b>완전 무료</b>, <b>설치·가입 없이</b>, <b>안드로이드·아이폰·PC·태블릿 어디서나</b> 브라우저로 바로. 전부 내 기기에서만 처리하고요. 즐겨찾기 해두면 "올해의 단톡방 결산"처럼 가끔 꺼내 보기 좋아요.</p>')],
  faq=[('대화 내용이 서버로 올라가나요?','아니요. 파일은 업로드되지 않고 내 기기(브라우저) 안에서만 분석돼요. 어디에도 저장되지 않고, 새로고침하면 메모리에서 깨끗이 사라집니다.'),
    ('카톡 대화는 어떻게 내보내나요?','채팅방 → 오른쪽 위 ☰ 메뉴 → 대화 내용 → 대화 내용 내보내기 → "텍스트만 보내기"로 .txt를 저장한 뒤 올리면 됩니다. PC 카카오톡은 대화 내용 → 대화 내보내기를 쓰세요.'),
    ('단톡방(오픈채팅)도 분석되나요?','네. 1:1 대화와 똑같이, 참여자 전원의 사람별 메시지 수·배지·활동을 보여줘요. 오픈채팅 내보내기 파일도 됩니다.'),
    ('아이폰에서도 되나요?','네. 안드로이드·아이폰·PC에서 내보낸 .txt를 모두 인식하고, 최신 브라우저면 어디서나 동작합니다.'),
    ('왜 이름이 이상하게/전화번호로 나와요?','내보낼 당시 저장된 표시 이름(별명) 그대로 분석돼요. 연락처에 저장 안 된 사람은 이름 대신 번호로 표시될 수 있어요.'),
    ('메시지가 아주 많아도 되나요?','보통 폰·PC에서 수만 건은 문제없어요. 몇 년치 대용량 단톡은 분석에 몇 초 걸릴 수 있습니다.'),
    ('분석이 안 돼요.','"대화 내용 내보내기 → 텍스트만"으로 만든 .txt가 맞는지 확인해 주세요. 사진이 포함된 형식이나 다른 메신저 파일은 인식하지 못할 수 있어요.')],
  src='<li><a href="https://cs.kakao.com/helps?service=8&category=94&locale=ko" rel="noopener" target="_blank">카카오톡 고객센터</a> · 대화 내용 내보내기</li>')

if __name__ == '__main__':
    print('wrote', G.page(P))
