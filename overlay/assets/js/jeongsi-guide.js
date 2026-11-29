/* 2027 정시모집요강 대학별 정리 — /ipsi/jeongsi-2027.html 대학 창의 '2027 요강 정리' 탭
   목록(IDX)은 백업 저장소 cokr_tools/tools/blog_to_site.py 가 채워요. */
(function(){
var IDX=/*IDX*/{"ajou":"아주대학교","catholic":"가톨릭대학교","cau":"중앙대학교","cnu":"충남대학교","dankook":"단국대학교","dongduk":"동덕여자대학교","dongguk":"동국대학교","duksung":"덕성여자대학교","ewha":"이화여자대학교","gachon":"가천대학교","hansung":"한성대학교","hanyang":"한양대학교","hongik":"홍익대학교","hufs":"한국외국어대학교","inha":"인하대학교","inu":"인천대학교","kau":"한국항공대학교","khu":"경희대학교","knu":"경북대학교","konkuk":"건국대학교","kookmin":"국민대학교","korea":"고려대학교","kw":"광운대학교","kyonggi":"경기대학교","mju":"명지대학교","pusan":"부산대학교","sejong":"세종대학교","seoultech":"서울과학기술대학교","skku":"성균관대학교","smu":"상명대학교","snu":"서울대학교","sogang":"서강대학교","sookmyung":"숙명여자대학교","ssu":"숭실대학교","sungshin":"성신여자대학교","swu":"서울여자대학교","syu":"삼육대학교","u0000004":"강원대학교(삼척캠퍼스)","u0000007":"경상국립대학교","u0000008":"국립공주대학교","u0000010":"국립금오공과대학교","u0000012":"국립목포해양대학교","u0000013":"국립부경대학교","u0000025":"전북대학교","u0000027":"제주대학교","u0000030":"충북대학교","u0000031":"한국교원대학교","u0000034":"국립한국교통대학교","u0000037":"한경국립대학교","u0000051":"강남대학교","u0000053":"건국대학교 글로컬캠퍼스","u0000061":"대구한의대학교","u0000062":"경성대학교","u0000068":"계명대학교","u0000070":"고려대학교(세종캠퍼스)","u0000079":"강서대학교","u0000080":"극동대학교","u0000081":"나사렛대학교","u0000097":"대진대학교","u0000107":"동의대학교","u0000121":"서경대학교","u0000129":"선문대학교","u0000131":"성결대학교","u0000132":"성공회대학교","u0000140":"수원대학교","u0000142":"순천향대학교","u0000147":"안양대학교","u0000150":"연세대학교(미래)","u0000151":"영남대학교","u0000156":"용인대학교","u0000159":"원광대학교","u0000161":"을지대학교","u0000168":"인천가톨릭대학교","u0000172":"조선대학교","u0000178":"백석대학교","uos":"서울시립대학교","yonsei":"연세대학교"}/*END*/;
var C={},L={};
function e(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function cell(v){return v==null||v===''?'-':e(v)}
function table(t){if(!t||!t.cols)return '';
 var h='<div class="tbl-wrap"><table class="tbl">'+(t.title?'<caption>'+e(t.title)+'</caption>':'')+'<thead><tr>'+t.cols.map(function(c){return '<th>'+e(c)+'</th>'}).join('')+'</tr></thead><tbody>';
 (t.rows||[]).forEach(function(r){h+='<tr>'+(Array.isArray(r)?r:[r]).map(function(c){return '<td>'+cell(c)+'</td>'}).join('')+'</tr>'});
 return h+'</tbody></table></div>'+(t.note?'<p class="tn">'+e(t.note)+'</p>':'')}
function src(s){var m=String(s).match(/^(.*?)\s*\(?\s*(https?:\/\/[^\s)]+)\s*\)?\s*$/);
 return m?'<li><a href="'+e(m[2])+'" target="_blank" rel="noopener">'+e(m[1]||m[2])+'</a></li>':'<li>'+e(s)+'</li>'}
function render(g){var h='<div class="jg-doc"><p class="jg-in">'+e(g.intro)+'</p>';
 g.sections.forEach(function(s){h+='<h3>'+e(s.h)+'</h3>'+(s.p||[]).map(function(p){return '<p>'+e(p)+'</p>'}).join('')+(s.tables||[]).map(table).join('')});
 if(g.result_table&&g.result_table.rows&&g.result_table.rows.length)h+='<details class="jg-rt"><summary>'+e(g.result_table.title||'2026학년도 정시 학과별 결과')+' ('+g.result_table.rows.length+'행)</summary>'+table({cols:g.result_table.cols,rows:g.result_table.rows,note:g.result_table.note})+'</details>';
 if(g.outro)h+='<p class="jg-out">'+e(g.outro)+'</p>';
 h+='<p class="tn">요강 원문을 정리한 참고 자료예요. 지원 전에는 대학 입학처의 최종 모집요강을 꼭 확인하세요.</p>';
 if(g.sources&&g.sources.length)h+='<h3>출처</h3><ul class="src">'+g.sources.map(src).join('')+'</ul>';
 return h+'</div>'}
window.JG={idx:IDX,has:function(id){return !!IDX[id]},
 html:function(id,done){if(C[id])return render(C[id]);
  if(!L[id])L[id]=fetch('/assets/data/jeongsi-guide/'+encodeURIComponent(id)+'.json?v=20261130').then(function(r){if(!r.ok)throw new Error(r.status);return r.json()}).then(function(g){C[id]=g;return g});
  L[id].then(function(){done&&done()}).catch(function(){L[id]=null;var b=document.getElementById('jDlgB');if(b&&b.querySelector('.jg-wait'))b.innerHTML='<p class="note">요강 정리를 불러오지 못했어요. 다시 시도해 주세요.</p>'});
  return '<p class="note jg-wait">요강 정리를 불러오는 중이에요…</p>'}};
})();
