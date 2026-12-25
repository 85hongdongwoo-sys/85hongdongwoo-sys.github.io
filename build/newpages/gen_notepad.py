# -*- coding: utf-8 -*-
"""온라인 메모장 — 자동저장·여러 메모·찾기바꾸기·다크/집중 모드. 전부 브라우저(localStorage)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G

BASE = """<style>
.np{--ink:#1E232E;--sub:#64697A;--line:#E5E7EF;--accent:#4F46E5;--accent2:#0EA5E9;--paper:#FDFDFB;--bar:#F6F7FB;font-family:inherit;color:var(--ink)}
.np,.np *{box-sizing:border-box}
.np-app{border:1px solid var(--line);border-radius:16px;overflow:hidden;box-shadow:0 2px 14px rgba(20,24,40,.06);background:#fff;margin:14px 0}
.np-bar{display:flex;align-items:center;gap:6px;flex-wrap:wrap;padding:9px 10px;background:var(--bar);border-bottom:1px solid var(--line)}
.np-btn{border:1px solid var(--line);background:#fff;border-radius:9px;padding:7px 11px;font-size:13px;font-weight:700;cursor:pointer;color:var(--ink);display:inline-flex;align-items:center;gap:5px;font-family:inherit}
.np-btn:hover{border-color:var(--accent);color:var(--accent)}
.np-btn.pri{background:linear-gradient(135deg,var(--accent),var(--accent2));color:#fff;border:0}
.np-stat{margin-left:auto;font-size:12px;color:var(--sub);font-variant-numeric:tabular-nums;white-space:nowrap}
.np-save{font-size:12px;color:#1F9D55;font-weight:700;white-space:nowrap}
.np-ta{width:100%;min-height:52vh;border:0;outline:0;resize:vertical;padding:20px;font-size:16px;line-height:1.8;font-family:'Pretendard',ui-sans-serif,system-ui,sans-serif;background:var(--paper);color:var(--ink)}
.np-find{display:none;gap:6px;flex-wrap:wrap;padding:9px 10px;background:#EEF0FF;border-bottom:1px solid var(--line)}
.np-find.on{display:flex}
.np-find input{border:1px solid var(--line);border-radius:8px;padding:7px 10px;font-size:13px;font-family:inherit;flex:1;min-width:110px}
.np-notes{display:none;padding:8px;background:#fff;border-bottom:1px solid var(--line);max-height:230px;overflow:auto}
.np-notes.on{display:block}
.np-note{display:flex;align-items:center;gap:8px;padding:9px 10px;border-radius:9px;cursor:pointer}
.np-note:hover{background:var(--bar)}
.np-note.cur{background:#EEF0FF}
.np-note .ti{flex:1;font-size:14px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.np-note .dt{font-size:11px;color:var(--sub);flex:none}
.np-note .del{border:0;background:none;color:#C0392B;cursor:pointer;font-size:14px;flex:none;padding:2px 6px}
.np.dark .np-app{background:#1A1D27;border-color:#2B303E}
.np.dark .np-bar,.np.dark .np-notes{background:#232735;border-color:#2B303E}
.np.dark .np-ta{background:#1A1D27;color:#E6E8F0}
.np.dark .np-btn{background:#2B303E;color:#E6E8F0;border-color:#3A4152}
.np.dark .np-note:hover{background:#2B303E}
.np.dark .np-note.cur{background:#2E2F57}
.np-app:fullscreen{border-radius:0;height:100vh;display:flex;flex-direction:column}
.np-app:fullscreen .np-ta{flex:1;min-height:0;font-size:18px;max-width:820px;margin:0 auto;width:100%}
</style>"""

tool_html = BASE + """<div class="np" id="np">
  <div class="np-app" id="npApp">
    <div class="np-bar">
      <button class="np-btn" id="npNotesBtn">🗂 메모목록</button>
      <button class="np-btn pri" id="npNew">+ 새 메모</button>
      <button class="np-btn" id="npFindBtn">🔍 찾기</button>
      <button class="np-btn" id="npDl">⬇ 저장</button>
      <button class="np-btn" id="npCopy">⧉ 복사</button>
      <button class="np-btn" id="npDark">🌙</button>
      <button class="np-btn" id="npFocus">⛶ 집중</button>
      <span class="np-save" id="npSaved"></span>
      <span class="np-stat" id="npStat">0단어</span>
    </div>
    <div class="np-notes" id="npNotes"></div>
    <div class="np-find" id="npFind">
      <input id="npFindIn" placeholder="찾을 내용…">
      <input id="npReplIn" placeholder="바꿀 내용…">
      <button class="np-btn" id="npReplOne">바꾸기</button>
      <button class="np-btn pri" id="npReplAll">모두</button>
      <button class="np-btn" id="npFindClose">✕</button>
    </div>
    <textarea class="np-ta" id="npTa" spellcheck="true" placeholder="여기에 입력하세요… 이 브라우저에 자동으로 저장됩니다."></textarea>
  </div>
</div>"""

tool_js = r"""<script>
(function(){
  var $=function(i){return document.getElementById(i)};
  var KEY='hl_np_notes', CUR='hl_np_cur', DK='hl_np_dark';
  var ta=$('npTa'), notes=[], curId=null, saveT=null;
  function load(){ try{notes=JSON.parse(localStorage.getItem(KEY)||'[]')||[];}catch(e){notes=[];} curId=localStorage.getItem(CUR);
    if(!notes.length){ var n=newNote(); notes=[n]; curId=n.id; }
    if(!notes.some(function(n){return n.id===curId})) curId=notes[0].id;
  }
  function persist(){ try{localStorage.setItem(KEY,JSON.stringify(notes)); localStorage.setItem(CUR,curId);}catch(e){} }
  function uid(){ return 'n'+Date.now()+Math.random().toString(36).slice(2,6); }
  function newNote(){ return {id:uid(), body:'', updated:Date.now()}; }
  function cur(){ return notes.filter(function(n){return n.id===curId})[0]; }
  function titleOf(n){ var t=(n.body||'').split('\n').find(function(l){return l.trim();})||'제목 없음'; return t.trim().slice(0,40); }
  function rel(ts){ var s=Math.round((Date.now()-ts)/1000); if(s<5)return'방금'; if(s<60)return s+'초 전'; var m=Math.round(s/60); if(m<60)return m+'분 전'; var h=Math.round(m/60); if(h<24)return h+'시간 전'; return new Date(ts).toLocaleDateString(); }
  function stats(){
    var v=ta.value, words=(v.trim().match(/\S+/g)||[]).length, chars=v.length, lines=v?v.split('\n').length:0, mins=Math.max(1,Math.round(words/300));
    $('npStat').textContent=words.toLocaleString()+'단어 · '+chars.toLocaleString()+'자 · '+lines+'줄 · 약 '+mins+'분 읽기';
  }
  function render(){ ta.value=(cur()||{}).body||''; stats(); renderNotes(); }
  function renderNotes(){
    $('npNotes').innerHTML=notes.slice().sort(function(a,b){return b.updated-a.updated}).map(function(n){
      return '<div class="np-note'+(n.id===curId?' cur':'')+'" data-id="'+n.id+'"><span class="ti">'+esc(titleOf(n))+'</span><span class="dt">'+rel(n.updated)+'</span><button class="del" data-del="'+n.id+'" title="삭제">🗑</button></div>';
    }).join('');
  }
  function esc(s){return String(s).replace(/[<>&]/g,function(c){return{'<':'&lt;','>':'&gt;','&':'&amp;'}[c]})}
  function saved(){ $('npSaved').textContent='저장됨 ✓'; setTimeout(function(){$('npSaved').textContent='';},1400); }
  ta.addEventListener('input',function(){
    var c=cur(); if(!c)return; c.body=ta.value; c.updated=Date.now(); stats();
    clearTimeout(saveT); saveT=setTimeout(function(){persist();saved();renderNotes();},400);
  });
  $('npNew').addEventListener('click',function(){ var n=newNote(); notes.push(n); curId=n.id; persist(); render(); $('npNotes').classList.remove('on'); ta.focus(); });
  $('npNotesBtn').addEventListener('click',function(){ renderNotes(); $('npNotes').classList.toggle('on'); });
  $('npNotes').addEventListener('click',function(e){
    var del=e.target.getAttribute('data-del'); if(del){ e.stopPropagation(); notes=notes.filter(function(n){return n.id!==del}); if(!notes.length)notes=[newNote()]; if(curId===del)curId=notes[0].id; persist(); render(); return; }
    var row=e.target.closest('.np-note'); if(row){ curId=row.getAttribute('data-id'); persist(); render(); $('npNotes').classList.remove('on'); ta.focus(); }
  });
  $('npFindBtn').addEventListener('click',function(){ $('npFind').classList.toggle('on'); if($('npFind').classList.contains('on'))$('npFindIn').focus(); });
  $('npFindClose').addEventListener('click',function(){ $('npFind').classList.remove('on'); });
  function doReplace(all){
    var f=$('npFindIn').value; if(!f)return; var r=$('npReplIn').value; var v=ta.value;
    if(all){ ta.value=v.split(f).join(r); } else { var i=v.indexOf(f); if(i>=0) ta.value=v.slice(0,i)+r+v.slice(i+f.length); }
    ta.dispatchEvent(new Event('input'));
  }
  $('npReplOne').addEventListener('click',function(){doReplace(false)});
  $('npReplAll').addEventListener('click',function(){doReplace(true)});
  $('npDl').addEventListener('click',function(){
    var name=(titleOf(cur())||'메모').replace(/[\\/:*?"<>|]/g,'').slice(0,40)||'메모';
    var blob=new Blob([ta.value],{type:'text/plain;charset=utf-8'});
    var a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download=name+'.txt'; a.click();
  });
  $('npCopy').addEventListener('click',function(){ (navigator.clipboard?navigator.clipboard.writeText(ta.value):Promise.reject()).then(function(){$('npSaved').textContent='복사됨 ✓';setTimeout(function(){$('npSaved').textContent='';},1200);}).catch(function(){ta.select();document.execCommand('copy');}); });
  function setDark(on){ $('np').classList.toggle('dark',on); $('npDark').textContent=on?'☀️':'🌙'; try{localStorage.setItem(DK,on?'1':'');}catch(e){} }
  $('npDark').addEventListener('click',function(){ setDark(!$('np').classList.contains('dark')); });
  $('npFocus').addEventListener('click',function(){ var el=$('npApp'); if(!document.fullscreenElement){(el.requestFullscreen||el.webkitRequestFullscreen).call(el)} else {document.exitFullscreen()} });
  function flush(){ var c=cur(); if(c){c.body=ta.value;c.updated=Date.now();} persist(); }
  document.addEventListener('keydown',function(e){ if((e.ctrlKey||e.metaKey)&&e.key==='s'){e.preventDefault();flush();saved();} });
  window.addEventListener('beforeunload',flush);
  document.addEventListener('visibilitychange',function(){ if(document.visibilityState==='hidden')flush(); });
  load(); try{ if(localStorage.getItem(DK))setDark(true); }catch(e){}
  render();
})();
</script>"""

P = dict(slug='online-notepad', url='/life/online-notepad.html', sec=('생활·행정','/life/'),
  nosafe=True, crumb3=' › 메모',
  warn='메모는 서버로 전송되지 않고 내 브라우저(이 기기)에만 저장돼요. 브라우저 데이터를 지우면 사라지니, 중요한 내용은 .txt로 저장해 두세요.',
  name='온라인 메모장 (자동저장·여러 메모)',
  h1='<b>온라인 메모장</b>',
  lead='입력하는 대로 자동 저장되는 무료 웹 메모장이에요. 여러 개의 메모를 저장·전환하고, 찾기·바꾸기, 다크 모드, 집중(전체화면) 모드, .txt 저장까지. 설치·가입 없이, 전부 내 브라우저 안에서.',
  desc='자동 저장되는 무료 온라인 메모장. 여러 개의 메모 저장·전환, 찾기/바꾸기, 글자수·단어수, 다크 모드, 집중 모드, 텍스트 파일 저장까지. 설치·가입 없이 브라우저에서 바로, 메모는 서버로 전송되지 않고 내 기기에만 저장돼요.',
  tool=(tool_html, tool_js),
  body=[('이 메모장이 더 나은 점','<ul><li><b>자동 저장</b> — 한 글자 칠 때마다 브라우저에 저장돼, 탭을 닫거나 인터넷이 끊겨도 사라지지 않아요.</li><li><b>여러 개의 메모</b> — 하나의 공책이 아니라, 메모를 여러 개 만들어 전환하며 쓸 수 있어요.</li><li><b>찾기·바꾸기</b> — 특정 단어를 찾거나 한 번에 모두 바꿔요.</li><li><b>실시간 글자수</b> — 단어·글자·줄·읽기 시간이 입력하는 대로 표시돼요.</li><li><b>다크·집중 모드</b> — 눈이 편한 다크 테마와, 방해 없는 전체화면 집중 모드.</li><li><b>저장·복사</b> — 메모를 <b>.txt</b> 파일로 내려받거나 한 번에 복사.</li></ul>'),
    ('내 메모는 안전한가요 (프라이버시)','<p>메모는 기기 밖으로 나가지 않아요. 서버가 아니라 <b>내 브라우저 저장소(localStorage)</b>에만 저장되고, 계정도 업로드도 없습니다. 그래서 페이지를 한 번 연 뒤에는 인터넷을 꺼도 쓸 수 있어요. 대신 메모는 <b>이 브라우저·이 기기</b>에만 있으니, 브라우저 데이터를 지우거나 다른 기기로 옮기면 사라져요 — 중요한 내용은 <b>.txt로 저장</b>해 두세요.</p>'),
    ('이럴 때 편해요','<ul><li><b>임시 메모장</b> — 무거운 앱 열지 않고 텍스트를 붙여넣고·정리하고·복사</li><li><b>초안 쓰기</b> — 메시지·게시글·이메일을 방해 없이 쓰고 복사</li><li><b>할 일·공부 메모</b> — 적어두면 내일도 그대로 남아 있어요</li><li><b>서식 제거</b> — 서식 있는 글을 붙여넣고 깔끔한 일반 텍스트로 복사</li></ul>')],
  faq=[('메모가 자동으로 저장되나요?','네. 바뀔 때마다 브라우저 저장소에 자동 저장돼서, 탭을 닫았다 다시 열어도 그대로 있어요.'),
    ('메모는 안전한가요?','네. 메모는 내 브라우저에만 저장되고 서버로 업로드되지 않아요. 단, 브라우저 데이터를 지우면 사라집니다.'),
    ('메모를 여러 개 만들 수 있나요?','네. 새 메모를 여러 개 만들어 전환하고, 필요 없는 메모는 삭제할 수 있어요.'),
    ('내일도 메모가 남아 있나요?','네, 같은 브라우저·같은 기기라면 남아 있어요. 오래 보관하려면 .txt로 저장해 두세요.'),
    ('무료인가요?','네. 완전 무료이고 가입도 필요 없으며, 전부 브라우저에서 동작해요.')],
  src='<li>메모는 브라우저 저장소(localStorage)에만 보관되며 어디에도 전송되지 않습니다.</li>')

if __name__ == '__main__':
    print('wrote', G.page(P))
