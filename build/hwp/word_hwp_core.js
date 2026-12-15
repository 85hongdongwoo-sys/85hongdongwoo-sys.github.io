/* 워드↔한글 변환 핵심 (브라우저 안에서만). HLHWP(rhwp)·HLK·JSZip 필요 */
var WH=(function(){'use strict';
var W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';
function kids(n,name){var o=[];for(var c=n.firstChild;c;c=c.nextSibling)if(c.nodeType===1&&(!name||c.localName===name))o.push(c);return o}
function kid(n,name){for(var c=n.firstChild;c;c=c.nextSibling)if(c.nodeType===1&&c.localName===name)return c;return null}
function wv(n){return n?(n.getAttributeNS(W,'val')||n.getAttribute('w:val')):null}
function onoff(n){if(!n)return null;var v=wv(n);return !(v==='0'||v==='false'||v==='none')}
var EXT={png:'image/png',jpg:'image/jpeg',jpeg:'image/jpeg',gif:'image/gif',bmp:'image/bmp'};

/* ── 워드(.docx) 읽기 → 블록 ── */
async function readDocx(file){await HL.need('jszip');var z=await JSZip.loadAsync(await HL.read(file));
  var f=z.file('word/document.xml');if(!f)throw new Error('워드(.docx) 본문을 찾지 못했어요. .doc라면 워드에서 .docx로 저장한 뒤 넣어 주세요.');
  var P=new DOMParser();var doc=P.parseFromString(await f.async('string'),'application/xml');
  var rels={};var rf=z.file('word/_rels/document.xml.rels');if(rf){var rx=P.parseFromString(await rf.async('string'),'application/xml');var rr=rx.getElementsByTagName('Relationship');for(var i=0;i<rr.length;i++)rels[rr[i].getAttribute('Id')]=rr[i].getAttribute('Target')}
  /* 스타일의 굵게·크기 (제목 스타일 등) */
  var sty={};var sf=z.file('word/styles.xml');if(sf){var sx=P.parseFromString(await sf.async('string'),'application/xml');var ss=sx.getElementsByTagNameNS(W,'style');for(var j=0;j<ss.length;j++){var s=ss[j],id=s.getAttributeNS(W,'styleId')||s.getAttribute('w:styleId'),rp=kid(s,'rPr'),pp=kid(s,'pPr');var o={};if(rp){var b=kid(rp,'b');if(b)o.b=onoff(b);var it=kid(rp,'i');if(it)o.i=onoff(it);var sz=kid(rp,'sz');if(sz)o.sz=+wv(sz);var col=kid(rp,'color');if(col&&/^[0-9a-f]{6}$/i.test(wv(col)))o.color=wv(col)}if(pp){var jc=kid(pp,'jc');if(jc)o.jc=wv(jc)}sty[id]=o}}
  var defSz=null;if(sf){try{var sx2=P.parseFromString(await sf.async('string'),'application/xml');var dd=sx2.getElementsByTagNameNS(W,'rPrDefault')[0];var ds=dd&&dd.getElementsByTagNameNS(W,'sz')[0];if(ds)defSz=+wv(ds)}catch(e){}}
  var body=doc.getElementsByTagNameNS(W,'body')[0];var out=[];var imgs=[];
  async function media(rid){var t=rels[rid];if(!t)return null;var path=t.charAt(0)==='/'?t.slice(1):'word/'+t.replace(/^\.\//,'');var mf=z.file(path);if(!mf)return null;var ext=(path.split('.').pop()||'').toLowerCase();if(ext==='jpeg')ext='jpg';if(!EXT[ext])return null;return{bytes:await mf.async('uint8array'),ext:ext}}
  function runProps(r,base){var o={b:base.b,i:base.i,u:false,sz:base.sz||defSz,color:base.color};var rp=kid(r,'rPr');if(rp){var rs=kid(rp,'rStyle');if(rs&&sty[wv(rs)]){var so=sty[wv(rs)];if(so.b!=null)o.b=so.b;if(so.i!=null)o.i=so.i;if(so.sz)o.sz=so.sz;if(so.color)o.color=so.color}var b=kid(rp,'b');if(b)o.b=onoff(b);var it=kid(rp,'i');if(it)o.i=onoff(it);var u=kid(rp,'u');if(u)o.u=onoff(u);var sz=kid(rp,'sz');if(sz)o.sz=+wv(sz);var c=kid(rp,'color');if(c&&/^[0-9a-f]{6}$/i.test(wv(c)))o.color=wv(c)}return o}
  async function para(p){var pp=kid(p,'pPr'),base={},jc=null;if(pp){var ps=kid(pp,'pStyle');if(ps&&sty[wv(ps)]){base=Object.assign({},sty[wv(ps)]);jc=base.jc||null}var j=kid(pp,'jc');if(j)jc=wv(j);var prp=kid(pp,'rPr')}
    var runs=[],pics=[];
    async function walk(n){for(var c=n.firstChild;c;c=c.nextSibling){if(c.nodeType!==1)continue;var ln=c.localName;
      if(ln==='r'){var pr=runProps(c,base),t='';for(var k=c.firstChild;k;k=k.nextSibling){if(k.nodeType!==1)continue;var kl=k.localName;if(kl==='t')t+=k.textContent;else if(kl==='tab')t+='    ';else if(kl==='br'||kl==='cr')t+=' ';else if(kl==='drawing'||kl==='pict'){var bl=k.getElementsByTagNameNS('*','blip')[0];var rid=bl&&(bl.getAttributeNS('http://schemas.openxmlformats.org/officeDocument/2006/relationships','embed')||bl.getAttribute('r:embed'));if(!rid){var im=k.getElementsByTagNameNS('*','imagedata')[0];rid=im&&(im.getAttributeNS('http://schemas.openxmlformats.org/officeDocument/2006/relationships','id')||im.getAttribute('r:id'))}var ex=k.getElementsByTagNameNS('*','extent')[0];var m=rid?await media(rid):null;if(m)pics.push({bytes:m.bytes,ext:m.ext,cx:ex?+ex.getAttribute('cx'):0,cy:ex?+ex.getAttribute('cy'):0})}}
        if(t)runs.push(Object.assign({t:t},pr))}
      else if(ln==='hyperlink'||ln==='ins'||ln==='smartTag'||ln==='sdt'||ln==='sdtContent'||ln==='fldSimple')await walk(c)}}
    await walk(p);
    /* 같은 모양 이어 붙이기 */
    var m2=[];runs.forEach(function(r){var l=m2[m2.length-1];if(l&&l.b==r.b&&l.i==r.i&&l.u==r.u&&l.sz==r.sz&&l.color==r.color)l.t+=r.t;else m2.push(r)});
    var al={center:'center',right:'right',end:'right',both:'justify',distribute:'distribute',left:'left',start:'left'}[jc]||null;
    out.push({t:'p',runs:m2,align:al});pics.forEach(function(x){out.push({t:'img',bytes:x.bytes,ext:x.ext,cx:x.cx,cy:x.cy})})}
  function cellText(tc){var a=[];kids(tc,'p').forEach(function(p){a.push(p.textContent)});kids(tc,'tbl').forEach(function(t){a.push(t.textContent)});return a.join('\n').replace(/\s+$/,'')}
  function table(tb){var rows=[];kids(tb,'tr').forEach(function(tr){var row=[];kids(tr,'tc').forEach(function(tc){var pr=kid(tc,'tcPr'),span=1,vm=null;if(pr){var g=kid(pr,'gridSpan');if(g)span=+wv(g)||1;var v=kid(pr,'vMerge');if(v)vm=wv(v)||'continue'}var tx=vm==='continue'?'':cellText(tc);row.push(tx);for(var s=1;s<span;s++)row.push('')});rows.push(row)});
    var C=Math.max.apply(null,rows.map(function(r){return r.length}).concat([1]));rows.forEach(function(r){while(r.length<C)r.push('')});if(rows.length)out.push({t:'tbl',rows:rows})}
  async function block(n){for(var c=n.firstChild;c;c=c.nextSibling){if(c.nodeType!==1)continue;if(c.localName==='p')await para(c);else if(c.localName==='tbl')table(c);else if(c.localName==='sdt'){var sc=kid(c,'sdtContent');if(sc)await block(sc)}}}
  await block(body);
  while(out.length&&out[out.length-1].t==='p'&&!out[out.length-1].runs.length)out.pop();
  return out}

/* ── 블록 → 한글(.hwp / .hwpx) ── */
async function toHwp(blocks,o){o=o||{};var m=await HLHWP.load(o.onProgress);var d=m.HwpDocument.createEmpty();d.createBlankDocument();var p=0,st={p:0,t:0,i:0,skip:0};
  function splitAt(len){var r=JSON.parse(d.splitParagraph(0,p,len));p=r.paraIdx}
  for(var bi=0;bi<blocks.length;bi++){var b=blocks[bi];
    if(b.t==='p'){var text=b.runs.map(function(r){return r.t}).join('');var L=[...text].length;
      if(L){d.insertText(0,p,0,text);try{d.applyCharFormat(0,p,0,L,JSON.stringify({bold:false,italic:false,underline:false,fontSize:1000,textColor:'#000000'}))}catch(e){}if(o.style!==false){var at=0;b.runs.forEach(function(r){var n=[...r.t].length,pr={};if(r.b)pr.bold=true;if(r.i)pr.italic=true;if(r.u)pr.underline=true;if(r.sz&&r.sz!==20)pr.fontSize=Math.round(r.sz*50);if(r.color&&r.color.toLowerCase()!=='000000'&&r.color!=='auto')pr.textColor='#'+r.color.toLowerCase();if(Object.keys(pr).length){try{d.applyCharFormat(0,p,at,at+n,JSON.stringify(pr))}catch(e){}}at+=n})}}
      try{d.applyParaFormat(0,p,JSON.stringify({alignment:(o.style!==false&&b.align)||'justify'}))}catch(e){}
      st.p++;splitAt(L)}
    else if(b.t==='tbl'){var R=b.rows.length,C=b.rows[0].length;try{var T=JSON.parse(d.createTable(0,p,0,R,C));for(var r=0;r<R;r++)for(var c=0;c<C;c++){var v=String(b.rows[r][c]||'').replace(/[\r\n\t]+/g,' ').trim();if(v)d.insertTextInCell(0,T.paraIdx,T.controlIdx||0,r*C+c,0,0,v)}
        if(o.style!==false){for(var c2=0;c2<C;c2++){var hv=String(b.rows[0][c2]||'').replace(/[\r\n\t]+/g,' ').trim();if(hv){try{d.applyCharFormatInCell(0,T.paraIdx,T.controlIdx||0,c2,0,0,[...hv].length,JSON.stringify({bold:true}))}catch(e){}}}}
        p=T.paraIdx+1;if(p>=d.getParagraphCount(0)){p=d.getParagraphCount(0)-1;splitAt(d.getParagraphLength(0,p))}st.t++}catch(e){st.skip++}}
    else if(b.t==='img'){try{var dim=await imgSize(b.bytes,b.ext);var wHu=b.cx?Math.round(b.cx/127):dim.w*75,hHu=b.cy?Math.round(b.cy/127):dim.h*75;var MAXW=42520;if(wHu>MAXW){hHu=Math.round(hHu*MAXW/wHu);wHu=MAXW}
        var res=JSON.parse(d.insertPicture(0,p,0,'[]',b.bytes,wHu,hHu,dim.w,dim.h,b.ext==='jpg'?'jpg':b.ext,'그림',0,0));try{d.setPictureProperties(0,res.paraIdx,res.controlIdx||0,JSON.stringify({treatAsChar:true}))}catch(e){}
        p=res.paraIdx;try{d.applyParaFormat(0,p,JSON.stringify({alignment:'center'}))}catch(e){}var r2=JSON.parse(d.splitParagraph(0,p,res.logicalOffset||1));p=r2.paraIdx;st.i++}catch(e){st.skip++}}
    if(o.onBlock&&bi%40===0)await o.onBlock(bi,blocks.length)}
  var out=o.fmt==='hwpx'?d.exportHwpx():d.exportHwp();var n=d.pageCount();try{d.free()}catch(e){}return{bytes:out,pages:n,stat:st}}
function imgSize(bytes,ext){return new Promise(function(res){var u=URL.createObjectURL(new Blob([bytes],{type:EXT[ext]||'image/png'}));var im=new Image();im.onload=function(){res({w:im.naturalWidth||100,h:im.naturalHeight||100});URL.revokeObjectURL(u)};im.onerror=function(){res({w:100,h:100});URL.revokeObjectURL(u)};im.src=u})}

/* ── 한글(.hwp/.hwpx) 읽기 → 블록 ── */
async function readHwp(file,o){o=o||{};var h=await HLHWP.open(file,o.onProgress);var d=h.doc,out=[];
  if(!d){var t=HLK.all(h);HLK.splitText(t).forEach(function(s){out.push({t:'p',runs:s?[{t:s}]:[]})});return{blocks:out,h:h}}
  var cs=[];try{cs=JSON.parse(d.getControls())}catch(e){}
  var byPara={};cs.forEach(function(c){if(c.ctrlId==='tbl'||c.ctrlId==='gso'){var k=(c.list||0)+':'+c.para;(byPara[k]=byPara[k]||[]).push(c)}});
  var shapeCache={};function shape(s,pi,off,id){if(shapeCache[id])return shapeCache[id];var j={};try{j=JSON.parse(d.getCharPropertiesAt(s,pi,off))}catch(e){}var r={b:!!j.bold,i:!!j.italic,u:!!j.underline,sz:j.fontSize?Math.round(j.fontSize/50):null,color:j.textColor&&j.textColor!=='#000000'?j.textColor.replace('#',''):null};shapeCache[id]=r;return r}
  var SC=d.getSectionCount();
  for(var s=0;s<SC;s++){var PC=d.getParagraphCount(s);for(var pi=0;pi<PC;pi++){var L=d.getParagraphLength(s,pi),text='';try{text=L?String(d.getTextRange(s,pi,0,L)):''}catch(e){}
      text=text.replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f￼]/g,'');var runs=[];
      if(text){var rr=[];try{rr=JSON.parse(d.getCharShapeRuns(s,pi,0,L))}catch(e){}
        if(o.style!==false&&rr.length&&[...text].length===L){var chars=[...text];rr.forEach(function(r){var seg=chars.slice(r.startOffset,r.endOffset).join('');if(!seg)return;var sp=shape(s,pi,r.startOffset,r.charShapeId);runs.push(Object.assign({t:seg},sp))})}
        else runs=[{t:text}]}
      var al=null;try{al=JSON.parse(d.getParaPropertiesAt(s,pi)).alignment}catch(e){}
      var ctl=byPara[s+':'+pi]||[];
      if(runs.length||!ctl.length)out.push({t:'p',runs:runs,align:al});
      ctl.forEach(function(c){if(c.ctrlId==='tbl'){try{var dim=JSON.parse(d.getTableDimensions(s,pi,c.controlIndex));var g=[];for(var r=0;r<dim.rowCount;r++)g.push(new Array(dim.colCount).fill(''));
          for(var ci=0;ci<dim.cellCount;ci++){var inf=JSON.parse(d.getCellInfo(s,pi,c.controlIndex,ci));var n=d.getCellParagraphCount(s,pi,c.controlIndex,ci),ps=[];for(var j=0;j<n;j++){var LL=d.getCellParagraphLength(s,pi,c.controlIndex,ci,j);ps.push(LL?String(d.getTextInCell(s,pi,c.controlIndex,ci,j,0,LL)):'')}if(g[inf.row])g[inf.row][inf.col]=ps.join('\n').replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f￼]/g,'').trim()}
          out.push({t:'tbl',rows:g})}catch(e){}}
        else{try{var mime=d.getControlImageMime(s,pi,'[]',c.controlIndex);if(!mime||!/png|jpe?g|gif|bmp/.test(mime))return;var bytes=d.getControlImageData(s,pi,'[]',c.controlIndex);if(!bytes||!bytes.length)return;var ext=/png/.test(mime)?'png':/gif/.test(mime)?'gif':/bmp/.test(mime)?'bmp':'jpg';var w=(c.props&&c.props.Width)||0,hh=(c.props&&c.props.Height)||0;out.push({t:'img',bytes:bytes,ext:ext,cx:w*127,cy:hh*127})}catch(e){}}})}}
  while(out.length&&out[out.length-1].t==='p'&&!out[out.length-1].runs.length)out.pop();
  return{blocks:out,h:h}}

