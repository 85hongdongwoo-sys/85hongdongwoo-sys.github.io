// 이사 체크리스트·평수 도구 아래 「이사 짐, 몇 톤 트럭에 들어갈까」 칸 — 단추를 누를 때만 move3d.js(three.js)를 불러온다.
(function () {
  if (document.getElementById('mv3')) return;
  var tool = document.getElementById('tool');
  if (!tool) return;
  var css = document.createElement('style');
  css.textContent =
    '#mv3 h2{margin:0 0 4px}#mv3 .mv3-lead{margin:0;color:#5b6290;font-size:14.5px}' +
    'html:root body #mv3-go{min-height:34px;height:auto;width:auto;min-width:0;margin:10px 0 0;font:inherit;font-size:13.5px;font-weight:400;line-height:1.2;padding:8px 14px;border-radius:9px;border:1px solid #c9c5f3;background:#f6f6ff;color:#3c3489;cursor:pointer;box-shadow:none;text-transform:none;letter-spacing:0}' +
    'html:root body #mv3-go:hover{background:#efeefe}' +
    '.mv3-grid{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:14px;margin-top:12px}@media (max-width:820px){.mv3-grid{grid-template-columns:1fr}}' +
    '.mv3-stage{position:relative;height:420px;border-radius:14px;overflow:hidden;background:linear-gradient(#e9ecfb,#f6f5f1)}@media (max-width:600px){.mv3-stage{height:340px}}' +
    '.mv3-stage canvas{display:block;width:100%;height:100%;touch-action:none}.mv3-wait{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:#5b6290;font-size:13px}' +
    '.mv3-hint{position:absolute;left:10px;bottom:8px;font-size:12px;color:#5d6290;pointer-events:none}' +
    '.mv3-trk{position:absolute;left:10px;top:10px;display:flex;gap:6px;flex-wrap:wrap;z-index:1}' +
    'html:root body .mv3-trk button{min-height:32px;height:auto;width:auto;min-width:0;margin:0;font:inherit;font-size:13px;font-weight:400;padding:5px 12px;border-radius:999px;border:1px solid #c9c5f3;background:#fff;color:#3c3489;cursor:pointer;box-shadow:none;text-transform:none;letter-spacing:0}' +
    'html:root body .mv3-trk button[aria-pressed=true]{background:#5a5fc8;border-color:#5a5fc8;color:#fff}' +
    '.mv3-sum{border:1px solid #e3e5f4;border-radius:14px;padding:12px 14px;margin-top:10px;font-size:14px;color:#1c2140}' +
    '.mv3-big{font-size:20px;font-weight:500;color:#3c3489;margin:2px 0}.mv3-sum p{margin:4px 0 0;color:#5b6290;font-size:13.5px}' +
    '.mv3-meter{height:10px;border-radius:999px;background:#eef0fc;overflow:hidden;margin:8px 0 4px}.mv3-meter i{display:block;height:100%;background:#6a6fd6;border-radius:999px;transition:width .4s}.mv3-meter.over i{background:#d6456b}' +
    '.mv3-sum .mv3-left{color:#b03a5b}' +
    '.mv3-sub{margin:0 0 6px;font-size:13.5px;color:#5b6290}.mv3-pre{display:flex;gap:6px;flex-wrap:wrap}' +
    'html:root body .mv3-pre button{min-height:32px;height:auto;width:auto;min-width:0;margin:0;font:inherit;font-size:13px;font-weight:400;padding:4px 12px;border-radius:999px;border:1px solid #dfe2f5;background:#eef0fc;color:#1c2140;cursor:pointer;box-shadow:none;text-transform:none;letter-spacing:0}' +
    '.mv3-grp{margin-top:10px;font-size:12.5px;color:#7a80aa}' +
    '.mv3-it{display:flex;align-items:center;gap:8px;padding:5px 0;border-bottom:1px solid #eceef8}.mv3-it span{flex:1;font-size:14.5px;color:#1c2140}.mv3-it small{display:block;color:#7a80aa;font-size:12px}' +
    '.mv3-n{display:flex;align-items:center;gap:4px}' +
    'html:root body .mv3-n button{width:34px;min-width:34px;height:34px;min-height:34px;margin:0;padding:0;font:inherit;font-size:17px;font-weight:400;line-height:1;border-radius:9px;border:1px solid #dfe2f5;background:#fbfbff;color:#1c2140;cursor:pointer;box-shadow:none}' +
    '.mv3-n output{width:28px;text-align:center;font-variant-numeric:tabular-nums;font-size:14.5px}' +
'html:root body .mv3-ed{min-height:0;height:auto;width:auto;min-width:0;margin:0 0 0 4px;padding:1px 6px;font:inherit;font-size:11.5px;font-weight:400;border-radius:6px;border:1px solid #dfe2f5;background:#fff;color:#4d52a8;cursor:pointer;box-shadow:none;text-transform:none;letter-spacing:0}' +
    '.mv3-edf{display:flex;gap:6px;align-items:flex-end;flex-wrap:wrap;padding:6px 0 8px;border-bottom:1px solid #eceef8;font-size:12px;color:#5b6290}.mv3-edf label{display:flex;flex-direction:column;gap:2px;margin:0;font-weight:400}' +
    'html:root body .mv3-edf input,html:root body .mv3-addf input:not([type=checkbox]){width:78px;min-height:36px;height:auto;margin:0;padding:6px 8px;font:inherit;font-size:16px;font-weight:400;border-radius:8px;border:1px solid #d6d3f5;background:#fbfbff;color:#1c2140;box-shadow:none}' +
    '.mv3-add{margin-top:12px;border:1px solid #e3e5f4;border-radius:12px;padding:8px 12px}.mv3-add summary{cursor:pointer;font-size:14px;color:#3c3489}' +
    '.mv3-addf{display:flex;flex-direction:column;gap:8px;margin-top:8px;font-size:12.5px;color:#5b6290}.mv3-addf label{display:flex;flex-direction:column;gap:2px;margin:0;font-weight:400}html:root body .mv3-addf label>input[data-a=n]{width:100%}' +
    '.mv3-3{display:flex;gap:8px;flex-wrap:wrap;align-items:flex-end}.mv3-addf .mv3-chk{flex-direction:row;align-items:center;gap:6px;min-height:36px}' +
    'html:root body .mv3-addf [data-add]{align-self:flex-start;min-height:34px;height:auto;width:auto;min-width:0;margin:0;font:inherit;font-size:13px;font-weight:400;padding:6px 14px;border-radius:9px;border:1px solid #c9c5f3;background:#f6f6ff;color:#3c3489;cursor:pointer;box-shadow:none;text-transform:none;letter-spacing:0}' +
    '.mv3-err{color:#b03a5b;font-size:12.5px;margin:0}' +
    '.mv3-nt{font-size:12px;color:#7a80aa;margin:10px 0 0}.mv3-note{font-size:13px;color:#5b6290;margin:8px 0 0}';
  document.head.appendChild(css);
  var sec = document.createElement('section');
  sec.className = 'card'; sec.id = 'mv3';
  sec.innerHTML = '<h2>이사 짐, 몇 톤 트럭에 들어갈까</h2><p class="mv3-lead">짐 개수를 고르면 1톤·2.5톤·5톤 트럭 짐칸에 3D로 쌓아 보여 주고, 필요한 트럭을 추천해요.</p>' +
    '<button type="button" id="mv3-go" aria-expanded="false">3D로 짐 쌓아 보기</button><p class="mv3-note" role="status" hidden></p><div id="mv3-box"></div>';
  tool.parentNode.insertBefore(sec, tool.nextSibling);
  var go = sec.querySelector('#mv3-go'), box = sec.querySelector('#mv3-box'), note = sec.querySelector('.mv3-note'), app = null, loading = null;
  function say(m) { note.textContent = m; note.hidden = false; }
  function hasGL() { try { var c = document.createElement('canvas'), g = window.WebGLRenderingContext && (c.getContext('webgl2') || c.getContext('webgl')), x = g && g.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); return !!g; } catch (e) { return false; } }
  function load() {
    if (window.HLMOVE3D) return Promise.resolve();
    if (!loading) loading = new Promise(function (ok, no) {
      var s = document.createElement('script'); s.src = '/assets/move3d/move3d.js?v=' + __MV3_VER__; s.async = true;
      s.onload = function () { window.HLMOVE3D ? ok() : no(); }; s.onerror = function () { loading = null; no(); };
      document.head.appendChild(s);
    });
    return loading;
  }
  go.addEventListener('click', function () {
    note.hidden = true;
    if (app) { app.unmount(); app = null; go.textContent = '3D로 짐 쌓아 보기'; go.setAttribute('aria-expanded', 'false'); return; }
    if (!hasGL()) { say('이 브라우저에서는 3D 화면(WebGL)을 쓸 수 없어요.'); return; }
    box.innerHTML = '<div class="mv3-stage"><div class="mv3-wait">3D 화면 불러오는 중…</div></div>';
    go.setAttribute('aria-expanded', 'true');
    load().then(function () {
      try { app = window.HLMOVE3D.mount(box); go.textContent = '3D 닫기'; }
      catch (e) { box.innerHTML = ''; go.setAttribute('aria-expanded', 'false'); say('3D 화면을 불러오지 못했어요. 잠시 뒤 다시 눌러 주세요.'); }
    }, function () { box.innerHTML = ''; go.setAttribute('aria-expanded', 'false'); say('3D 화면을 불러오지 못했어요. 잠시 뒤 다시 눌러 주세요.'); });
  });
})();
