#!/usr/bin/env python3
"""학점 계산(/study/gpa.html) 보강 — 2027-01-02
경쟁(각종 학점계산기·학점 변환기·학점은행제 플래너) 대비 더한 것:
 누적 평점(학기별 기록 + 이번 학기 넣기), 목표 평점까지 남은 학기 평균, 만점 변환(4.5↔4.3↔4.0↔100점),
 성적 붙여넣기(포털 성적표 복사 → 과목 자동 채우기), 등급별 학점 분포, 졸업·학위 이수 학점 진행률(학점은행제 학사·전문학사 기준 포함).
검색어(네이버, 2027-01): 학점계산기 135,800 / 학점계산 11,680 / 학점변환기 3,190 / 학점백분위환산 1,410 / 학점은행제학점인정 770 /
 전공학점계산기 740 / 학점백분율계산기 560 / 학점환산 530 / 학점변환 310 / 전문학사학점 270."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

SUBS = [
    ('<option value="4.3">4.3 만점</option>', '<option value="4.3">4.3 만점</option><option value="4.0">4.0 만점</option>'),
    ("function T(){return $('#scale').value==='4.3'?G43:G45}", "var G40={'A+':4.0,'A0':4.0,'B+':3.5,'B0':3.0,'C+':2.5,'C0':2.0,'D+':1.5,'D0':1.0,'F':0,'P':null,'NP':null};function T(){var v=$('#scale').value;return v==='4.3'?G43:v==='4.0'?G40:G45}"),
    ("if(v==null||r[2]==='NP')return;", "if(v==null||r[2]==='NP')return;if(r[2]==='F'&&window.GPA_NOF)return;"),
    ('<td><button class="btn xs ghost" type="button" data-del="\'+i+\'">삭제</button></td></tr>\'', '<td><button class="btn xs ghost" type="button" data-del="\'+i+\'" aria-label="삭제" title="삭제">✕</button></td></tr>\''),
    ("$('#add').onclick=function(){rows.push(['',3,'A0',0,1]);draw()};",
     "window.GPA={rows:function(){return rows},set:function(r){rows=r;draw()},T:T,avg:avg};$('#add').onclick=function(){rows.push(['',3,'A0',0,1]);draw()};"),
    (" HL.store.set('gpa:rows',rows);HL.store.set('gpa:sc',$('#scale').value)}",
     " HL.store.set('gpa:rows',rows);HL.store.set('gpa:sc',$('#scale').value);document.dispatchEvent(new Event('gpa'))}"),
]

HTML = r'''
<div class="gx">
<style>
.gx{margin-top:14px;border-top:1px dashed #dfe3ee;padding-top:10px}
.gx-h{font-size:15px;font-weight:600;margin:16px 0 8px;color:#2b2f55}
.gx-t{width:100%;border-collapse:collapse;font-size:14px}
.gx-t th,.gx-t td{border-bottom:1px solid #eef0f6;padding:5px 6px;text-align:left}
.gx-t input{width:100%;min-width:0;padding-left:6px!important;padding-right:4px!important}
.gx-t td.n{width:84px}.gx-t td.x{width:44px}
.gx-row{display:flex;gap:8px;flex-wrap:wrap;align-items:flex-end}
.gx-row .f{flex:1;min-width:120px;margin:0}
.gx-res{background:#f4f5ff;border-radius:12px;padding:10px 14px;font-size:14.5px;line-height:1.7;margin-top:8px;color:#2b2f55}
.gx-res b{font-weight:600}
.gx-conv{display:grid;grid-template-columns:repeat(5,1fr);gap:8px}
.gx-conv div{background:#f6f7fc;border-radius:10px;padding:8px 10px}
.gx-conv small{display:block;color:#667;font-size:12.5px}.gx-conv b{font-size:17px;font-weight:600;color:#2b2f55}
.gx-dist{display:flex;align-items:flex-end;gap:6px;height:110px;padding:6px 0;border-bottom:1px solid #e3e6f3}
.gx-dist div{flex:1;text-align:center;font-size:12px;color:#556;display:flex;flex-direction:column;justify-content:flex-end;height:100%}
.gx-dist i{display:block;background:#8b93e8;border-radius:5px 5px 0 0;min-height:2px;margin-top:2px}
.gx-bar{height:10px;background:#e6e8f7;border-radius:5px;overflow:hidden;margin:4px 0 10px}.gx-bar i{display:block;height:100%;background:#6f78de}
textarea#gxPaste{width:100%;font-size:14px}
#tbl{table-layout:fixed;width:100%}#tbl input,#tbl select{min-width:0;width:100%;padding-left:6px;padding-right:4px}
#tbl th:nth-child(1),#tbl td:nth-child(1){width:40px}#tbl th:nth-child(3),#tbl td:nth-child(3){width:62px!important}#tbl th:nth-child(4),#tbl td:nth-child(4){width:74px!important}#tbl th:nth-child(5),#tbl td:nth-child(5){width:46px!important}#tbl th:nth-child(6),#tbl td:nth-child(6){width:42px}
@media(max-width:560px){#tbl th,#tbl td{padding-left:3px;padding-right:3px}#tbl th:nth-child(1),#tbl td:nth-child(1){width:30px}#tbl th:nth-child(3),#tbl td:nth-child(3){width:50px!important}#tbl th:nth-child(4),#tbl td:nth-child(4){width:64px!important}#tbl th:nth-child(5),#tbl td:nth-child(5){width:36px!important}#tbl th:nth-child(6),#tbl td:nth-child(6){width:38px}#tbl td:nth-child(6) .btn{padding:4px 8px;min-width:0}#tbl input[type=number]{padding-left:4px;padding-right:0}
.gx-t td.n{width:54px}.gx-t td.n+td.n{width:72px}.gx-t td.x{width:34px}.gx-t th,.gx-t td{padding-left:3px;padding-right:3px}}
@media(max-width:560px){.gx-conv{grid-template-columns:repeat(2,1fr)}}
</style>
<div class="gx-h">성적표 붙여넣기 <span class="note" style="font-weight:400">— 학교 포털 성적 화면을 복사해 넣으면 과목이 채워져요</span></div>
<textarea id="gxPaste" rows="3" placeholder="예)&#10;자료구조 3 A+&#10;대학영어 2 B0&#10;교양체육 1 P"></textarea>
<div class="btns" style="margin-top:6px"><button class="btn ghost sm" type="button" id="gxParse">과목 채우기</button><label class="chk"><input type="checkbox" id="gxAppend">지금 목록에 이어 붙이기</label></div>
<p class="note" id="gxPSt"></p>
<div class="gx-res" id="gxSub" style="margin-top:6px"></div>
<label class="chk" style="margin-top:6px"><input type="checkbox" id="gxNoF">F 과목은 평점에서 빼고 보기 (재수강·삭제 예정일 때)</label>
<div class="gx-h">만점 변환 <span class="note" style="font-weight:400">— 지금 평균 평점 기준, 비례 환산</span></div>
<div class="gx-conv" id="gxConv"></div>
<div class="gx-h">등급별 학점 분포</div>
<div class="gx-dist" id="gxDist"></div>
<div class="gx-h">누적 평점 <span class="note" style="font-weight:400">— 지난 학기 기록을 넣으면 전체 평점을 계산해요</span></div>
<table class="gx-t" id="gxSem"><thead><tr><th>학기</th><th>반영 학점</th><th>평점</th><th></th></tr></thead><tbody></tbody></table>
<div class="btns" style="margin-top:6px"><button class="btn ghost sm" type="button" id="gxAddSem">+ 학기 추가</button><button class="btn sm" type="button" id="gxPutCur">이번 학기 성적 넣기</button></div>
<div class="gx-res" id="gxCum">-</div>
<div class="gx-h">목표 평점까지</div>
<div class="gx-row"><div class="f"><label for="gxGoal">목표 누적 평점</label><input id="gxGoal" type="number" step="0.01" value="4.0"></div><div class="f"><label for="gxLeft">앞으로 들을 학점</label><input id="gxLeft" type="number" step="1" value="18"></div></div>
<div class="gx-res" id="gxNeed">-</div>
<div class="gx-h">졸업·학위 이수 학점 <span class="note" style="font-weight:400">— 학교 기준을 넣거나 학점은행제 기준을 골라요</span></div>
<div class="gx-row"><div class="f"><label for="gxPre">기준</label><select id="gxPre"><option value="">직접 입력</option><option value="130,60,30">4년제 예시 (130·전공 60·교양 30)</option><option value="140,60,30">학점은행제 학사 (140·전공 60·교양 30)</option><option value="80,45,15">학점은행제 전문학사 2년 (80·45·15)</option><option value="120,54,21">학점은행제 전문학사 3년 (120·54·21)</option></select></div>
<div class="f"><label for="gxTot">졸업 학점</label><input id="gxTot" type="number" value="130"></div><div class="f"><label for="gxMaj">전공</label><input id="gxMaj" type="number" value="60"></div><div class="f"><label for="gxGen">교양</label><input id="gxGen" type="number" value="30"></div></div>
<div class="gx-row" style="margin-top:8px"><div class="f"><label for="gxDoneT">지금까지 딴 학점(전체)</label><input id="gxDoneT" type="number" value="0"></div><div class="f"><label for="gxDoneM">그중 전공</label><input id="gxDoneM" type="number" value="0"></div><div class="f"><label for="gxDoneG">그중 교양</label><input id="gxDoneG" type="number" value="0"></div></div>
<div class="btns" style="margin-top:6px"><button class="btn ghost sm" type="button" id="gxFill">누적 기록·이번 학기로 채우기</button></div>
<div id="gxGrad" style="margin-top:6px"></div>
</div>
'''

JS = r'''<script>
(function(){var $=HL.$;if(!window.GPA)return;
function f2(x){return (Math.floor(x*100+1e-9)/100).toFixed(2)}
function max(){return +$('#scale').value}
/* 붙여넣기 */
$('#gxParse').onclick=function(){var t=GPA.T(),keys=Object.keys(t),out=[],skip=0;
 $('#gxPaste').value.split(/\n/).forEach(function(l){l=l.replace(/\t/g,' ').trim();if(!l)return;
  var g=l.match(/(?:^|\s)(A\+|A0|A-|A|B\+|B0|B-|B|C\+|C0|C-|C|D\+|D0|D-|D|F|P|NP|Pass|S|U)(?=\s|$)/i),c=l.match(/(?:^|\s)(\d(?:\.\d)?)(?=\s|$)/);
  if(!g||!c){skip++;return}var gr=g[1].toUpperCase();if(gr==='PASS'||gr==='S')gr='P';if(gr==='U')gr='NP';if(/^[ABCD]$/.test(gr))gr+='0';if(!(gr in t))gr=gr.replace('-','0');
  var name=l.replace(g[0],' ').replace(c[0],' ').replace(/\b[A-Z]{2,}\d{3,}\b/g,'').replace(/\s+(전공|교양|필수|선택|전필|전선|교필|교선)\b/g,function(m){return m}).trim();
  var maj=/(^|\s)(전공필수|전공선택|전공|전필|전선)(\s|$)/.test(l)?1:0;name=(' '+name+' ').replace(/\s(전공필수|전공선택|교양필수|교양선택|전필|전선|교필|교선|전공|교양)(?=\s)/g,' ').replace(/\s+/g,' ').trim();
  out.push([name.slice(0,30)||'과목',+c[1],gr,maj,1])});
 if(!out.length){$('#gxPSt').textContent='과목을 찾지 못했어요. 한 줄에 “과목명 학점 성적”처럼 넣어 주세요.';return}
 GPA.set(($('#gxAppend').checked?GPA.rows():[]).concat(out));$('#gxPSt').textContent=out.length+'과목을 채웠어요'+(skip?' · 읽지 못한 줄 '+skip+'개':'')+'. 전공 여부를 확인해 주세요.'};
/* 변환·분포 */
function conv(){var a=GPA.avg(function(){return 1}),m=max();if(a==null){$('#gxConv').innerHTML='<div>성적을 넣으면 보여요</div>';return}
 var r=a/m,C=[['4.5 만점',r*4.5],['4.3 만점',r*4.3],['4.0 만점',r*4.0],['5.0 만점',r*5],['100점 만점',r*100]];
 $('#gxConv').innerHTML=C.map(function(x){return'<div><small>'+x[0]+'</small><b>'+(x[0]==='100점 만점'?x[1].toFixed(1):f2(x[1]))+'</b></div>'}).join('')}
function dist(){var t=GPA.T(),D={};GPA.rows().forEach(function(r){if(!r[4])return;var k=r[2].replace(/[+0-]$/,'')||r[2];if(r[2]==='NP')k='NP';D[k]=(D[k]||0)+(+r[1]||0)});
 var K=['A','B','C','D','F','P','NP'].filter(function(k){return D[k]}),mx=Math.max.apply(null,K.map(function(k){return D[k]}).concat([1]));
 $('#gxDist').innerHTML=K.length?K.map(function(k){return'<div>'+D[k]+'학점<i style="height:'+(D[k]/mx*80)+'px"></i>'+k+'</div>'}).join(''):'<div>-</div>'}
/* 누적 */
var SEM=HL.store.get('gpa:sems',[['2025-1학기',18,'3.85'],['2025-2학기',19,'4.02']]);
function cur(){var t=GPA.T(),c=0;GPA.rows().forEach(function(r){if(r[4]&&t[r[2]]!=null&&r[2]!=='NP')c+=(+r[1]||0)});return[$('#sem').value||'이번 학기',c,GPA.avg(function(){return 1})]}
function sem(){$('#gxSem tbody').innerHTML=SEM.map(function(s,i){return'<tr><td><input data-s="'+i+'" data-k="0" value="'+HL.esc(s[0])+'"></td><td class="n"><input type="number" data-s="'+i+'" data-k="1" value="'+s[1]+'"></td><td class="n"><input type="number" step="0.01" data-s="'+i+'" data-k="2" value="'+s[2]+'"></td><td class="x"><button class="btn xs ghost" type="button" data-sd="'+i+'" aria-label="삭제">✕</button></td></tr>'}).join('');cum()}
$('#gxSem').addEventListener('input',function(e){var el=e.target;if(el.dataset.s==null)return;SEM[+el.dataset.s][+el.dataset.k]=el.dataset.k==='0'?el.value:el.value;cum()});
$('#gxSem').addEventListener('click',function(e){var b=e.target.closest('[data-sd]');if(b){SEM.splice(+b.dataset.sd,1);sem()}});
$('#gxAddSem').onclick=function(){SEM.push(['',18,'']);sem()};
$('#gxPutCur').onclick=function(){var c=cur();if(c[2]==null){HL.toast('이번 학기 성적을 먼저 넣어 주세요');return}var i=SEM.findIndex(function(s){return s[0]===c[0]});var row=[c[0],c[1],f2(c[2])];if(i>=0)SEM[i]=row;else SEM.push(row);sem();HL.toast(c[0]+' 성적을 누적에 넣었어요')};
function tot(){var s=0,c=0;SEM.forEach(function(x){var cr=+x[1],g=parseFloat(x[2]);if(cr>0&&!isNaN(g)){s+=cr*g;c+=cr}});return[c,c?s/c:null]}
function cum(){HL.store.set('gpa:sems',SEM);var T=tot();$('#gxCum').innerHTML=T[1]==null?'학기별 평점과 학점을 넣어 주세요':'누적 평점 <b>'+f2(T[1])+'</b> / '+max()+' · 평점 반영 '+T[0]+'학점 · '+SEM.length+'개 학기 (백분율 환산 '+(T[1]/max()*100).toFixed(1)+'점)';need()}
function need(){var T=tot(),g=+$('#gxGoal').value,l=+$('#gxLeft').value,m=max();HL.store.set('gpa:goal',[$('#gxGoal').value,$('#gxLeft').value]);
 if(T[1]==null||!(l>0)||!(g>0)){$('#gxNeed').textContent='누적 평점과 남은 학점을 넣어 주세요';return}
 var n=(g*(T[0]+l)-T[1]*T[0])/l;
 $('#gxNeed').innerHTML=n<=0?'지금 누적만으로도 목표 '+g+'를 넘어요.':n>m?'남은 '+l+'학점을 모두 만점('+m+')으로 받아도 목표 '+g+'에 닿지 않아요. 최대 <b>'+f2((T[1]*T[0]+m*l)/(T[0]+l))+'</b>까지 올릴 수 있어요.':'남은 '+l+'학점에서 평균 <b>'+f2(Math.ceil(n*100-1e-9)/100)+'</b> 이상 받으면 누적 '+(+g).toFixed(2)+'이 돼요.'}
['gxGoal','gxLeft'].forEach(function(i){$('#'+i).addEventListener('input',need)});var GL=HL.store.get('gpa:goal',null);if(GL){$('#gxGoal').value=GL[0];$('#gxLeft').value=GL[1]}
/* 졸업 학점 */
var GR=HL.store.get('gpa:grad',null);if(GR)['gxTot','gxMaj','gxGen','gxDoneT','gxDoneM','gxDoneG'].forEach(function(k,i){$('#'+k).value=GR[i]});
$('#gxPre').onchange=function(){if(!this.value)return;var v=this.value.split(',');$('#gxTot').value=v[0];$('#gxMaj').value=v[1];$('#gxGen').value=v[2];grad()};
$('#gxFill').onclick=function(){var t=GPA.T(),c=0,mj=0,gn=0;GPA.rows().forEach(function(r){if(!r[4]||r[2]==='F'||r[2]==='NP')return;var v=+r[1]||0;c+=v;if(r[3])mj+=v;else gn+=v});var T=tot();
 var inSem=SEM.some(function(s){return s[0]===($('#sem').value||'')});$('#gxDoneT').value=T[0]+(inSem?0:c);if(!+$('#gxDoneM').value)$('#gxDoneM').value=mj;if(!+$('#gxDoneG').value)$('#gxDoneG').value=gn;grad();HL.toast('누적 학점으로 채웠어요. 전공·교양은 확인해 주세요')};
function grad(){var V=['gxTot','gxMaj','gxGen','gxDoneT','gxDoneM','gxDoneG'].map(function(k){return +$('#'+k).value||0});HL.store.set('gpa:grad',V);
 var L=[['전체',V[3],V[0]],['전공',V[4],V[1]],['교양',V[5],V[2]]];
 $('#gxGrad').innerHTML=L.map(function(x){var p=x[2]?Math.min(100,x[1]/x[2]*100):0,r=Math.max(0,x[2]-x[1]);return'<div style="font-size:14px;display:flex;justify-content:space-between"><span>'+x[0]+' '+x[1]+' / '+x[2]+'학점</span><span>'+(r?'남은 '+r+'학점':'다 채웠어요 ✓')+'</span></div><div class="gx-bar"><i style="width:'+p.toFixed(1)+'%"></i></div>'}).join('')+(V[0]>V[3]?'<p class="note">한 학기 18학점씩 들으면 약 '+Math.ceil((V[0]-V[3])/18)+'학기가 더 필요해요.</p>':'')}
['gxTot','gxMaj','gxGen','gxDoneT','gxDoneM','gxDoneG'].forEach(function(k){$('#'+k).addEventListener('input',grad)});
function sub(){var t=GPA.T(),g=GPA.avg(function(r){return !r[3]}),tot=0,got=0;GPA.rows().forEach(function(r){if(!r[4])return;var c=+r[1]||0;tot+=c;if(r[2]!=='F'&&r[2]!=='NP')got+=c});
 $('#gxSub').innerHTML='교양 평점 <b>'+(g==null?'-':f2(g))+'</b> · 신청 '+tot+'학점 중 취득 '+got+'학점 (취득률 '+(tot?(got/tot*100).toFixed(1):'-')+'%)'}
$('#gxNoF').onchange=function(){window.GPA_NOF=this.checked;GPA.set(GPA.rows())};
document.addEventListener('gpa',function(){conv();dist();sub()});sub();$('#scale').addEventListener('change',function(){cum()});
conv();dist();sem();grad();
})();
</script>'''

BODY = [
('학점 계산, 이렇게 하면 1분이면 끝나요',
 '<p>이번 학기 과목을 표에 넣으면 평균 평점, 전공 평점, 이수 학점, 백분율이 바로 나와요. 과목이 많으면 한 줄씩 적지 말고 <b>성적표 붙여넣기</b>를 쓰세요. 학교 포털(종합정보시스템)의 성적 조회 화면에서 표를 드래그해 복사한 뒤 붙여 넣고 ‘과목 채우기’를 누르면, 줄마다 과목명·학점·성적을 찾아 표를 채워 줘요. ‘전공’, ‘전필’, ‘전선’ 같은 말이 있는 줄은 전공으로 자동 체크돼요.</p>'
 '<ol><li>만점(4.5 또는 4.3)을 학교에 맞게 고르기</li><li>과목명·학점·성적 넣기(또는 붙여넣기)</li><li>전공 과목은 ‘전공’ 칸 체크 — 전공 평점이 따로 계산돼요</li><li>‘이번 학기 성적 넣기’를 눌러 누적 평점에 더하기</li></ol>'
 '<p>입력한 내용은 이 기기 브라우저에 저장돼서 다음 학기에 다시 열어도 그대로 있어요. ‘엑셀 성적표 받기’를 누르면 수식이 들어간 성적표 파일로 내려받을 수 있어요.</p>'),
('누적 평점 계산 — 학기별 평점을 그냥 평균 내면 틀려요',
 '<p>누적 평점은 학기 평점을 단순히 더해서 나누는 게 아니라 <b>학점 수로 가중 평균</b>해야 정확해요. 예를 들어 1학기 12학점 4.0, 2학기 21학점 3.0이면 단순 평균은 3.5지만, 실제 누적은 (12×4.0 + 21×3.0) ÷ 33 = 3.36이에요. 학점을 많이 들은 학기가 더 크게 반영되기 때문이에요.</p>'
 '<p>‘누적 평점’ 표에 학기마다 <b>평점 반영 학점</b>과 평점을 넣으면 자동으로 가중 평균을 내요. 평점 반영 학점은 P/NP(패스) 과목처럼 평점에 들어가지 않는 학점을 뺀 숫자예요. 성적표에 ‘신청학점’, ‘취득학점’, ‘평점 계산 학점(GPA 학점)’이 따로 나오면 마지막 것을 넣으세요. F 과목은 학교마다 평점 반영 학점에 포함하기도 하고 빼기도 해요.</p>'),
('목표 학점 계산 — 남은 학기에 몇 점을 받아야 할까',
 '<p>“졸업까지 누적 3.5를 만들려면 앞으로 평균 몇 점을 받아야 하지?”가 궁금할 때 ‘목표 평점까지’에 목표 누적 평점과 앞으로 들을 학점을 넣으세요. 계산식은 (목표 × 전체 학점 − 지금 누적 × 지금 학점) ÷ 남은 학점이에요. 남은 학점을 모두 만점으로 받아도 안 되는 목표라면, 최대로 올릴 수 있는 누적 평점도 함께 알려 줘요.</p>'
 '<p>학기가 지날수록 누적 학점이 커져서 한 학기 성적이 누적을 움직이는 힘은 줄어들어요. 그래서 1·2학년 때 평점을 관리하는 것이 취업·장학금·대학원에 유리하고, 고학년에서 평점을 크게 올리려면 재수강을 함께 고려하는 경우가 많아요.</p>'),
('학점 변환 — 4.5 만점 ↔ 4.3 만점 ↔ 4.0 ↔ 100점',
 '<p>‘만점 변환’은 지금 평균 평점을 만점 비율로 바꿔서 4.5·4.3·4.0·100점 만점 값을 동시에 보여 줘요. 예를 들어 4.5 만점 3.8은 비율 84.4%라서 4.3 만점 3.63, 4.0 만점 3.38, 100점 만점 84.4점이에요.</p>'
 '<table class="tbl"><thead><tr><th>4.5 만점</th><th>4.3 만점</th><th>4.0 만점</th><th>100점</th></tr></thead><tbody>'
 '<tr><td>4.5</td><td>4.30</td><td>4.00</td><td>100.0</td></tr><tr><td>4.0</td><td>3.82</td><td>3.56</td><td>88.9</td></tr>'
 '<tr><td>3.5</td><td>3.34</td><td>3.11</td><td>77.8</td></tr><tr><td>3.0</td><td>2.87</td><td>2.67</td><td>66.7</td></tr></tbody></table>'
 '<p>이 값은 단순 비례 환산이에요. 기업·대학원 지원서에서 <b>학교가 정한 백분위 환산표</b>를 요구하면 그 표를 따라야 해요. 학교마다 평점을 백분율로 바꾸는 자체 공식이나 환산표가 있어서, 같은 평점이라도 비례 환산과 몇 점씩 차이 나는 경우가 많아요. 성적증명서 뒷면이나 학사 규정에서 확인하세요. 미국 대학원처럼 4.0 환산을 요구하면 WES 같은 기관이 과목별로 다시 계산하기도 해요.</p>'),
('전공 학점 계산과 등급 분포',
 '<p>전공 평점은 ‘전공’에 체크한 과목만 따로 평균 낸 숫자예요. 취업·편입·대학원 서류에서 전공 평점을 따로 묻는 경우가 많아서, 전체 평점과 함께 정리해 두면 좋아요. ‘등급별 학점 분포’ 막대는 A·B·C·D·F·P가 각각 몇 학점인지 보여 줘서, 어느 등급이 평점을 끌어내리는지 한눈에 알 수 있어요.</p>'
 '<p>재수강을 생각 중이라면 해당 과목 성적을 바꿔 보면서 평점이 얼마나 오르는지 미리 계산해 보세요. 대부분 학교는 재수강 성적 상한(예: A0, B+)이 있으니 학사 규정의 상한 등급으로 넣는 게 정확해요.</p>'),
('4.5 만점·4.3 만점 등급별 점수표',
 '<table class="tbl"><thead><tr><th>등급</th><th>4.5 만점</th><th>4.3 만점</th></tr></thead><tbody>'
 '<tr><td>A+</td><td>4.5</td><td>4.3</td></tr><tr><td>A0</td><td>4.0</td><td>4.0</td></tr><tr><td>A-</td><td>-</td><td>3.7</td></tr>'
 '<tr><td>B+</td><td>3.5</td><td>3.3</td></tr><tr><td>B0</td><td>3.0</td><td>3.0</td></tr><tr><td>B-</td><td>-</td><td>2.7</td></tr>'
 '<tr><td>C+</td><td>2.5</td><td>2.3</td></tr><tr><td>C0</td><td>2.0</td><td>2.0</td></tr><tr><td>C-</td><td>-</td><td>1.7</td></tr>'
 '<tr><td>D+</td><td>1.5</td><td>1.3</td></tr><tr><td>D0</td><td>1.0</td><td>1.0</td></tr><tr><td>D-</td><td>-</td><td>0.7</td></tr>'
 '<tr><td>F</td><td>0</td><td>0</td></tr><tr><td>P / NP</td><td colspan="2">평점 계산에서 빠짐 (P는 이수 학점에만 포함)</td></tr></tbody></table>'
 '<p>4.5 만점은 +와 0 두 단계, 4.3 만점은 +·0·- 세 단계로 나눠요. 같은 ‘A’라도 4.3 만점 학교의 A-(3.7)는 4.5 만점에 없는 등급이라, 만점을 바꾸면 A-는 A0로 바뀌어 계산돼요. 학교 성적 체계가 다르면(예: 4.0 만점, A/B/C만 있는 학교) 가장 가까운 등급으로 넣고 결과를 참고용으로 보세요.</p>'),
('장학금·취업용 학점 관리 팁',
 '<ul><li><b>장학금 기준</b>은 보통 직전 학기 평점과 이수 학점(예: 12학점 이상)을 함께 봐요. 학점이 기준보다 적으면 평점이 높아도 대상에서 빠질 수 있어요.</li>'
 '<li><b>국가장학금</b>은 직전 학기 성적 기준(일반적으로 100점 만점 80점, 즉 4.5 만점 약 3.0 안팎)과 이수 학점 기준이 있어요. 정확한 기준은 한국장학재단 공지를 확인하세요.</li>'
 '<li><b>취업 서류</b>에는 전체 평점과 전공 평점을 모두 적는 경우가 많아요. 성적증명서에 나온 값을 그대로 쓰고, 환산 점수를 적을 때는 “4.5 만점 환산” 같은 기준을 꼭 함께 적으세요.</li>'
 '<li><b>재수강</b>은 기존 성적을 지우고 새 성적을 넣는 학교, 둘 다 남기는 학교가 있어요. 표에서 과목 성적을 바꿔 보면 평점 변화를 미리 알 수 있어요.</li></ul>'),
('졸업 학점·학점은행제 학위 학점 확인',
 '<p>‘졸업·학위 이수 학점’에서 졸업 학점과 전공·교양 최소 학점을 넣고, 지금까지 딴 학점을 넣으면 남은 학점과 필요한 학기 수를 보여 줘요. 학교마다 졸업 학점(보통 120~140학점)과 전공·교양 기준이 다르니 학과 졸업 요건을 확인해서 넣으세요.</p>'
 '<p>학점은행제로 학위를 준비한다면 기준에서 ‘학점은행제 학사(140학점·전공 60·교양 30)’, ‘전문학사 2년제(80학점·전공 45·교양 15)’, ‘전문학사 3년제(120학점·전공 54·교양 21)’를 고를 수 있어요. 학점은행제는 대학 수업 외에 자격증·독학학위 시험·시간제 등록으로 딴 학점도 인정되지만, 한 해 인정 학점(42학점)과 한 교육기관 인정 한도 등 규정이 있어서 국가평생교육진흥원 학점은행 안내에서 최종 확인하는 게 좋아요.</p>'),
]

FAQ = [
('학점계산기 결과가 학교 포털과 달라요', '학교마다 F·P/NP·재수강 과목을 평점 반영 학점에 넣는 방식과 소수점 처리(반올림·버림)가 달라요. 이 도구는 P/NP를 빼고 둘째 자리까지 버림으로 보여 줘요.'),
('누적 평점은 어떻게 계산해요?', '학기마다 평점 × 평점 반영 학점을 더한 뒤 전체 학점으로 나눠요. ‘누적 평점’ 표에 학기별 학점과 평점을 넣으면 자동으로 계산돼요.'),
('4.3 만점 학점을 4.5로 바꾸면요?', '비례 환산은 평점 ÷ 4.3 × 4.5예요. ‘만점 변환’ 칸에 4.5·4.3·4.0·100점 값이 한꺼번에 나와요. 학교 공식 환산표가 있으면 그걸 따르세요.'),
('학점 백분위 환산은 어떻게 해요?', '비례 환산은 평점 ÷ 만점 × 100이에요. 다만 많은 학교가 자체 백분율 공식을 쓰니 성적증명서나 학사 규정의 환산표를 확인하세요.'),
('성적표를 붙여 넣었는데 일부만 채워져요', '한 줄에 학점(숫자)과 성적(A+, B0 등)이 모두 있어야 읽혀요. 과목 코드나 교수명이 섞여도 괜찮지만, 표가 여러 줄로 나뉘어 복사되면 줄을 합쳐 주세요.'),
('목표 평점이 불가능하다고 나와요', '남은 학점을 모두 만점으로 받아도 닿지 않는다는 뜻이에요. 남은 학점을 늘리거나(계절학기·추가 학기) 재수강으로 기존 성적을 바꾸는 방법을 학교 규정에서 확인하세요.'),
('학점은행제 학위는 몇 학점이 필요해요?', '학사 140학점(전공 60·교양 30), 전문학사 2년제 80학점(전공 45·교양 15), 3년제 120학점(전공 54·교양 21)이 기본이에요. 전공마다 필수 과목이 따로 있을 수 있어요.'),
('이전 학기 기록은 어디에 저장돼요?', '이 기기 브라우저에만 저장돼요. 다른 기기에서 보려면 엑셀 성적표를 받아 두거나 같은 기록을 다시 넣어 주세요.'),
('F 학점도 평점에 들어가나요?', '대부분 학교는 F를 0점으로 평점 반영 학점에 넣어요. 이 도구도 F를 0점으로 계산하고, 이수 학점에서는 빼요. 재수강으로 F를 지우는 학교라면 재수강 성적으로 바꿔 넣으세요.'),
('P/NP 과목은 어떻게 넣어요?', '성적에서 P 또는 NP를 고르면 평점 계산에서는 빠지고, P는 이수 학점에만 더해져요. 봉사·채플·교양체육처럼 패스제 과목에 쓰세요.'),
]

H2 = '학점 계산 더 알아보기 — 누적 평점·목표 학점·학점 변환·졸업 학점'

if __name__ == '__main__':
    print(boost('study/gpa.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2, subs=SUBS))
