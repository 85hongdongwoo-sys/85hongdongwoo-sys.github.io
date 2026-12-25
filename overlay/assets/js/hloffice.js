/* hloffice.js — 문서 양식 도구(DocUI)에 '고쳐 쓸 파일로 받기' 버튼을 붙여요: 한글(HWP·HWPX)·워드(DOCX)·엑셀(XLSX).
   PDF를 만드는 같은 레이아웃(HLDoc)을 문단·표로 다시 읽어서, 내려받은 뒤 한글·워드·엑셀에서 바로 고칠 수 있는 파일로 만들어요.
   모두 브라우저 안에서 처리해요. 한글 파일은 rhwp 엔진(hlhwp.js, 처음 한 번 약 4.4MB)으로 만들어요.
   쓰는 곳: hldocui.js 바로 다음에 불러와요 (build/patch_office_dl.py 가 페이지에 넣어요). */
(function(){
'use strict';
if(!window.HLDoc||!window.DocUI||!HLDoc.Doc)return;
var PT=HLDoc.PT||25.4/72,P=HLDoc.Doc.prototype,D=window.DocUI;
var oText=P.text,oTable=P.table,depth=0;

/* ---------- 1. 레이아웃을 그리는 동안 뜻(문단·표)을 같이 적어 둬요 ---------- */
P.text=function(x,y,s,o){var cur=this.cur,n=cur?cur.length:0;var r=oText.apply(this,arguments);
  if(cur&&cur.length>n){var op=cur[cur.length-1];op._x=x;op._y=y;op._w=(o&&o.w)||0;op._al=(o&&o.align)||'';if(depth)op._in=1}return r};
function cellOf(c,r,o){if(c==null)c='';if(typeof c!=='object')c={t:String(c)};
  return{t:c.t==null?'':String(c.t),span:c.span||1,al:c.align||r.align||'left',b:c.bold!=null?!!c.bold:!!r.bold,fill:c.fill||r.fill||null,size:c.size||r.size||(o&&o.size)||9.5,color:c.color||null}}
P.table=function(x,y,cols,rows,o){var top=depth===0,y0=y,hs=[],self=this;depth++;
  try{(rows||[]).forEach(function(r){var y2=oTable.call(self,x,y,cols,[r],o);hs.push(y2-y);y=y2})}finally{depth--}
  if(top){var pi=this.pages.indexOf(this.cur);(this._xt=this._xt||[]).push({pi:pi,x:x,y:y0,ye:y,cols:cols.slice(),
    rows:(rows||[]).map(function(r,i){var cells=r.cells||r;return{h:hs[i],cells:cells.map(function(c){return cellOf(c,r,o)})}})})}
  return y};
if(D.approval){var oAp=D.approval;D.approval=function(d,xr,y,labels,o){if(!labels||!labels.length)return y;depth++;var ye;try{ye=oAp.apply(this,arguments)}finally{depth--}
  o=o||{};var bw=o.w||19,hh=o.hh||6,bh=o.bh||15,x=xr-bw*labels.length-7;
  (d._xt=d._xt||[]).push({pi:d.pages.indexOf(d.cur),x:x,y:y,ye:ye,cols:[7].concat(labels.map(function(){return bw})),right:true,
    rows:[{h:hh,cells:[{t:'결재',span:1,al:'center',b:true,fill:'#F2F2F2',size:8.5}].concat(labels.map(function(l){return{t:l,span:1,al:'center',b:true,fill:'#F2F2F2',size:8.5}}))},
          {h:bh,cells:[{t:'',span:1,al:'center',b:false,fill:'#F2F2F2',size:8.5}].concat(labels.map(function(){return{t:'',span:1,al:'center',b:false,fill:null,size:8.5}}))}]});return ye}}

/* ---------- 2. 그려 둔 쪽을 문단·표 목록으로 ---------- */
function skip(op){var s=op.s;return /^honglife\.co\.kr$/i.test(s)||/^\d+ \/ \d+$/.test(s)&&op.size<=9}
function isDark(c){return !c||/^#(1|2|0)/i.test(c)}
function model(doc){var W=doc.W,out=[],meas=function(op){try{return doc.measure(op.s,{size:op.size,bold:op.bold,spacing:op.spacing})}catch(e){return op.s.length*op.size*PT*0.9}};
  var left=W;doc.pages.forEach(function(ops){ops.forEach(function(op){if(op.t==='text'&&!op._in&&!skip(op)&&op.x<left)left=op.x})});(doc._xt||[]).forEach(function(t){if(t.x<left)left=t.x});
  left=Math.max(8,Math.min(30,left));var sum=function(a){return a.reduce(function(p,c){return p+c},0)};
  /* 표 위에 따로 그린 글자(세로 '공급자' 같은 것)는 그 칸에 넣거나, 이미 칸에 있으면 버려요 */
  function absorb(it,tables){var op=it.op;for(var k=0;k<tables.length;k++){var t=tables[k],tw=sum(t.cols);if(op.x<t.x-0.3||op.x>t.x+tw-0.5||op.y<=t.y+0.3||op.y>=t.ye-0.2)continue;
      var flat=tables.filter(function(u){return u.x<op.x+1&&u.x+sum(u.cols)>op.x}).map(function(u){return u.rows.map(function(r){return r.cells.map(function(c){return c.t}).join('')}).join('')}).join('').replace(/\s+/g,''),me=op.s.replace(/\s+/g,'');if(me&&flat.indexOf(me)>=0)return true;
      var yy=t.y,ri=0;for(;ri<t.rows.length-1;ri++){if(op.y<yy+t.rows[ri].h)break;yy+=t.rows[ri].h}var row=t.rows[ri],xx=t.x,ci=0;
      for(var q=0;q<row.cells.length;q++){var w=0;for(var z=0;z<row.cells[q].span;z++)w+=t.cols[ci+z]||0;if(op.x<xx+w||q===row.cells.length-1){var c=row.cells[q];c.t=c.t?c.t+'\n'+op.s:op.s;return true}xx+=w;ci+=row.cells[q].span}}return false}
  function conv(items,startY){items.sort(function(a,b){return a.y-b.y||(a.op&&b.op?a.op.x-b.op.x:0)});
    var blocks=[],line=null;function flush(){if(line){blocks.push(line);line=null}}
    items.forEach(function(it){if(it.k!=='x'){flush();blocks.push(it);return}
      if(line&&Math.abs(it.y-line.y)<Math.max(1,it.op.size*PT*0.35))line.ops.push(it);else{flush();line={k:'l',y:it.y,ops:[it]}}});flush();
    var paras=[],prevBottom=startY==null?null:startY,prevPara=null;
    blocks.forEach(function(b){
      if(b.k==='band'){var bb={k:'band',y:b.y,left:conv(b.left,b.y),right:conv(b.right,b.y),splitX:b.splitX,before:prevBottom==null?0:Math.max(0,b.y-prevBottom)};paras.push(bb);prevBottom=b.y1;prevPara=null;return}
      if(b.k==='t'){var t=b.t;var last=paras[paras.length-1];
        if(last&&last.k==='t'&&Math.abs(t.y-last.ye)<0.8&&last.cols.length===t.cols.length&&last.cols.every(function(c,i){return Math.abs(c-t.cols[i])<0.3})&&Math.abs(last.x-t.x)<0.3){last.rows=last.rows.concat(t.rows);last.ye=t.ye}
        else paras.push({k:'t',x:t.x,y:t.y,ye:t.ye,cols:t.cols,rows:t.rows,right:!!t.right,before:prevBottom==null?0:Math.max(0,t.y-prevBottom)});
        prevBottom=t.ye;prevPara=null;return}
      var its=b.ops.sort(function(a,c){return a.op.x-c.op.x}),runs=[],x0=its[0].op.x,x1=x0,size=0;
      its.forEach(function(it,i){var op=it.op;if(i){var gap=op.x-x1;if(gap>0.6){var n=Math.max(1,Math.min(40,Math.round(gap/(op.size*PT*0.32))));runs.push({s:new Array(n+1).join(' '),size:op.size})}}
        runs.push({s:op.s,b:!!op.bold,size:op.size,color:isDark(op.color)?null:op.color.replace('#','').toUpperCase(),sp:op.spacing||0});x1=op.x+it.w;if(op.size>size)size=op.size});
      var mid=(x0+x1)/2,al='left';if(Math.abs(mid-W/2)<6&&x0>left+8)al='center';else if(x1>W-left-6&&x0>W*0.45)al='right';
      var top=b.y-size*PT*0.88;
      if(prevPara&&al==='left'&&prevPara.al==='left'&&its.length===1&&prevPara.single&&Math.abs(prevPara.x0-x0)<0.6&&Math.abs(prevPara.size-size)<0.1&&(b.y-prevPara.y)<size*PT*2.7&&prevPara.b===!!its[0].op.bold){
        var avail=prevPara.w||(W-left-prevPara.x0);if(prevPara.lastW>avail*0.72){var r0=prevPara.runs[prevPara.runs.length-1];r0.s=r0.s.replace(/\s+$/,'')+(/^[\s]/.test(its[0].op.s)?'':' ')+its[0].op.s;prevPara.y=b.y;prevPara.lastW=its[0].w;prevBottom=b.y+size*PT*0.3;return}}
      var p={k:'p',runs:runs,al:al,size:size,x0:x0,y:b.y,ind:al==='left'?Math.max(0,x0-left):0,before:prevBottom==null?Math.max(0,top-12):Math.max(0,top-prevBottom),
        single:its.length===1,w:its[0].op._w||0,lastW:its[0].w,b:its.length===1&&!!its[0].op.bold};
      paras.push(p);prevPara=p;prevBottom=b.y+size*PT*0.3});
    return paras}
  doc.pages.forEach(function(ops,pi){
    var tables=(doc._xt||[]).filter(function(t){return t.pi===pi}).map(function(t){return{k:'t',y:t.y,t:t}});
    var texts=[];ops.forEach(function(op){if(op.t!=='text'||op._in||skip(op))return;var it={k:'x',y:op.y,op:op,w:meas(op)};if(!absorb(it,tables.map(function(x){return x.t})))texts.push(it)});
    /* 왼쪽 글과 오른쪽 표가 나란히 있는 띠(견적서의 공급자 칸 같은 것) */
    var items=texts.concat(tables),used=new Set(),bands=[];
    tables.slice().sort(function(a,b){return a.y-b.y}).forEach(function(T){if(used.has(T)||T.t.x<W*0.35)return;var sx=T.t.x,y0=T.t.y,y1=T.t.ye,grow=true,right=[T];
      while(grow){grow=false;items.forEach(function(it){if(used.has(it)||right.indexOf(it)>=0)return;var x=it.k==='t'?it.t.x:it.op.x,ya=it.k==='t'?it.t.y:it.y-it.op.size*PT,yb=it.k==='t'?it.t.ye:it.y;
        if(x>=sx-1&&ya<=y1+1.5&&yb>=y0-1.5){right.push(it);y0=Math.min(y0,ya);y1=Math.max(y1,yb);grow=true}})}
      var leftIt=items.filter(function(it){if(used.has(it)||right.indexOf(it)>=0)return false;var x2=it.k==='t'?it.t.x+sum(it.t.cols):it.op.x+it.w,ya=it.k==='t'?it.t.y:it.y-it.op.size*PT,yb=it.k==='t'?it.t.ye:it.y;return x2<=sx+0.5&&yb>=y0-0.5&&ya<=y1+0.5});
      if(!leftIt.length)return;leftIt.forEach(function(it){var ya=it.k==='t'?it.t.y:it.y-it.op.size*PT,yb=it.k==='t'?it.t.ye:it.y;y0=Math.min(y0,ya);y1=Math.max(y1,yb)});
      right.concat(leftIt).forEach(function(it){used.add(it)});bands.push({k:'band',y:y0,y1:y1,splitX:sx,left:leftIt,right:right})});
    items=items.filter(function(it){return !used.has(it)}).concat(bands);
    if(pi>0)out.push({k:'pb'});out=out.concat(conv(items))});
  return{W:doc.W,H:doc.H,left:left,blocks:out}}

/* ---------- 3. 워드(DOCX) ---------- */
function X(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g,'')}
var TW=56.693,FONT='맑은 고딕';
function hexc(c){return c?String(c).replace('#','').toUpperCase():''}
function wRun(r){var sz=Math.max(12,Math.round(r.size*2));return '<w:r><w:rPr><w:rFonts w:ascii="'+FONT+'" w:eastAsia="'+FONT+'" w:hAnsi="'+FONT+'"/>'+(r.b?'<w:b/>':'')+(r.color?'<w:color w:val="'+r.color+'"/>':'')+(r.sp?'<w:spacing w:val="'+Math.round(r.sp*20)+'"/>':'')+'<w:sz w:val="'+sz+'"/><w:szCs w:val="'+sz+'"/></w:rPr>'+
  String(r.s).split('\n').map(function(x,i){return (i?'<w:br/>':'')+'<w:t xml:space="preserve">'+X(x)+'</w:t>'}).join('')+'</w:r>'}
function wP(runs,o){o=o||{};return '<w:p><w:pPr><w:spacing w:before="'+Math.round(o.before||0)+'" w:after="0" w:line="'+(o.line||276)+'" w:lineRule="auto"/>'+(o.ind?'<w:ind w:left="'+Math.round(o.ind)+'"/>':'')+(o.al&&o.al!=='left'?'<w:jc w:val="'+(o.al==='center'?'center':'right')+'"/>':'')+'</w:pPr>'+runs.map(wRun).join('')+'</w:p>'}
function wTable(t,m,fl){var g=t.cols.map(function(c){return Math.round(c*TW)}),tot=g.reduce(function(a,b){return a+b},0),cw=(m.W-2*m.left)*TW;
  var jc=t.right?'right':(Math.abs((t.x+t.cols.reduce(function(a,b){return a+b},0)/2)-m.W/2)<5&&tot<cw-200?'center':'left');
  var x='<w:tbl><w:tblPr>'+(fl?'<w:tblpPr w:leftFromText="170" w:rightFromText="0" w:vertAnchor="text" w:horzAnchor="margin" w:tblpXSpec="right" w:tblpY="'+Math.round(fl*TW)+'"/><w:tblOverlap w:val="never"/>':'')+'<w:tblW w:w="'+tot+'" w:type="dxa"/>'+(jc!=='left'&&!fl?'<w:jc w:val="'+jc+'"/>':'')+'<w:tblBorders>'+['top','left','bottom','right','insideH','insideV'].map(function(s){return '<w:'+s+' w:val="single" w:sz="4" w:space="0" w:color="555555"/>'}).join('')+'</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="80" w:type="dxa"/><w:bottom w:w="40" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>'+g.map(function(v){return '<w:gridCol w:w="'+v+'"/>'}).join('')+'</w:tblGrid>';
  t.rows.forEach(function(r){x+='<w:tr><w:trPr><w:trHeight w:val="'+Math.max(240,Math.round(r.h*TW))+'" w:hRule="atLeast"/><w:cantSplit/></w:trPr>';var ci=0;
    r.cells.forEach(function(c){var w=0;for(var k=0;k<c.span;k++)w+=g[ci+k]||0;ci+=c.span;
      var paras=String(c.t).split('\n').map(function(line){return wP(line?[{s:line,b:c.b,size:c.size,color:isDark(c.color)?null:hexc(c.color)}]:[],{al:c.al,line:252})}).join('');
      x+='<w:tc><w:tcPr><w:tcW w:w="'+w+'" w:type="dxa"/>'+(c.span>1?'<w:gridSpan w:val="'+c.span+'"/>':'')+(c.fill?'<w:shd w:val="clear" w:color="auto" w:fill="'+hexc(c.fill)+'"/>':'')+'<w:vAlign w:val="center"/></w:tcPr>'+paras+'</w:tc>'});x+='</w:tr>'});
  return x+'</w:tbl>'}
function wBlocks(blocks,m){var body='';
  blocks.forEach(function(b,i){if(b.k==='pb'){body+='<w:p><w:r><w:br w:type="page"/></w:r></w:p>';return}
    if(b.k==='band'){var R=b.right;if(R.length===1&&R[0].k==='t'){if(b.before>3)body+=wP([],{before:Math.round((b.before-4)*TW)});body+=wTable(R[0],m,Math.max(0.1,R[0].y-b.y))+wBlocks(b.left,m)}else body+=wBlocks(b.left,m)+wBlocks(R,m);return}
    if(b.k==='t'){if(b.before>3)body+=wP([],{before:Math.round((b.before-4)*TW)});body+=wTable(b,m);return}
    body+=wP(b.runs,{al:b.al,ind:b.ind*TW,before:Math.min(900,b.before*TW*0.7)})});return body}
async function toDocx(m,title){await HL.need('jszip');var body=wBlocks(m.blocks,m);
  var L=Math.round(m.left*TW),pg='<w:sectPr><w:pgSz w:w="'+Math.round(m.W*TW)+'" w:h="'+Math.round(m.H*TW)+'"'+(m.W>m.H?' w:orient="landscape"':'')+'/><w:pgMar w:top="'+Math.round(15*TW)+'" w:right="'+L+'" w:bottom="'+Math.round(15*TW)+'" w:left="'+L+'" w:header="567" w:footer="567" w:gutter="0"/></w:sectPr>';
  var z=new JSZip(),R='http://schemas.openxmlformats.org/';
  z.file('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="'+R+'package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>');
  z.file('_rels/.rels','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="'+R+'package/2006/relationships"><Relationship Id="rId1" Type="'+R+'officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/><Relationship Id="rId2" Type="'+R+'package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>');
  z.file('word/_rels/document.xml.rels','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="'+R+'package/2006/relationships"><Relationship Id="rId1" Type="'+R+'officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>');
  z.file('word/styles.xml','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles xmlns:w="'+R+'wordprocessingml/2006/main"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="'+FONT+'" w:eastAsia="'+FONT+'" w:hAnsi="'+FONT+'" w:cs="'+FONT+'"/><w:sz w:val="20"/><w:szCs w:val="20"/><w:lang w:val="ko-KR" w:eastAsia="ko-KR"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="0" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style></w:styles>');
  z.file('docProps/core.xml','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties xmlns:cp="'+R+'package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>'+X(title)+'</dc:title><dc:creator></dc:creator></cp:coreProperties>');
  z.file('word/document.xml','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="'+R+'wordprocessingml/2006/main"><w:body>'+body+pg+'</w:body></w:document>');
  return z.generateAsync({type:'blob',mimeType:'application/vnd.openxmlformats-officedocument.wordprocessingml.document',compression:'DEFLATE'})}

/* ---------- 4. 엑셀(XLSX) ---------- */
function cn(n){var s='';n++;while(n>0){var k=(n-1)%26;s=String.fromCharCode(65+k)+s;n=Math.floor((n-1)/26)}return s}
var NUMRE=/^-?\d{1,3}(,\d{3})+(\.\d+)?$|^-?[1-9]\d{0,14}(\.\d+)?$|^0(\.\d+)?$/;
async function toXlsx(m,title){await HL.need('jszip');
  /* 열 경계: 쪽 여백 + 모든 표의 칸 경계 */
  var L=m.left,R=m.W-m.left,edges=[L,R];m.blocks.forEach(function(b){if(b.k!=='t')return;var x=b.x;edges.push(x);b.cols.forEach(function(c){x+=c;edges.push(x)})});
  edges=edges.map(function(v){return Math.round(v*2)/2}).sort(function(a,b){return a-b}).filter(function(v,i,a){return !i||v-a[i-1]>=2.5});
  var NC=edges.length-1;function col(x){x=Math.round(x*2)/2;var best=0,d=1e9;edges.forEach(function(e,i){var dd=Math.abs(e-x);if(dd<d){d=dd;best=i}});return best}
  var fonts=['<font><sz val="10"/><name val="'+FONT+'"/><family val="2"/></font>'],fills=['<fill><patternFill patternType="none"/></fill>','<fill><patternFill patternType="gray125"/></fill>'],borders=['<border><left/><right/><top/><bottom/><diagonal/></border>','<border><left style="thin"><color rgb="FF555555"/></left><right style="thin"><color rgb="FF555555"/></right><top style="thin"><color rgb="FF555555"/></top><bottom style="thin"><color rgb="FF555555"/></bottom><diagonal/></border>'],xfs=['<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'],XK={'':0},FK={},LK={};
  function fid(b,sz,color){var k=(b?1:0)+'|'+sz+'|'+(color||'');if(FK[k]==null){fonts.push('<font>'+(b?'<b/>':'')+'<sz val="'+sz+'"/>'+(color?'<color rgb="FF'+color+'"/>':'')+'<name val="'+FONT+'"/><family val="2"/></font>');FK[k]=fonts.length-1}return FK[k]}
  function lid(f){if(!f)return 0;f=hexc(f);if(LK[f]==null){fills.push('<fill><patternFill patternType="solid"><fgColor rgb="FF'+f+'"/><bgColor indexed="64"/></patternFill></fill>');LK[f]=fills.length-1}return LK[f]}
  function xf(o){var f=fid(o.b,Math.round((o.size||10)*2)/2,o.color),k=[f,lid(o.fill),o.border?1:0,o.al||'',o.num?1:0].join('|');if(XK[k]==null){xfs.push('<xf numFmtId="'+(o.num?3:0)+'" fontId="'+f+'" fillId="'+lid(o.fill)+'" borderId="'+(o.border?1:0)+'" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"'+(o.num?' applyNumberFormat="1"':'')+'><alignment horizontal="'+(o.al==='center'?'center':o.al==='right'?'right':'left')+'" vertical="center" wrapText="1"/></xf>');XK[k]=xfs.length-1}return XK[k]}
  /* 줄(행) 목록을 만든 뒤 번호를 매겨요. 나란한 띠는 왼쪽·오른쪽 줄을 옆으로 붙여요 */
  function pRow(b,ca,cz){var txt=b.runs.map(function(x){return x.s}).join('').replace(/\s{3,}/g,'   '),bold=b.runs.some(function(x){return x.b&&x.s.trim()}),col0=b.runs.filter(function(x){return x.color})[0];
    var s=xf({b:bold,size:b.size,al:b.al,color:col0&&col0.color});var wmm=Math.max(20,(edges[cz+1]-edges[ca])*0.97),cw=0;txt.split('').forEach(function(ch){cw+=ch.charCodeAt(0)>0x2e7f?1:0.55});
    var nl=Math.max(1,Math.ceil(cw*b.size*PT*1.05/wmm));return{ht:Math.max(15,Math.round(nl*b.size*1.45*10)/10),cells:[{c:ca,v:txt,s:s}],merges:cz>ca?[[ca,cz]]:[]}}
  function tRows(b){return b.rows.map(function(row){var x=b.x,ci=0,cells=[],merges=[],maxLines=1;
    row.cells.forEach(function(c){var w=0;for(var k=0;k<c.span;k++)w+=b.cols[ci+k]||0;var a=col(x),z=Math.max(a,col(x+w)-1);ci+=c.span;x+=w;
      var t=String(c.t),num=NUMRE.test(t.trim())&&!/^0\d/.test(t.trim());var s=xf({b:c.b,size:c.size,al:num?'right':c.al,fill:c.fill,color:isDark(c.color)?null:hexc(c.color),border:1,num:num&&/,/.test(t)});
      cells.push({c:a,v:num?t.trim().replace(/,/g,''):t,s:s,num:num});for(var q=a+1;q<=z;q++)cells.push({c:q,v:'',s:s});if(z>a)merges.push([a,z]);maxLines=Math.max(maxLines,t.split('\n').length)});
    return{ht:Math.max(15,Math.round(Math.max(row.h*2.835,maxLines*14)*10)/10),cells:cells,merges:merges}})}
  var EMPTY=function(){return{ht:null,cells:[],merges:[]}};
  function rowsOf(blocks,ca,cz){var out=[];blocks.forEach(function(b){
    if(b.k==='pb'){out.push(EMPTY());return}
    if(b.k==='p'){if(b.before>6)out.push(EMPTY());out.push(pRow(b,ca,cz));return}
    if(b.k==='band'){if(b.before>4)out.push(EMPTY());var sc=col(b.splitX),Lr=rowsOf(b.left,ca,Math.max(ca,sc-1)),Rr=rowsOf(b.right,sc,cz);
      for(var i=0;i<Math.max(Lr.length,Rr.length);i++){var a=Lr[i]||EMPTY(),c=Rr[i]||EMPTY();out.push({ht:Math.max(a.ht||15,c.ht||15),cells:a.cells.concat(c.cells),merges:a.merges.concat(c.merges)})}return}
    if(b.before>4)out.push(EMPTY());out=out.concat(tRows(b))});return out}
  var all=rowsOf(m.blocks,0,NC-1),rows=[],merges=[];
  all.forEach(function(o,r){var cs=o.cells.sort(function(a,b){return a.c-b.c}).map(function(k){var ref=cn(k.c)+(r+1);return '<c r="'+ref+'" s="'+k.s+'"'+(k.v===''||k.v==null?'/>':k.num?'><v>'+k.v+'</v></c>':' t="inlineStr"><is><t xml:space="preserve">'+X(k.v)+'</t></is></c>')}).join('');
    rows.push('<row r="'+(r+1)+'"'+(o.ht?' ht="'+o.ht+'" customHeight="1"':'')+'>'+cs+'</row>');o.merges.forEach(function(g){merges.push(cn(g[0])+(r+1)+':'+cn(g[1])+(r+1))})});
  var colsX='<cols>'+edges.slice(0,-1).map(function(e,i){var w=Math.max(2.6,(edges[i+1]-e)*0.52);return '<col min="'+(i+1)+'" max="'+(i+1)+'" width="'+w.toFixed(2)+'" customWidth="1"/>'}).join('')+'</cols>';
  var sheet='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheetPr><pageSetUpPr fitToPage="1"/></sheetPr><sheetViews><sheetView workbookViewId="0" showGridLines="0"/></sheetViews><sheetFormatPr defaultRowHeight="15"/>'+colsX+'<sheetData>'+rows.join('')+'</sheetData>'+(merges.length?'<mergeCells count="'+merges.length+'">'+merges.map(function(x){return '<mergeCell ref="'+x+'"/>'}).join('')+'</mergeCells>':'')+
    '<pageMargins left="'+(m.left/25.4).toFixed(2)+'" right="'+(m.left/25.4).toFixed(2)+'" top="0.6" bottom="0.6" header="0.3" footer="0.3"/><pageSetup paperSize="9" orientation="'+(m.W>m.H?'landscape':'portrait')+'" fitToWidth="1" fitToHeight="0"/></worksheet>';
  var styles='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fonts count="'+fonts.length+'">'+fonts.join('')+'</fonts><fills count="'+fills.length+'">'+fills.join('')+'</fills><borders count="'+borders.length+'">'+borders.join('')+'</borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="'+xfs.length+'">'+xfs.join('')+'</cellXfs><cellStyles count="1"><cellStyle name="표준" xfId="0" builtinId="0"/></cellStyles></styleSheet>';
  var z=new JSZip(),O='http://schemas.openxmlformats.org/';var sn=X(String(title||'양식').replace(/[\\\/\?\*\[\]:]/g,' ').slice(0,31)||'양식');
  z.file('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="'+O+'package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>');
  z.file('_rels/.rels','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="'+O+'package/2006/relationships"><Relationship Id="rId1" Type="'+O+'officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>');
  z.file('xl/workbook.xml','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="'+O+'spreadsheetml/2006/main" xmlns:r="'+O+'officeDocument/2006/relationships"><sheets><sheet name="'+sn+'" sheetId="1" r:id="rId1"/></sheets></workbook>');
  z.file('xl/_rels/workbook.xml.rels','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="'+O+'package/2006/relationships"><Relationship Id="rId1" Type="'+O+'officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="'+O+'officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>');
  z.file('xl/worksheets/sheet1.xml',sheet);z.file('xl/styles.xml',styles);
  return z.generateAsync({type:'blob',mimeType:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',compression:'DEFLATE'})}

/* ---------- 5. 한글(HWP·HWPX) — rhwp 엔진으로 문단·표를 직접 만들어요 ---------- */
var hwpP=null;function needHwp(){if(window.HLHWP)return Promise.resolve();if(hwpP)return hwpP;hwpP=new Promise(function(res,rej){var s=document.createElement('script');s.src=(HL.url?HL.url('/assets/js/hlhwp.js'):'/assets/js/hlhwp.js');s.onload=function(){res()};s.onerror=function(){hwpP=null;rej(new Error('한글 문서 엔진을 불러오지 못했어요. 인터넷 연결을 확인해 주세요.'))};document.head.appendChild(s)});return hwpP}
var HU=283.465;
async function toHwp(m,fmt,onProgress){await needHwp();var mod=await HLHWP.load(onProgress);var d=mod.HwpDocument.createEmpty();d.createBlankDocument();
  try{d.setPageDef(0,JSON.stringify({width:Math.round(m.W*HU),height:Math.round(m.H*HU),landscape:m.W>m.H,marginLeft:Math.round(m.left*HU),marginRight:Math.round(m.left*HU),marginTop:Math.round(12*HU),marginBottom:Math.round(12*HU),marginHeader:Math.round(8*HU),marginFooter:Math.round(8*HU)}))}catch(e){}
  var pi=0,reuse=true,pendBreak=false;
  function cf(b,sz,color){var o={bold:!!b,fontSize:Math.round(sz*100),textColor:color?'#'+color:'#000000'};return JSON.stringify(o)}
  function newPara(){if(reuse){reuse=false;return pi}var len=d.getParagraphLength(0,pi);var r=JSON.parse(d.splitParagraph(0,pi,len));pi=r.paraIdx;
    try{d.applyParaFormat(0,pi,JSON.stringify({alignment:'left',spacingBefore:0,marginLeft:0,pageBreakBefore:false}))}catch(e){}return pi}
  function para(runs,o){var p=newPara(),off=0;runs.forEach(function(r){var s=String(r.s).replace(/[\r\n\t]+/g,' ');if(!s)return;d.insertText(0,p,off,s);var n=[...s].length;try{d.applyCharFormat(0,p,off,off+n,cf(r.b,r.size,r.color))}catch(e){}off+=n});
    if(!off){try{d.applyCharFormat(0,p,0,0,cf(false,o.size||10))}catch(e){}}
    var pf={alignment:o.al==='center'?'center':o.al==='right'?'right':'left',spacingBefore:Math.round(Math.min(40,o.before||0)/PT*100*0.85)};if(o.ind)pf.marginLeft=Math.round(o.ind*HU*2);if(pendBreak){pf.pageBreakBefore=true;pendBreak=false}
    try{d.applyParaFormat(0,p,JSON.stringify(pf))}catch(e){}return p}
  function table(t,fl){var p=para([],{before:Math.max(0,(t.before||0)-3),size:4});var R=t.rows.length,C=t.cols.length;
    var T=JSON.parse(d.createTableEx(JSON.stringify({sectionIdx:0,paraIdx:p,charOffset:0,rowCount:R,colCount:C,treatAsChar:false})));var tp=T.paraIdx,ti=T.controlIdx||0;
    /* 합칠 칸 먼저 */
    t.rows.forEach(function(row,ri){var ci=0;row.cells.forEach(function(c){if(c.span>1){try{d.mergeTableCells(0,tp,ti,ri,ci,ri,Math.min(C-1,ci+c.span-1))}catch(e){}}ci+=c.span})});
    var n=JSON.parse(d.getTableDimensions(0,tp,ti)).cellCount,map={};for(var i=0;i<n;i++){var inf=JSON.parse(d.getCellInfo(0,tp,ti,i));map[inf.row+','+inf.col]=i}
    t.rows.forEach(function(row,ri){var ci=0;row.cells.forEach(function(c){var idx=map[ri+','+ci];var w=0;for(var k=0;k<c.span;k++)w+=t.cols[ci+k]||0;
      if(idx!=null){var props={width:Math.round(t.cols[ci]*HU),height:Math.round(Math.max(5,row.h)*HU),verticalAlign:1,paddingLeft:Math.round(1.6*HU),paddingRight:Math.round(1.6*HU),paddingTop:Math.round(0.5*HU),paddingBottom:Math.round(0.5*HU)};
        if(c.span===1)props.width=Math.round(w*HU);if(c.fill){props.fillType='solid';props.fillColor='#'+hexc(c.fill)}
        try{d.setCellProperties(0,tp,ti,idx,JSON.stringify(props))}catch(e){}
        var lines=String(c.t).split('\n'),cp=0;lines.forEach(function(line,li){if(li){var len=d.getCellParagraphLength(0,tp,ti,idx,cp);var rr=JSON.parse(d.splitParagraphInCell(0,tp,ti,idx,cp,len));cp=rr.cellParaIndex!=null?rr.cellParaIndex:cp+1}
          if(line){d.insertTextInCell(0,tp,ti,idx,cp,0,line);try{d.applyCharFormatInCell(0,tp,ti,idx,cp,0,[...line].length,cf(c.b,c.size,isDark(c.color)?null:hexc(c.color)))}catch(e){}}
          try{d.applyParaFormatInCell(0,tp,ti,idx,cp,JSON.stringify({alignment:c.al==='center'?'center':c.al==='right'?'right':'left',spacingBefore:0,marginLeft:0}))}catch(e){}})}
      ci+=c.span})});
    /* merged columns widths: set the other columns of the first row that had no single cell */
    try{if(fl)d.setTableProperties(0,tp,ti,JSON.stringify({textWrap:'Square',horzRelTo:'Para',horzAlign:'Right',vertRelTo:'Para',vertOffset:0,outerLeft:Math.round(3*HU)}));
      else if(t.right||t.x>m.W*0.4)d.setTableProperties(0,tp,ti,JSON.stringify({horzAlign:'Right'}));else if(Math.abs((t.x+t.cols.reduce(function(a,b){return a+b},0)/2)-m.W/2)<5&&t.cols.reduce(function(a,b){return a+b},0)<m.W-2*m.left-4)d.setTableProperties(0,tp,ti,JSON.stringify({horzAlign:'Center'}))}catch(e){}
    pi=d.getParagraphCount(0)-1;reuse=pi>tp}
  function emit(blocks){blocks.forEach(function(b){if(b.k==='pb'){pendBreak=true;return}if(b.k==='t'){table(b);return}
    if(b.k==='band'){var R=b.right;if(R.length===1&&R[0].k==='t'){R[0].before=b.before;table(R[0],true);emit(b.left)}else{emit(b.left);emit(R)}return}
    para(b.runs,{al:b.al,before:b.before,ind:b.ind,size:b.size})})}
  emit(m.blocks);
  var out=fmt==='hwpx'?d.exportHwpx():d.exportHwp();try{d.free()}catch(e){}return new Blob([out],{type:fmt==='hwpx'?'application/hwp+zip':'application/x-hwp'})}

/* ---------- 6. 버튼 ---------- */
var CSS='.hlo{margin-top:10px;padding:10px 12px;border:1px dashed var(--line-s,#D5DAE3);border-radius:12px}.hlo b{display:block;font-size:13.5px;margin-bottom:6px}.hlo .row{display:flex;flex-wrap:wrap;gap:6px}.hlo .btn{flex:0 1 auto}.hlo p{margin:6px 0 0;font-size:12.5px;color:var(--muted,#6B7684);line-height:1.5}';
function addUI(o){var pdf=o.pdf;if(!pdf||!pdf.parentNode||pdf.parentNode.querySelector('.hlo')||document.querySelector('.hlo'))return;
  if(!document.getElementById('hlo-css')){var st=document.createElement('style');st.id='hlo-css';st.textContent=CSS;document.head.appendChild(st)}
  var hasDocx=!!document.getElementById('docx');var box=document.createElement('div');box.className='hlo';
  var kinds=[['hwp','한글 (.hwp)'],['hwpx','한글 (.hwpx)']].concat(hasDocx?[]:[['docx','워드 (.docx)']]).concat([['xlsx','엑셀 (.xlsx)']]);
  box.innerHTML='<b>고쳐 쓸 수 있는 파일로 받기</b><div class="row">'+kinds.map(function(k){return '<button type="button" class="btn ghost sm" data-hlo="'+k[0]+'">'+k[1]+'</button>'}).join('')+'</div><p>입력한 내용 그대로 한글·워드·엑셀 파일로 받아서 바로 고칠 수 있어요. 도장·서명 그림은 PDF에만 들어가요. 한글 파일은 처음 한 번 문서 엔진(약 4MB)을 받아요.</p><p class="hlo-st" role="status" aria-live="polite"></p>';
  var host=pdf.closest('.btns')||pdf.parentNode;host.parentNode.insertBefore(box,host.nextSibling);
  var stEl=box.querySelector('.hlo-st');
  Array.prototype.forEach.call(box.querySelectorAll('[data-hlo]'),function(btn){var fmt=btn.getAttribute('data-hlo');
    var run=async function(){stEl.textContent='';var v=D.val(o.root||document);var doc=await o.build(v);var m=model(doc);if(!m.blocks.length)throw new Error('파일에 넣을 내용이 없어요. 칸을 먼저 채워 주세요.');
      var name=(o.name?o.name(v):document.title.split('|')[0].trim())||'문서';name=String(name).replace(/[\\\/:*?"<>|]+/g,' ').trim()||'문서';var blob;
      if(fmt==='docx')blob=await toDocx(m,name);else if(fmt==='xlsx')blob=await toXlsx(m,name);
      else blob=await toHwp(m,fmt,function(a,b){stEl.textContent='한글 문서 엔진 받는 중… '+(b?Math.round(a/b*100)+'%':'')});
      HL.download(blob,name+'.'+fmt);try{if(window.gtag)gtag('event','office_download',{format:fmt,tool:location.pathname})}catch(e){}stEl.textContent=name+'.'+fmt+' 파일을 받았어요.'};
    btn.onclick=HL.run?HL.run(btn,run,'만드는 중…'):function(){run().catch(function(e){stEl.textContent=e.message})}})}
var oSetup=D.setup;D.setup=function(o){var r=oSetup.apply(this,arguments);try{addUI(o||{})}catch(e){console.warn(e)}return r};
window.HLOffice={model:model,docx:toDocx,xlsx:toXlsx,hwp:toHwp};
})();