/* ── 블록 → 워드(.docx) ── */
function esc(t){return String(t).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g,'')}
async function toDocx(blocks,o){o=o||{};await HL.need('jszip');var z=new JSZip(),rels=[],media=0,exts={},st={p:0,t:0,i:0};var body='';
  var FONT='<w:rFonts w:ascii="맑은 고딕" w:hAnsi="맑은 고딕" w:eastAsia="맑은 고딕"/>';
  blocks.forEach(function(b){
    if(b.t==='p'){var jc=b.align&&b.align!=='justify'&&o.style!==false?'<w:pPr><w:jc w:val="'+({center:'center',right:'right',distribute:'distribute',left:'left'}[b.align]||'left')+'"/></w:pPr>':'';
      var rs=b.runs.map(function(r){var pr='';if(o.style!==false){if(r.b)pr+='<w:b/>';if(r.i)pr+='<w:i/>';if(r.u)pr+='<w:u w:val="single"/>';if(r.color&&/^[0-9a-f]{6}$/i.test(r.color))pr+='<w:color w:val="'+r.color+'"/>';if(r.sz&&r.sz>=8&&r.sz<=200&&r.sz!==20)pr+='<w:sz w:val="'+r.sz+'"/><w:szCs w:val="'+r.sz+'"/>'}return '<w:r><w:rPr>'+FONT+pr+'</w:rPr><w:t xml:space="preserve">'+esc(r.t)+'</w:t></w:r>'}).join('');
      body+='<w:p>'+jc+rs+'</w:p>';st.p++}
    else if(b.t==='tbl'){var C=b.rows[0]?b.rows[0].length:1,cw=Math.floor(9026/C);
      body+='<w:tbl><w:tblPr><w:tblW w:w="5000" w:type="pct"/><w:tblBorders>'+['top','left','bottom','right','insideH','insideV'].map(function(x){return '<w:'+x+' w:val="single" w:sz="4" w:space="0" w:color="808080"/>'}).join('')+'</w:tblBorders><w:tblCellMar><w:left w:w="100" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>'+new Array(C).fill('<w:gridCol w:w="'+cw+'"/>').join('')+'</w:tblGrid>'
        +b.rows.map(function(row,ri){return '<w:tr>'+row.map(function(v){var ls=String(v||'').split('\n');return '<w:tc><w:tcPr><w:tcW w:w="'+cw+'" w:type="dxa"/></w:tcPr>'+ls.map(function(l){return '<w:p><w:r><w:rPr>'+FONT+(ri===0&&o.style!==false?'<w:b/>':'')+'</w:rPr><w:t xml:space="preserve">'+esc(l)+'</w:t></w:r></w:p>'}).join('')+'</w:tc>'}).join('')+'</w:tr>'}).join('')+'</w:tbl><w:p/>';st.t++}
    else if(b.t==='img'){media++;var id='rIdImg'+media,nm='image'+media+'.'+b.ext;z.file('word/media/'+nm,b.bytes);exts[b.ext]=1;rels.push('<Relationship Id="'+id+'" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/'+nm+'"/>');
      var cx=b.cx||1905000,cy=b.cy||1428750,MAX=5731510;if(cx>MAX){cy=Math.round(cy*MAX/cx);cx=MAX}
      body+='<w:p><w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="'+cx+'" cy="'+cy+'"/><wp:docPr id="'+media+'" name="그림 '+media+'"/><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="'+media+'" name="'+nm+'"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="'+id+'"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="'+cx+'" cy="'+cy+'"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>';st.i++}});
  var ct='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'+Object.keys(exts).map(function(e){return '<Default Extension="'+e+'" ContentType="'+EXT[e]+'"/>'}).join('')+'<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>';
  z.file('[Content_Types].xml',ct);
  z.file('_rels/.rels','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>');
  z.file('docProps/core.xml','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>'+esc(o.title||'')+'</dc:title><dc:creator>홍라이프 도구</dc:creator></cp:coreProperties>');
  z.file('word/styles.xml','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="맑은 고딕" w:hAnsi="맑은 고딕" w:eastAsia="맑은 고딕" w:cs="맑은 고딕"/><w:sz w:val="20"/><w:szCs w:val="20"/><w:lang w:val="ko-KR" w:eastAsia="ko-KR"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="80" w:line="320" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style></w:styles>');
  z.file('word/_rels/document.xml.rels','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdSt" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'+rels.join('')+'</Relationships>');
  z.file('word/document.xml','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"><w:body>'+(body||'<w:p/>')+'<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="851" w:footer="992" w:gutter="0"/></w:sectPr></w:body></w:document>');
  var bytes=await z.generateAsync({type:'uint8array',compression:'DEFLATE',mimeType:'application/vnd.openxmlformats-officedocument.wordprocessingml.document'});return{bytes:bytes,stat:st}}

return{readDocx:readDocx,toHwp:toHwp,readHwp:readHwp,toDocx:toDocx}})();
