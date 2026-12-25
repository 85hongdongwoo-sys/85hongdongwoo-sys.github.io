/* 홍라이프 그래프 만들기 v2 — 분석 그래프 23종 (Apache ECharts 5.6.0, Apache-2.0)
   v1에서 쓰던 그래프 옵션(평균선·기준선·최고/최저·말풍선 메모·추세선 R² 포함)을 그대로 옮기고,
   v2 카드(배경·제목·출처·판) 안의 그래프 칸에 그려요. hs-core.js·cm-engine.js 다음에 불러와요. */
(function(g){
'use strict';
var HS=g.HS,CM=g.CM,CA={};
var S={},CUR={F:''};
var esc=function(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')};
CA.TYPES=[
 ['막대·비교',[['col','세로 막대','sales'],['bar','가로 막대','rank'],['stackcol','누적 세로 막대','sales'],['stackbar','누적 가로 막대','sales'],['pct','100% 누적 막대','sales'],['polarbar','원형 막대','rank'],['waterfall','폭포','wf']]],
 ['추이',[['line','꺾은선','sales'],['area','영역','sales'],['stackarea','누적 영역','sales'],['combo','막대+꺾은선 콤보','combo']]],
 ['구성비',[['pie','원','share'],['donut','도넛 (가운데 합계)','share'],['half','반원 도넛','share'],['rose','장미','share'],['treemap','트리맵','tree'],['sunburst','선버스트','tree'],['funnel','퍼널 (전환율)','funnel']]],
 ['관계·분포·기타',[['scatter','산점도 (추세선·R²)','scatter'],['bubble','버블','scatter'],['radar','방사형','radar'],['heatmap','히트맵','heat'],['gauge','게이지','gauge']]]];
CA.MAP={};CA.TYPES.forEach(function(gr){gr[1].forEach(function(t){CA.MAP['a-'+t[0]]={t:t[0],n:t[1],shape:t[2],grp:gr[0]}})});
CA.isA=function(k){return !!CA.MAP[k]};
CA.DEF={xc:0,off:{},sort:'',hl:'',labels:false,legend:'top',gridLines:true,smooth:false,endLabel:false,radius:'6',rot:'0',zero:true,xname:'',yname:'',avg:false,mm:false,ref:'',refLabel:'목표',notes:'',trend:true,right:true,total:true,circle:false,gmax:'',stroke:'2.5'};
function table(doc){var head=(doc.cols||[]).map(function(h,i){return String(h==null||h===''?('열'+(i+1)):h)});var rows=(doc.rows||[]).filter(function(r){return r&&String(r[0]==null?'':r[0]).trim()!==''}).map(function(r){return head.map(function(_,i){return r[i]==null?'':r[i]})});
 var types=head.map(function(_,i){var n=0,t=0;rows.forEach(function(x){var v=x[i];if(v===''||v==null)return;if(!isNaN(num(v)))n++;else t++});return !n&&!t?'empty':n>=(n+t)*.9?'num':'text'});return {head:head,rows:rows,types:types}}
function loc(x,d){var a=Math.abs(x);if(d==null)d=a>=100?0:a>=10?1:a>=1?2:a===0?0:3;return Number(x).toLocaleString('ko-KR',{maximumFractionDigits:d,minimumFractionDigits:0})}
function fmt(v,opt){if(v==null||v===''||isNaN(v))return '';opt=opt||{};var d=S.dec===''?null:+S.dec;var sc=opt.scale!=null?opt.scale:S.scale,w='',n=+v;var a=Math.abs(n);
 if(sc==='auto'){if(a>=1e12){n/=1e12;w='조'}else if(a>=1e8){n/=1e8;w='억'}else if(a>=1e4){n/=1e4;w='만'}}
 else if(sc==='k'){n/=1e3;w='천'}else if(sc==='man'){n/=1e4;w='만'}else if(sc==='eok'){n/=1e8;w='억'}else if(sc==='pct'){n*=100}
 var s=loc(n,d!=null?d:(w?(Math.abs(n)>=100?0:Math.abs(n)>=10?1:2):null))+w;
 var suf=opt.suffix!=null?opt.suffix:(sc==='pct'&&!S.suffix?'%':S.suffix);
 if(suf)s+=(w&&!/^[%]/.test(suf)?' ':'')+suf;
 if(opt.sign&&n>0)s='+'+s;return s}
function axFmt(v){return fmt(v,{suffix:S.suffix&&S.suffix.length<=1?S.suffix:''})}

function num(v){if(typeof v==='number')return v;var s=String(v==null?'':v).trim();if(!s)return NaN;var neg=/^\(.*\)$/.test(s);s=s.replace(/[(),\s원₩$%]/g,'').replace(/^−/,'-');var n=Number(s);return neg?-n:n}
function seriesIdx(T){var xc=Math.min(+S.xc||0,Math.max(0,T.head.length-1));return T.head.map(function(_,i){return i}).filter(function(i){return i!==xc&&T.types[i]==='num'&&!S.off[T.head[i]]})}
var mc;function tw(t,size,wt){if(!mc)mc=document.createElement('canvas').getContext('2d');mc.font=(wt||400)+' '+size+'px '+CUR.F;return mc.measureText(t).width}
function mix(a,b,t){var p=function(h){h=h.replace('#','');if(h.length===3)h=h.split('').map(function(c){return c+c}).join('');return [0,2,4].map(function(i){return parseInt(h.substr(i,2),16)})};var x=p(a),y=p(b);return '#'+x.map(function(v,i){return Math.round(v+(y[i]-v)*t).toString(16).padStart(2,'0')}).join('')}
function pctH(h){return /%|율|률|비율|퍼센트/.test(h)}
function nice(x){if(!(x>0))return 1;var e=Math.pow(10,Math.floor(Math.log10(x))),f=x/e;return (f<=1?1:f<=2?2:f<=2.5?2.5:f<=5?5:10)*e}
function series(t,T,Th,P,F,fs,w,h,A,u){
 var xc=Math.min(+S.xc||0,Math.max(0,T.head.length-1)),Y=seriesIdx(T),rows=T.rows.slice();
 if(!rows.length)throw new Error('데이터를 두 줄 이상 넣어 주세요. 첫 줄은 열 이름이에요.');
 var needY=!/^(scatter|bubble|treemap|sunburst)$/.test(t);
 if(needY&&!Y.length)throw new Error('숫자로 된 값 열이 없어요. 값 열 단추를 켜거나 숫자 열을 넣어 주세요.');
 var val=function(r,i){var v=num(r[i]);return isNaN(v)?null:v};
 if(S.sort&&Y.length&&!/^(scatter|bubble|heatmap|waterfall)$/.test(t)){var k=Y[0];rows.sort(function(a,b){var x=val(a,k)||0,y=val(b,k)||0;return S.sort==='desc'?y-x:x-y})}
 var cats=rows.map(function(r){return String(r[xc])});
 var lblS={fontSize:fs(13),color:Th.text,fontFamily:F};
 var axL={color:Th.sub,fontSize:fs(14.5),fontFamily:F};
 var grid={left:A.left,right:A.right,top:A.top,bottom:A.bottom,containLabel:true};
 var cx=(A.left+w-A.right)/2,cy=(A.top+h-A.bottom)/2,R=Math.max(20,Math.min(w-A.left-A.right,h-A.top-A.bottom)/2);
 var o={},meta='';var horiz=/^(bar|stackbar)$/.test(t);
 function valAx(extra){return Object.assign({type:'value',name:S.yname||'',nameTextStyle:Object.assign({},axL,{align:horiz?'center':'left'}),nameGap:fs(14),axisLabel:Object.assign({formatter:axFmt,hideOverlap:true},axL),splitLine:{show:!!S.gridLines,lineStyle:{color:Th.grid}},axisLine:{show:false},axisTick:{show:false},scale:!S.zero},extra||{})}
 function catAx(extra){var lw=horiz?Math.min(w*.3,fs(170)):null;return Object.assign({type:'category',data:cats,name:S.xname||'',nameTextStyle:axL,nameLocation:horiz?'end':'middle',nameGap:horiz?fs(10):fs(32+(+S.rot?20:0)),axisLabel:Object.assign({interval:cats.length>14?'auto':0,rotate:horiz?0:+S.rot,hideOverlap:true,width:lw||undefined,overflow:lw?'break':undefined},axL),axisLine:{lineStyle:{color:Th.axis}},axisTick:{show:false}},extra||{})}
 var rad=+S.radius||0;var br=horiz?[0,rad,rad,0]:[rad,rad,0,0];
 function hlItems(arr,i){if(!S.hl)return arr;return arr.map(function(v,j){return {value:v,itemStyle:{opacity:cats[j]===S.hl?1:.28}}})}
 function marks(s,isFirst){if(!isFirst)return;var ml=[],mp=[];
  if(S.avg)ml.push({type:'average',name:'평균',label:{formatter:function(p){return '평균 '+fmt(p.value)}}});
  if(S.ref!==''&&!isNaN(+S.ref)){var m={name:S.refLabel||'기준',label:{formatter:function(p){return (S.refLabel?S.refLabel+' ':'')+fmt(p.value)}},lineStyle:{color:Th.annBg,type:'dashed',width:Math.max(1,1.4*u)}};m[horiz?'xAxis':'yAxis']=+S.ref;ml.push(m)}
  if(ml.length)s.markLine={symbol:['none','none'],silent:true,lineStyle:{color:Th.sub,type:'dashed',width:Math.max(1,1.2*u)},label:{position:horiz?'insideEndBottom':'insideEndTop',color:Th.text,fontSize:fs(12.5),fontFamily:F,backgroundColor:Th.bg,padding:[2,4]},data:ml};
  var box={show:true,position:horiz?'right':'top',distance:fs(9),backgroundColor:Th.annBg,color:Th.annText,padding:[fs(5),fs(9)],borderRadius:fs(6),fontSize:fs(12.5),fontFamily:F};
  if(S.mm){mp.push({type:'max',name:'최고',label:Object.assign({},box,{formatter:function(p){return '최고 '+fmt(p.value)}})});mp.push({type:'min',name:'최저',label:Object.assign({},box,{formatter:function(p){return '최저 '+fmt(p.value)}})})}
  String(S.notes||'').split(/\r?\n/).forEach(function(line){var m=line.match(/^\s*([^:：]+?)\s*[:：]\s*(.+)$/);if(!m)return;var ci=cats.indexOf(m[1].trim());if(ci<0)return;var v=s.data[ci];v=v&&typeof v==='object'?v.value:v;if(v==null)return;if(s._top)v=s._top[ci];
   mp.push({coord:horiz?[v,ci]:[ci,v],value:m[2],label:Object.assign({},box,{formatter:m[2]})})});
  if(mp.length)s.markPoint={symbol:'circle',symbolSize:fs(9),itemStyle:{color:Th.annBg,borderColor:Th.bg,borderWidth:2},data:mp}}
 var sums=Y.map(function(i){return rows.reduce(function(a,r){return a+(val(r,i)||0)},0)});

 if(/^(col|bar|stackcol|stackbar|pct|line|area|stackarea|combo)$/.test(t)){
  var stack=/^(stackcol|stackbar|pct|stackarea)$/.test(t);var tot=cats.map(function(_,j){return Y.reduce(function(a,i){return a+Math.abs(val(rows[j],i)||0)},0)});
  var tops=cats.map(function(_,j){return Y.reduce(function(a,i){return a+(val(rows[j],i)||0)},0)});
  o.grid=grid;o.tooltip={trigger:'axis',axisPointer:{type:/line|area/.test(t)?'line':'shadow'}};
  if(horiz){o.xAxis=valAx();o.yAxis=catAx({inverse:true})}else{o.xAxis=catAx();o.yAxis=valAx()}
  if(t==='pct'){o.yAxis.max=100;o.yAxis.axisLabel.formatter=function(v){return v+'%'};o.tooltip.valueFormatter=function(v){return loc(v,1)+'%'}}
  if(t==='combo'){if(Y.length<2)throw new Error('막대+선은 값 열이 두 개 이상 필요해요.');o.yAxis=[valAx(),valAx({name:'',splitLine:{show:false},axisLabel:Object.assign({formatter:function(v){return loc(v)+(pctH(T.head[Y[1]])?'%':'')}},axL)})];if(!S.right)o.yAxis=[o.yAxis[0]]}
  o.series=Y.map(function(i,n){var data=rows.map(function(r){return val(r,i)});if(t==='pct')data=data.map(function(v,j){return v==null||!tot[j]?null:Math.round(v/tot[j]*1000)/10});
   var isLine=/line|area/.test(t)||(t==='combo'&&n>0);var col=P[n%P.length];
   var s={name:T.head[i],type:isLine?'line':'bar',data:isLine?data:hlItems(data,n),label:{show:!!S.labels,position:isLine?'top':(stack?'inside':(horiz?'right':'top')),formatter:function(p){return t==='pct'?loc(p.value,1)+'%':(t==='combo'&&n>0?loc(p.value)+(pctH(T.head[i])?'%':''):fmt(p.value))},fontSize:fs(12.5),color:stack&&!isLine?'#fff':Th.text,fontFamily:F}};
   if(stack)s.stack='s';
   if(isLine){s.smooth=!!S.smooth;s.symbol='circle';s.symbolSize=fs(7);s.showSymbol=cats.length<=40;s.lineStyle={width:+S.stroke*u*1.1};s.emphasis={focus:'series'};
    if(t==='area'||t==='stackarea')s.areaStyle={opacity:1,color:{type:'linear',x:0,y:0,x2:0,y2:1,colorStops:[{offset:0,color:col+(t==='stackarea'?'CC':'55')},{offset:1,color:col+(t==='stackarea'?'99':'05')}]}};
    if(S.endLabel)s.endLabel={show:true,formatter:'{a}',color:col,fontSize:fs(13),fontFamily:F,distance:fs(6)};
    if(t==='combo'&&S.right)s.yAxisIndex=1;if(t==='combo')s.tooltip={valueFormatter:function(v){return loc(v)+(pctH(T.head[i])?'%':'')}}}
   else{s.barMaxWidth=fs(stack?64:52);s.itemStyle={borderRadius:stack?0:br};if(Y.length>1&&!stack)s.barGap='14%'}
   if(stack&&!isLine&&n===Y.length-1&&rad)s.itemStyle={borderRadius:br};
   if(n===0){if(stack&&!isLine&&t!=='pct')s._top=tops;marks(s,true);delete s._top}
   return s});
  if(S.endLabel&&/line|area/.test(t)&&!horiz)o.grid.right=A.right+fs(16)+Math.max.apply(null,Y.map(function(i){return tw(T.head[i],fs(13),400)}));
  meta=cats.length+'개 항목 · '+Y.map(function(i,n){return T.head[i]+' 합계 '+fmt(sums[n])}).join(' · ');
  return {o:o,meta:meta}}

 if(/^(pie|donut|half|rose)$/.test(t)){var k0=Y[0];var data=rows.map(function(r){return {name:String(r[xc]),value:val(r,k0)}}).filter(function(d){return d.value!=null&&d.value>0});var sum=data.reduce(function(a,d){return a+d.value},0);
  if(S.hl)data.forEach(function(d){if(d.name!==S.hl)d.itemStyle={opacity:.35}});
  var lr=R*(S.legend==='right'?.78:.72);var s={type:'pie',data:data,center:[cx,t==='half'?cy+R*.38:cy],radius:t==='donut'?[lr*.58,lr]:t==='half'?[lr*.62,lr*1.15]:t==='rose'?[lr*.18,lr]:[0,lr],roseType:t==='rose'?'radius':undefined,
   itemStyle:{borderColor:Th.bg,borderWidth:Math.max(1,2*u),borderRadius:t==='donut'||t==='half'?fs(4):0},
   label:{fontSize:fs(13.5),color:Th.text,fontFamily:F,lineHeight:fs(18),formatter:function(p){return p.name+'\n'+(S.labels?fmt(p.value)+' · ':'')+loc(p.percent,1)+'%'}},labelLine:{length:fs(12),length2:fs(10),lineStyle:{color:Th.axis}},minShowLabelAngle:2,avoidLabelOverlap:true};
  if(t==='half'){s.startAngle=180;s.endAngle=360}
  o.series=[s];o.tooltip={trigger:'item',formatter:function(p){return esc(p.name)+'<br><b>'+fmt(p.value)+'</b> ('+loc(p.percent,1)+'%)'}};
  if(t==='donut'||t==='half'){var g2={type:'text',x:cx,y:t==='half'?cy+R*.38-fs(40):cy,style:{text:'합계\n'+fmt(sum),fill:Th.title,font:'600 '+fs(20)+'px '+F,textAlign:'center',textVerticalAlign:'middle',lineHeight:fs(27)}};
   return {o:o,graphic:[g2],meta:T.head[k0]+' 합계 '+fmt(sum)+' · 항목 '+data.length+'개 (0 이하 값은 빼고 그려요)'}}
  return {o:o,meta:T.head[k0]+' 합계 '+fmt(sum)+' · 항목 '+data.length+'개 (0 이하 값은 빼고 그려요)'}}

 if(t==='polarbar'){var k1=Y[0];var dv=rows.map(function(r){return val(r,k1)||0});var mx=Math.max.apply(null,dv.concat([0]));
  var pr=Math.min(R*1.05,(h-A.top-A.bottom)/2);var pcx=A.left+(w-A.left-A.right)*.56;
  o.polar={center:[pcx,cy],radius:[pr*.18,pr]};o.angleAxis={max:(mx||1)*4/3,startAngle:90,show:false};
  o.radiusAxis={type:'category',data:cats,inverse:true,axisLine:{show:false},axisTick:{show:false},z:10,
   axisLabel:{interval:0,margin:fs(8),color:Th.text,fontSize:fs(13),fontFamily:F,formatter:function(v,j){return v+'  '+fmt(dv[j])}}};
  o.series=[{type:'bar',coordinateSystem:'polar',data:dv.map(function(v,j){return {value:v,itemStyle:{color:P[j%P.length],opacity:S.hl&&cats[j]!==S.hl?.3:1}}}),roundCap:true,barWidth:'64%',showBackground:true,backgroundStyle:{color:Th.track}}];
  o.tooltip={trigger:'item'};
  return {o:o,meta:cats.length+'개 항목 · 값이 큰 순서로 정렬하면 더 보기 좋아요'}}

 if(t==='waterfall'){var k2=Y[0];var vals=rows.map(function(r){return val(r,k2)||0});var base=[],up=[],dn=[],run=0,labels=cats.slice();
  vals.forEach(function(v,j){if(j===0){base.push(Math.min(0,v));up.push(v>=0?v:null);dn.push(v<0?-v:null);run=v;return}var nr=run+v;base.push(Math.min(run,nr));up.push(v>=0?v:null);dn.push(v<0?-v:null);run=nr});
  var totals=[];if(S.total){labels.push('합계');base.push(Math.min(0,run));totals=labels.map(function(_,j){return j===labels.length-1?Math.abs(run):null});up.push(null);dn.push(null)}
  o.grid=grid;o.xAxis=Object.assign(catAx(),{data:labels});o.yAxis=valAx();o.tooltip={trigger:'axis',axisPointer:{type:'shadow'},formatter:function(ps){var j=ps[0].dataIndex;var v=j<vals.length?vals[j]:run;return esc(labels[j])+'<br><b>'+(j===0||j>=vals.length?fmt(v):fmt(v,{sign:true}))+'</b>'}};
  var lb=function(pos){return {show:true,position:pos,fontSize:fs(12.5),color:Th.text,fontFamily:F}};
  o.series=[{name:'base',type:'bar',stack:'w',data:base,itemStyle:{color:'transparent'},emphasis:{disabled:true},tooltip:{show:false},silent:true},
   {name:'늘어남',type:'bar',stack:'w',data:up,itemStyle:{color:P[0],borderRadius:Math.min(rad,6)},barMaxWidth:fs(60),label:Object.assign(lb('top'),{formatter:function(p){return p.dataIndex===0?fmt(p.value):fmt(p.value,{sign:true})}})},
   {name:'줄어듦',type:'bar',stack:'w',data:dn,itemStyle:{color:Th.neg,borderRadius:Math.min(rad,6)},barMaxWidth:fs(60),label:Object.assign(lb('bottom'),{formatter:function(p){return '−'+fmt(p.value)}})}];
  if(S.total)o.series.push({name:'합계',type:'bar',stack:'w',data:totals,itemStyle:{color:P[2]||P[1],borderRadius:Math.min(rad,6)},barMaxWidth:fs(60),label:Object.assign(lb('top'),{formatter:function(p){return fmt(p.value)}})});
  if(S.ref!==''&&!isNaN(+S.ref))marks(o.series[1],true);
  return {o:o,meta:'시작 '+fmt(vals[0])+' → 최종 '+fmt(run)+' (변화 '+fmt(run-vals[0],{sign:true})+')'}}

 if(t==='funnel'){var k3=Y[0];var fd=rows.map(function(r){return {name:String(r[xc]),value:val(r,k3)}}).filter(function(d){return d.value!=null&&d.value>0});var first=fd.length?Math.max.apply(null,fd.map(function(d){return d.value})):1;
  o.series=[{type:'funnel',left:A.left+(w-A.left-A.right)*.12,right:A.right+(w-A.left-A.right)*.12,top:A.top,bottom:A.bottom,sort:'descending',gap:Math.max(1,fs(3)),minSize:'18%',data:fd,
   label:{position:'inside',color:'#fff',fontSize:fs(14),fontFamily:F,lineHeight:fs(19),formatter:function(p){return p.name+'  '+fmt(p.value)+'\n'+loc(p.value/first*100,1)+'%'}},itemStyle:{borderWidth:0},emphasis:{label:{fontSize:fs(15)}}}];
  o.tooltip={trigger:'item',formatter:function(p){return esc(p.name)+'<br><b>'+fmt(p.value)+'</b> · 첫 단계의 '+loc(p.value/first*100,1)+'%'}};
  var lastv=fd.length?fd[fd.length-1].value:0;return {o:o,meta:'첫 단계 → 마지막 단계 전환율 '+loc(lastv/first*100,2)+'%'}}

 if(t==='gauge'){var k4=Y[0];var gs=rows.slice(0,4).map(function(r){return {name:String(r[xc]),value:val(r,k4)||0}});var n=gs.length;
  var gmax=S.gmax!==''&&+S.gmax>0?+S.gmax:(S.suffix==='%'||S.scale==='pct'?(S.scale==='pct'?1:100):nice(Math.max.apply(null,gs.map(function(g){return g.value}))*1.2));
  var cw=(w-A.left-A.right)/n,gr=Math.max(20,Math.min(cw*.44,(h-A.top-A.bottom)*.55));
  o.series=gs.map(function(gd,j){var col=P[j%P.length];return {type:'gauge',center:[A.left+cw*(j+.5),A.top+(h-A.top-A.bottom)*.56],radius:gr,startAngle:210,endAngle:-30,min:0,max:gmax,
   progress:{show:true,width:fs(n>2?16:22),roundCap:true,itemStyle:{color:col}},axisLine:{roundCap:true,lineStyle:{width:fs(n>2?16:22),color:[[1,Th.track]]}},pointer:{show:false},axisTick:{show:false},splitLine:{show:false},axisLabel:{show:false},anchor:{show:false},
   title:{show:true,offsetCenter:[0,'48%'],color:Th.sub,fontSize:fs(n>2?14:17),fontFamily:F},detail:{valueAnimation:true,offsetCenter:[0,'0%'],formatter:function(v){return fmt(v)},color:Th.title,fontSize:fs(n>2?30:46),fontWeight:600,fontFamily:F},data:[gd]}});
  return {o:o,meta:'최댓값 '+fmt(gmax)+' 기준'+(rows.length>4?' · 처음 4줄만 그려요':'')}}

 if(t==='heatmap'){var hx=Y.map(function(i){return T.head[i]}),hd=[],mn=Infinity,mxh=-Infinity;rows.forEach(function(r,j){Y.forEach(function(i,k){var v=val(r,i);if(v==null)return;hd.push([k,j,v]);mn=Math.min(mn,v);mxh=Math.max(mxh,v)})});
  o.grid=Object.assign({},grid,{bottom:A.bottom+fs(46)});o.xAxis=Object.assign(catAx(),{data:hx,position:'top',splitArea:{show:false},axisLine:{show:false}});o.yAxis=Object.assign(catAx(),{inverse:true,axisLine:{show:false},nameLocation:'end'});delete o.xAxis.name;
  o.visualMap={min:mn,max:mxh,calculable:false,orient:'horizontal',left:'center',bottom:A.bottom,itemWidth:fs(12),itemHeight:Math.min(w*.4,fs(220)),text:[fmt(mxh),fmt(mn)],textGap:fs(8),textStyle:{color:Th.sub,fontSize:fs(12.5),fontFamily:F},inRange:{color:[mix(P[0],Th.bg,.9),mix(P[0],Th.bg,.45),P[0]]}};
  o.series=[{type:'heatmap',data:hd,itemStyle:{borderColor:Th.bg,borderWidth:Math.max(1,2*u),borderRadius:fs(3)},label:{show:S.labels||hd.length<=80,fontSize:fs(12.5),fontFamily:F,color:Th.title,formatter:function(p){return fmt(p.value[2],{suffix:''})}},emphasis:{itemStyle:{borderColor:Th.title,borderWidth:1}}}];
  o.tooltip={trigger:'item',formatter:function(p){return esc(cats[p.value[1]])+' · '+esc(hx[p.value[0]])+'<br><b>'+fmt(p.value[2])+'</b>'}};
  return {o:o,meta:rows.length+'행 × '+hx.length+'열 · 가장 큰 값 '+fmt(mxh)+' · 가장 작은 값 '+fmt(mn)}}

 if(t==='treemap'||t==='sunburst'){var ni=T.head.map(function(_,i){return i}).filter(function(i){return T.types[i]==='num'&&!S.off[T.head[i]]});var vi=ni[0];if(vi==null)throw new Error('값(숫자) 열이 하나 필요해요.');
  var txt=T.head.map(function(_,i){return i}).filter(function(i){return T.types[i]!=='num'});var gi=txt.length>=2?txt[0]:null,li=txt.length>=2?txt[1]:(txt[0]!=null?txt[0]:xc);
  var groups=[],gm={};rows.forEach(function(r){var v=val(r,vi);if(v==null||v<=0)return;var leaf={name:String(r[li]),value:v};if(gi==null){groups.push(leaf);return}var gk=String(r[gi]);if(!gm[gk]){gm[gk]={name:gk,children:[]};groups.push(gm[gk])}gm[gk].children.push(leaf)});
  groups.forEach(function(gp,j){var c=P[j%P.length];gp.itemStyle={color:c,borderColor:c};if(gp.children){gp.value=gp.children.reduce(function(a,c2){return a+c2.value},0);gp.children.sort(function(a,b){return b.value-a.value}).forEach(function(ch,k){ch.itemStyle={color:mix(c,'#1B1E3A',Math.min(.3,k*.07))}})}});
  var total=groups.reduce(function(a,gp){return a+gp.value},0);
  if(t==='treemap'){o.series=[{type:'treemap',left:A.left,right:A.right,top:A.top,bottom:A.bottom,roam:false,nodeClick:false,breadcrumb:{show:false},data:groups,
   label:{show:true,fontFamily:F,fontSize:fs(14),color:'#fff',lineHeight:fs(19),overflow:'truncate',textShadowColor:'rgba(0,0,0,.35)',textShadowBlur:4,formatter:function(p){return p.name+'\n'+fmt(p.value)+' · '+loc(p.value/total*100,1)+'%'}},
   upperLabel:{show:gi!=null,height:fs(30),color:'#fff',textShadowColor:'rgba(0,0,0,.25)',textShadowBlur:3,fontFamily:F,fontSize:fs(14),fontWeight:600,formatter:function(p){return p.name+'  '+fmt(p.value)}},
   itemStyle:{borderColor:Th.bg,borderWidth:Math.max(1,2*u),gapWidth:Math.max(1,2*u)},levels:[{upperLabel:{show:false},itemStyle:{borderColor:Th.bg,borderWidth:0,gapWidth:Math.max(2,4*u)}},{itemStyle:{borderWidth:Math.max(1,2*u),gapWidth:Math.max(1,2*u)},upperLabel:{show:gi!=null}},{itemStyle:{borderColor:Th.bg,borderWidth:0}}]}]}
  else{o.series=[{type:'sunburst',center:[cx,cy],radius:[R*.2,R*.95],data:groups,sort:null,itemStyle:{borderColor:Th.bg,borderWidth:Math.max(1,2*u)},label:{fontFamily:F,fontSize:fs(12.5),color:'#fff',minAngle:8,rotate:'tangential',overflow:'truncate'},
   levels:[{},{label:{fontSize:fs(14),fontWeight:600,rotate:'tangential'}},{label:{align:'right'}}]}]}
  o.tooltip={trigger:'item',formatter:function(p){return esc(p.name)+'<br><b>'+fmt(p.value)+'</b> ('+loc(p.value/total*100,1)+'%)'}};
  return {o:o,meta:'합계 '+fmt(total)+(gi!=null?' · 분류 '+groups.length+'개':'')}}

 if(t==='radar'){var mxr=0;Y.forEach(function(i){rows.forEach(function(r){mxr=Math.max(mxr,val(r,i)||0)})});var rm=nice(mxr*1.02);
  o.radar={center:[cx,cy+fs(6)],radius:R*.72,shape:S.circle?'circle':'polygon',indicator:cats.map(function(c){return {name:c,max:rm}}),axisName:{color:Th.text,fontSize:fs(14),fontFamily:F},splitLine:{lineStyle:{color:Th.grid}},splitArea:{show:false},axisLine:{lineStyle:{color:Th.grid}},splitNumber:4};
  o.series=[{type:'radar',symbolSize:fs(6),lineStyle:{width:+S.stroke*u},data:Y.map(function(i,n){return {name:T.head[i],value:rows.map(function(r){return val(r,i)}),areaStyle:{opacity:.16},label:{show:!!S.labels,formatter:function(p){return fmt(p.value)},fontSize:fs(12),color:Th.text}}})}];
  o.tooltip={trigger:'item'};
  return {o:o,meta:cats.length+'개 항목 · 바깥 원 = '+fmt(rm)}}

 if(t==='scatter'||t==='bubble'){var nums=T.head.map(function(_,i){return i}).filter(function(i){return T.types[i]==='num'});if(nums.length<2)throw new Error('산점도는 숫자 열이 2개 필요해요 (가로축, 세로축'+(t==='bubble'?', 원 크기':'')+').');
  var lab=T.head.map(function(_,i){return i}).find(function(i){return T.types[i]!=='num'});var xi=nums[0],yi=nums[1],si=t==='bubble'?nums[2]:null;if(t==='bubble'&&si==null)throw new Error('버블은 숫자 열이 3개 필요해요 (가로, 세로, 원 크기).');
  var pts=rows.map(function(r){return {name:lab!=null?String(r[lab]):'',value:[val(r,xi),val(r,yi),si!=null?val(r,si):1]}}).filter(function(p){return p.value[0]!=null&&p.value[1]!=null});
  var sv=pts.map(function(p){return Math.sqrt(Math.max(0,p.value[2]))}),smin=Math.min.apply(null,sv),smax=Math.max.apply(null,sv);
  o.grid=grid;o.xAxis=valAx({name:S.xname||T.head[xi],nameLocation:'middle',nameGap:fs(32),scale:true,splitLine:{show:!!S.gridLines,lineStyle:{color:Th.grid}},axisLine:{lineStyle:{color:Th.axis}},axisLabel:Object.assign({formatter:function(v){return loc(v)}},axL)});o.yAxis=valAx({name:S.yname||T.head[yi],scale:true});
  var showL=S.labels||pts.length<=14;
  o.series=[{type:'scatter',name:T.head[yi],data:pts,symbolSize:function(v){return t==='bubble'?fs(12)+(smax>smin?(Math.sqrt(v[2])-smin)/(smax-smin):0.5)*fs(48):fs(11)},itemStyle:{color:P[0],opacity:t==='bubble'?.72:.9,borderColor:Th.bg,borderWidth:1},
   label:{show:showL&&lab!=null,position:t==='bubble'?'inside':'top',formatter:'{b}',fontSize:fs(12),color:t==='bubble'?'#fff':Th.text,fontFamily:F},labelLayout:{hideOverlap:true}}];
  o.tooltip={trigger:'item',formatter:function(p){return (p.name?esc(p.name)+'<br>':'')+esc(T.head[xi])+' '+loc(p.value[0])+'<br>'+esc(T.head[yi])+' <b>'+loc(p.value[1])+'</b>'+(si!=null?'<br>'+esc(T.head[si])+' '+loc(p.value[2]):'')}};
  var mt='점 '+pts.length+'개';
  if(S.trend&&pts.length>=2){var X=pts.map(function(p){return p.value[0]}),Yv=pts.map(function(p){return p.value[1]});var nn=X.length,sx=0,sy=0,sxx=0,sxy=0,syy=0;for(var q=0;q<nn;q++){sx+=X[q];sy+=Yv[q];sxx+=X[q]*X[q];sxy+=X[q]*Yv[q];syy+=Yv[q]*Yv[q]}
   var mxv=sx/nn,myv=sy/nn,vx=sxx-nn*mxv*mxv,cxy=sxy-nn*mxv*myv,vy=syy-nn*myv*myv;if(vx>0){var a=cxy/vx,b=myv-a*mxv,r2=vy?cxy*cxy/(vx*vy):1;var lo=Math.min.apply(null,X),hi=Math.max.apply(null,X);
    o.series.push({type:'line',name:'추세선',data:[[lo,a*lo+b],[hi,a*hi+b]],symbol:'none',silent:true,lineStyle:{type:'dashed',width:Math.max(1.2,2*u),color:Th.annBg},tooltip:{show:false},z:1,
     endLabel:{show:true,formatter:'R² = '+r2.toFixed(3),color:Th.text,fontSize:fs(12.5),fontFamily:F,backgroundColor:Th.bg,padding:[2,4]}});
    o.grid.right=A.right+fs(80);mt='추세선 y = '+(+a.toPrecision(5))+'x '+(b<0?'− ':'+ ')+(+Math.abs(b).toPrecision(5))+' · R² = '+r2.toFixed(4)+' · 점 '+nn+'개'}}
  o.legend={show:false};return {o:o,meta:mt,legend:{show:false}}}
 throw new Error('알 수 없는 그래프 종류예요.')}


var EP=null;
CA.need=function(){if(g.echarts)return Promise.resolve(g.echarts);if(EP)return EP;EP=new Promise(function(res,rej){var L=CA.SRC.slice();(function next(){if(!L.length)return rej(new Error('그래프 엔진을 불러오지 못했어요. 인터넷 연결을 확인하고 새로고침해 주세요.'));var s=document.createElement('script');s.src=L.shift();s.onload=function(){res(g.echarts)};s.onerror=function(){s.remove();next()};document.head.appendChild(s)})()});return EP};
CA.SRC=['https://cdn.jsdelivr.net/npm/echarts@5.6.0/dist/echarts.min.js','/assets/vendor/echarts-5.6.0/echarts.min.js'];
/* 옵션 만들기: w×h 칸 기준 */
CA.option=function(kind,doc,Tc,F,w,h){var M=CA.MAP[kind];var t=M.t;S=Object.assign({},CA.DEF,doc.ao||{});S.scale=doc.um&&doc.um!=='raw'?doc.um:'';S.suffix=doc.u||'';S.dec=doc.dec==null?'':String(doc.dec);
 var Fcss=HS.css(F.bf).replace(/"/g,"'");CUR.F=Fcss;var u=F.fs/15;var fs=function(x){return Math.round(x*u*10)/10};
 var Th={bg:Tc.dark?'#151936':'#FFFFFF',title:Tc.ink,text:Tc.dark?Tc.ink:HS.mix(Tc.ink,'#FFFFFF',.08),sub:Tc.sub,grid:Tc.dark?'rgba(255,255,255,.12)':HS.rgba(Tc.ink,.09),axis:Tc.dark?'rgba(255,255,255,.3)':HS.rgba(Tc.ink,.25),track:Tc.track,annBg:Tc.dark?'#F2F3FF':HS.mix(Tc.ink,'#000000',.1),annText:Tc.dark?'#151936':'#FFFFFF',neg:'#E2475B'};
 var P=Tc.s.slice();var T=table(doc);
 var noLegend=/^(gauge|heatmap|treemap|sunburst|waterfall|polarbar|funnel|pie|donut|half|rose|scatter|bubble)$/.test(t);var Y=seriesIdx(T);var legendOn=!noLegend&&(Y.length>1||t==='radar');
 var lgH=legendOn?fs(34):0;var sc=/^(scatter|bubble)$/.test(t);var cart=/^(col|bar|stackcol|stackbar|pct|line|area|stackarea|combo|waterfall)$/.test(t);var hz=/^(bar|stackbar)$/.test(t);var ann=S.avg||S.ref!==''||S.mm||String(S.notes||'').trim()||S.labels;
 var A={top:lgH+fs(sc?40:10)+(cart&&(ann||t==='waterfall')?fs(38):0),bottom:fs(sc?56:6)+(t==='waterfall'?fs(26):0),left:fs(4),right:fs(hz||sc?34:20)+(hz&&(S.mm||String(S.notes||'').trim()||S.labels)?fs(80):0)};
 var o={backgroundColor:'transparent',color:P,animation:false,textStyle:{fontFamily:Fcss,color:Th.text,fontSize:fs(15),fontWeight:400},tooltip:{show:false}};
 var r=series(t,T,Th,P,Fcss,fs,w,h,A,u);Object.assign(o,r.o);o.tooltip={show:false};
 o.legend={show:legendOn,top:0,left:0,icon:'roundRect',itemWidth:fs(13),itemHeight:fs(10),itemGap:fs(16),textStyle:{color:Th.sub,fontSize:fs(14),fontFamily:Fcss}};
 if(r.graphic)o.graphic=r.graphic;
 if(sc&&o.xAxis){o.xAxis.axisLabel=Object.assign({},o.xAxis.axisLabel,{showMinLabel:false});o.xAxis.boundaryGap=['8%','8%'];if(o.yAxis&&!Array.isArray(o.yAxis))o.yAxis.boundaryGap=['10%','10%']}
 if(/^(line|area|stackarea)$/.test(t)&&(S.mm||String(S.notes||'').trim())&&o.xAxis&&!Array.isArray(o.xAxis))o.xAxis.boundaryGap=true;
 if(cart&&!hz&&o.series&&o.series[0]&&o.series[0].markPoint){var se0=o.series[0],dd=(se0.data||[]).map(function(v){return v&&typeof v==='object'?v.value:v}),nn=dd.length;
  se0.markPoint.data=se0.markPoint.data.map(function(mp){var idx=null;if(mp.type==='max'||mp.type==='min'){var best=null;dd.forEach(function(v,j){if(v==null)return;if(best==null||(mp.type==='max'?v>dd[best]:v<dd[best]))best=j});if(best==null)return mp;idx=best;mp=Object.assign({},mp,{coord:[best,dd[best]],value:dd[best]});delete mp.type}else if(mp.coord)idx=mp.coord[0];
   if(idx!=null&&nn>2){var pos=idx<nn*0.25?'right':idx>nn*0.75-1?'left':'top';mp.label=Object.assign({},mp.label,{position:pos})}return mp})}
 (o.series||[]).forEach(function(se){if(se.type!=='gauge'&&se.type!=='treemap')se.labelLayout=Object.assign({hideOverlap:true},se.labelLayout||{})});
 if(o.radiusAxis&&o.radiusAxis.axisLabel)o.radiusAxis.axisLabel.hideOverlap=true;
 if(o.radar){o.radar.radius=Math.min(o.radar.radius,Math.min(w-fs(270),h-fs(130))/2);o.radar.axisName=Object.assign({},o.radar.axisName,{fontSize:fs(13)})}
 if(t==='sunburst'&&o.series[0]){o.series[0].label=Object.assign({},o.series[0].label,{minAngle:14})}
 return {o:o,meta:r.meta||'',fonts:[{f:F.bf,w:400},{f:F.bf,w:600}]}};
/* 장면 요소: 그릴 때 ECharts로 캔버스를 만들고, 검사용 글자 상자를 모아요 */
CA.ext=function(kind,doc,Tc,F,P){var e={k:'ext',role:'echart',kind:kind,x:P.x,y:P.y,w:P.w,h:P.h,fontList:[{f:F.bf,w:400,t:'가나다0123456789합계평균최고최저'},{f:F.bf,w:600,t:'가나다0123456789'}]};
 e.prepare=function(scale){return CA.need().then(function(E){var r=CA.option(kind,doc,Tc,F,e.w,e.h);var d=document.createElement('div');d.style.cssText='position:fixed;left:-30000px;top:0;width:'+e.w+'px;height:'+e.h+'px';document.body.appendChild(d);
   var pr=Math.max(1,scale||1);var c=E.init(d,null,{renderer:'canvas',width:Math.round(e.w),height:Math.round(e.h),devicePixelRatio:pr});
   return new Promise(function(res){var done=false;function fin(){if(done)return;done=true;try{c.getZr().refreshImmediately();e.meta=r.meta;var oc=document.createElement('canvas');oc.width=Math.round(e.w*pr);oc.height=Math.round(e.h*pr);var ox=oc.getContext('2d');Array.prototype.forEach.call(d.querySelectorAll('canvas'),function(cv){ox.drawImage(cv,0,0,oc.width,oc.height)});e._cv=oc;e._texts=CA.texts(c,e.x,e.y)}catch(err){e.err=err.message}finally{c.dispose();d.remove();res(e)}}
    c.on('finished',function(){setTimeout(fin,0)});try{c.setOption(r.o)}catch(err){e.err=err.message||String(err);e._cv=null;e._texts=[];fin();return}setTimeout(fin,1500)})}).catch(function(err){e.err=err.message||String(err);e._cv=null;e._texts=[];return e})};
 e.svg=function(){return CA.need().then(function(E){var r=CA.option(kind,doc,Tc,F,e.w,e.h);var c=E.init(null,null,{renderer:'svg',ssr:true,width:Math.round(e.w),height:Math.round(e.h)});return new Promise(function(res){var done=false;function fin(){if(done)return;done=true;try{res(c.renderToSVGString())}catch(err){res(null)}finally{c.dispose()}}c.on('finished',function(){setTimeout(fin,0)});c.setOption(r.o);setTimeout(fin,1200)})})};
 return e};
CA.texts=function(c,ox,oy){var out=[];var L=c.getZr().storage.getDisplayList(true);L.forEach(function(el){if(el.invisible||el.ignore)return;var st=el.style||{};if(st.text==null||String(st.text).trim()==='')return;if(st.opacity===0)return;
  var r=el.getBoundingRect().clone();var m=el.getComputedTransform?el.getComputedTransform():el.transform;if(m)r.applyTransform(m);if(!(r.width>0&&r.height>0))return;
  out.push({x:ox+r.x,y:oy+r.y,w:r.width,h:r.height,t:String(st.text)})});return out};
g.CA=CA;
})(window);
