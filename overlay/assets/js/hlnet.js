/* 홍라이프 친구 대국 연결 (WebRTC, PeerJS 무료 연결 도우미) — 홍오목·홍장기 공용 (2026-12-23) */
(function(){
'use strict';
var LIB='https://cdn.jsdelivr.net/npm/peerjs@1.5.4/dist/peerjs.min.js',loading=null;
function load(){if(window.Peer)return Promise.resolve();if(loading)return loading;loading=new Promise(function(ok,no){var s=document.createElement('script');s.src=LIB;s.async=true;s.onload=function(){window.Peer?ok():no(new Error('연결 도구를 불러오지 못했어요'))};s.onerror=function(){loading=null;no(new Error('연결 도구를 불러오지 못했어요. 인터넷 연결을 확인해 주세요.'))};document.head.appendChild(s)});return loading}
function code(){var a='abcdefghjkmnpqrstuvwxyz23456789',s='';var r=new Uint32Array(6);(window.crypto||{getRandomValues:function(x){for(var i=0;i<x.length;i++)x[i]=Math.random()*1e9;return x}}).getRandomValues(r);for(var i=0;i<6;i++)s+=a[r[i]%a.length];return s}
var CFG={config:{iceServers:[{urls:'stun:stun.l.google.com:19302'},{urls:'stun:stun1.l.google.com:19302'}]}};
function wire(conn,h,st){conn.on('open',function(){st.conn=conn;h.onOpen&&h.onOpen()});conn.on('data',function(d){try{h.onData&&h.onData(typeof d==='string'?JSON.parse(d):d)}catch(e){}});conn.on('close',function(){if(st.conn===conn){st.conn=null;h.onClose&&h.onClose()}});conn.on('error',function(e){h.onError&&h.onError(e)})}
function errText(e){var t=e&&e.type;if(t==='peer-unavailable')return '방을 찾지 못했어요. 친구가 방을 닫았거나 주소가 틀렸어요.';if(t==='network'||t==='server-error'||t==='socket-error')return '연결 도우미 서버에 닿지 못했어요. 잠시 뒤 다시 해 보세요.';if(t==='browser-incompatible')return '이 브라우저는 친구 대국을 지원하지 않아요.';return '연결에 문제가 생겼어요'+(t?' ('+t+')':'')+'.'}
/* 방 만들기 */
function host(prefix,h){var st={conn:null,peer:null,code:code()};
 return load().then(function(){return new Promise(function(ok,no){var p=new window.Peer(prefix+'-'+st.code,CFG);st.peer=p;
  p.on('open',function(){ok(api(st))});p.on('connection',function(conn){if(st.conn){try{conn.on('open',function(){conn.send(JSON.stringify({t:'full'}));setTimeout(function(){conn.close()},300)})}catch(e){}return}wire(conn,h,st)});
  p.on('error',function(e){if(!st.peer.open)no(new Error(errText(e)));else h.onError&&h.onError(new Error(errText(e)))});
  p.on('disconnected',function(){try{p.reconnect()}catch(e){}})})})}
/* 방 들어가기 */
function join(prefix,c,h){var st={conn:null,peer:null,code:c};
 return load().then(function(){return new Promise(function(ok,no){var p=new window.Peer(CFG);st.peer=p;var done=false;
  p.on('open',function(){var conn=p.connect(prefix+'-'+c,{reliable:true});wire(conn,{onOpen:function(){done=true;ok(api(st));h.onOpen&&h.onOpen()},onData:h.onData,onClose:h.onClose,onError:h.onError},st);setTimeout(function(){if(!done)no(new Error('친구 기기와 연결하지 못했어요. 같은 와이파이·회사망에서 막혔을 수 있어요. 휴대폰 데이터로 바꿔 다시 해 보세요.'))},15000)});
  p.on('error',function(e){if(!done)no(new Error(errText(e)));else h.onError&&h.onError(new Error(errText(e)))})})})}
function api(st){return {code:st.code,send:function(o){if(st.conn&&st.conn.open)st.conn.send(JSON.stringify(o))},connected:function(){return !!(st.conn&&st.conn.open)},close:function(){try{st.conn&&st.conn.close()}catch(e){}try{st.peer&&st.peer.destroy()}catch(e){}st.conn=null}}}
function link(c){var u=new URL(location.href);u.search='';u.hash='';u.searchParams.set('room',c);return u.toString()}
function roomParam(){var m=/[?&]room=([a-z0-9]{6})\b/.exec(location.search);return m?m[1]:null}
function share(url,title){if(navigator.share){return navigator.share({title:title,text:title+' — 이 링크를 열면 바로 같이 둬요',url:url}).then(function(){return 'shared'}).catch(function(){return copy(url)})}return copy(url)}
function copy(t){if(navigator.clipboard&&navigator.clipboard.writeText)return navigator.clipboard.writeText(t).then(function(){return 'copied'}).catch(function(){return fallback(t)});return Promise.resolve(fallback(t))}
function fallback(t){var a=document.createElement('textarea');a.value=t;a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();var ok=false;try{ok=document.execCommand('copy')}catch(e){}a.remove();return ok?'copied':'fail'}
window.HLNet={load:load,host:host,join:join,link:link,roomParam:roomParam,share:share,copy:copy};
})();
