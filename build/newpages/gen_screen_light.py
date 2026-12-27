# -*- coding: utf-8 -*-
"""홍라이프 도구 — 휴대폰 조명판 (은색·금색 반사판, 링라이트, 색온도 화면 조명)
휴대폰·태블릿·PC 화면을 촬영 보조광으로 쓰는 도구. 브라우저 안에서만 동작(서버 전송 없음).
- 프리셋: 은색 반사판(6000K)·금색 반사판(3200K)·흰색 최대·은금 혼합(줄무늬)·소프트 화이트·골든아워·차가운 빛·색 조명(RGB 휠)
- 색온도 2700~7500K(켈빈→RGB: Tanner Helland 근사식을 화면 흰색 6500K 기준으로 맞춤), 밝기, 모양(전체·소프트박스·링·가장자리·줄무늬)
- 고르거나 조절하는 순간 화면 전체가 그 빛이 됨(전체 화면 조명). 조절 메뉴는 아래에 작게 반투명으로 겹쳐 뜨고 3.5초 손을 안 대면 숨김(탭하면 다시)
- 전체 화면(Fullscreen API) + 화면 꺼짐 방지(Screen Wake Lock API), 두 번 탭=다음 조명, 좌우 밀기=밝기, 위아래 밀기=색온도
- 마지막 설정 기억(localStorage), 설정 링크 ?p=&k=&b=&m=&h=&hs=, 단독 화면 ?app=1 (앱으로 열면 바로 조명)
- 설치(홈 화면 앱)는 사이트 공통 방식(gen_pwa.py 페이지별 매니페스트 + hl-install.js, cx/v2.js 의 h2app 접기)을 그대로 따른다."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G
G.DATE = '2026-12-27'

SL_CSS = """<style>
.sl{--p:#6E56D8;--pd:#4B36A8;--ps:#F1EDFD;--pl:#DDD5FA;--tl:#1F9E95;--tld:#137A72;--tls:#E4F6F3;--cr:#E0607E;--crd:#B83A5A;--crs:#FDEBEF;--sk:#3D8FE0;--skd:#2B6FB8;--sks:#E8F2FD;--ink:#1E2340;--sub:#596081;--line:#E2E5F3;--bg:#F6F7FD;
 margin:0 0 18px;color:var(--ink);font-weight:400}
.sl,.sl *,.sl-full,.sl-full *{box-sizing:border-box}
.sl b,.sl strong,.sl h3{font-weight:600}
.sl button,.sl input{font-family:inherit;color:var(--ink)}
.sl-box{background:#fff;border:1px solid var(--line);border-radius:20px;overflow:hidden;box-shadow:0 2px 14px rgba(60,70,160,.06)}
/* 무대: 어두운 배경 위 휴대폰 미리보기 */
.sl-stage{display:flex;gap:16px;align-items:center;padding:18px 16px;background:radial-gradient(120% 90% at 20% 10%,#2A2457 0%,#171A35 55%,#0F1226 100%);color:#fff}
.sl-dev{flex:none;width:118px;aspect-ratio:9/18.5;border-radius:24px;padding:5px;background:linear-gradient(160deg,#3B3F5E,#1D2036);box-shadow:0 0 0 1px rgba(255,255,255,.08),0 14px 40px var(--glow,rgba(255,240,230,.35));cursor:pointer;border:0}
.sl-scr{position:relative;width:100%;height:100%;border-radius:19px;overflow:hidden;background:#fff}
.sl-scr:after{content:"";position:absolute;top:6px;left:50%;width:30px;height:7px;margin-left:-15px;border-radius:6px;background:rgba(10,10,20,.82)}
.sl-hole{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);background:radial-gradient(circle,#2A2350 0%,#3A3170 70%,rgba(58,49,112,.6) 100%);display:none;pointer-events:none}
.sl-now{flex:1;min-width:0}
.sl-now small{display:block;font-size:12.5px;color:#B9BEE6}
.sl-now .nm{display:block;font-size:21px;font-weight:500;margin:2px 0 3px;line-height:1.3;word-break:keep-all}
.sl-now .sp{display:block;font-size:13px;color:#CFD3F2;line-height:1.5;word-break:keep-all}
.sl-go{display:flex;align-items:center;justify-content:center;gap:8px;width:100%;min-height:50px;margin-top:12px;border:0;border-radius:14px;background:linear-gradient(120deg,#8E7BEA,#6C8BEA);color:#fff!important;font-size:16.5px;font-weight:500;cursor:pointer;box-shadow:0 6px 18px rgba(110,100,230,.35)}
.sl-go:active{transform:translateY(1px)}
.sl-go svg{flex:none}
.sl-mini{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.sl-mini button,.sl-mini a{flex:1 1 auto;min-width:0;border:1px solid rgba(255,255,255,.22);background:rgba(255,255,255,.06);color:#E6E8FA!important;border-radius:10px;padding:7px 8px;font-size:12.5px;cursor:pointer;text-decoration:none;text-align:center;white-space:nowrap}
.sl-in{padding:16px 14px 18px}
.sl-in h3{margin:0 0 8px;font-size:16px;display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}
.sl-in h3 small{font-weight:400;font-size:12.5px;color:var(--sub)}
.sl-sec+.sl-sec,.sl-cols{margin-top:18px}
/* 프리셋 */
.sl-pre{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px}
.sl-pre button{display:flex;align-items:center;gap:9px;min-width:0;text-align:left;border:1px solid var(--line);background:#fff;border-radius:14px;padding:8px 9px;cursor:pointer}
.sl-pre button i{flex:none;width:34px;height:34px;border-radius:10px;box-shadow:inset 0 0 0 1px rgba(30,35,64,.10)}
.sl-pre button span{min-width:0;display:block}
.sl-pre button b{display:block;font-size:14px;font-weight:500;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sl-pre button em{display:block;font-style:normal;font-size:11.5px;color:var(--sub);line-height:1.35;word-break:keep-all;margin-top:1px}
.sl-pre button[aria-pressed=true]{border-color:var(--p);background:var(--ps);box-shadow:0 0 0 1px var(--p) inset}
/* 조절 */
.sl-row{display:grid;grid-template-columns:74px minmax(0,1fr) 62px;align-items:center;gap:8px;margin:0 0 10px}
.sl-row label{font-size:13.5px;color:var(--sub)}
.sl-row output{font-size:13.5px;text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.sl input[type=range],.sl-full input[type=range]{-webkit-appearance:none;appearance:none;width:100%;height:28px;background:transparent;margin:0}
.sl input[type=range]::-webkit-slider-runnable-track,.sl-full input[type=range]::-webkit-slider-runnable-track{height:10px;border-radius:6px;background:var(--trk,#DDD5FA)}
.sl input[type=range]::-moz-range-track,.sl-full input[type=range]::-moz-range-track{height:10px;border-radius:6px;background:var(--trk,#DDD5FA)}
.sl input[type=range]::-webkit-slider-thumb,.sl-full input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:24px;height:24px;margin-top:-7px;border-radius:50%;background:#fff;border:2px solid #6E56D8;box-shadow:0 1px 4px rgba(40,40,110,.25)}
.sl input[type=range]::-moz-range-thumb,.sl-full input[type=range]::-moz-range-thumb{width:20px;height:20px;border-radius:50%;background:#fff;border:2px solid #6E56D8}
.sl-k{--trk:linear-gradient(90deg,#FFA757,#FFC08A 25%,#FFE3CC 50%,#FFF6F0 68%,#E9EEFF 85%,#D6E1FF)}
.sl-hue{--trk:linear-gradient(90deg,#f33,#fb3,#9e3,#3db,#39f,#73f,#d3d,#f33)}
.sl-seg{display:flex;gap:4px;background:var(--bg);border-radius:12px;padding:3px;flex-wrap:wrap;margin:0 0 10px}
.sl-seg button{flex:1 1 auto;min-width:0;border:0;background:none;border-radius:9px;padding:8px 6px;font-size:13px;cursor:pointer;color:var(--sub);white-space:nowrap;font-family:inherit}
.sl-seg button[aria-pressed=true]{background:#fff;color:var(--pd);box-shadow:0 1px 4px rgba(60,70,160,.14)}
.sl-chk{display:flex;align-items:center;gap:8px;font-size:13.5px;color:var(--sub);margin:2px 0 6px;cursor:pointer}
.sl-chk input{width:18px;height:18px;accent-color:var(--p);flex:none}
.sl-code{display:flex;gap:6px;flex-wrap:wrap;font-size:12.5px;color:var(--sub)}
.sl-code span{background:var(--bg);border-radius:8px;padding:3px 8px;font-variant-numeric:tabular-nums}
/* 점검 */
.sl-ck{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr;gap:7px}
.sl-ck li{display:flex;gap:10px;align-items:flex-start;background:var(--bg);border-radius:14px;padding:9px 11px;font-size:14px;line-height:1.5;word-break:keep-all;min-width:0}
.sl-ck li i{flex:none;width:26px;height:26px;border-radius:8px;background:#fff;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:14px;border:1px solid var(--pl)}
.sl-ck li:nth-child(2) i{border-color:#BFE6E1}.sl-ck li:nth-child(3) i{border-color:#F6C9D4}.sl-ck li:nth-child(4) i{border-color:#C7DDF6}
.sl-ck small{display:block;font-size:12.5px;color:var(--sub)}
.sl-tip{border-radius:14px;padding:11px 12px;font-size:13.5px;line-height:1.6;word-break:keep-all}
.sl-tip+.sl-tip{margin-top:8px}
.sl-tip.t{background:var(--tls)}.sl-tip.s{background:var(--sks)}
.sl-tip b{font-weight:600}
.sl-tip .act{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.sl-sbtn{border:1px solid var(--line);background:#fff;border-radius:999px;padding:6px 12px;font-size:13px;cursor:pointer;color:var(--sub);white-space:nowrap;text-decoration:none;display:inline-block}
.sl-sbtn:hover{border-color:var(--pl);color:var(--pd)}
.sl-foot{font-size:12px;color:var(--sub);padding:9px 14px 11px;line-height:1.55;border-top:1px solid var(--line);background:#FBFBFE}
/* 전체 화면 조명 */
.sl-full{position:fixed;inset:0;z-index:2147483000;background:#fff;touch-action:none;-webkit-user-select:none;user-select:none;overflow:hidden;cursor:pointer;color:#fff;font-family:inherit;font-weight:400}
.sl-full[hidden]{display:none}
.sl-full button{font-family:inherit}
.sl-full .sl-hole{z-index:0}
.sl-hud{position:absolute;left:8px;right:8px;bottom:calc(8px + env(safe-area-inset-bottom));z-index:2;padding:8px 10px 8px;background:rgba(52,40,128,.84);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);border-radius:16px;cursor:default;transition:transform .3s,opacity .3s}
.sl-full.hide .sl-hud,.sl-full.hide .sl-top{opacity:0;pointer-events:none}
.sl-full.hide .sl-hud{transform:translateY(30px)}
.sl-top{position:absolute;left:0;right:0;top:0;z-index:2;display:flex;align-items:center;gap:8px;padding:calc(10px + env(safe-area-inset-top)) 10px 10px;transition:opacity .3s}
.sl-top button{border:0;border-radius:999px;background:rgba(52,40,128,.84);color:#fff;font-size:13.5px;padding:8px 13px;cursor:pointer;white-space:nowrap}
.sl-top .nm{flex:1;min-width:0;font-size:13px;color:#2A2457;background:rgba(255,255,255,.55);border-radius:999px;padding:5px 10px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sl-hint{font-size:11.5px;color:#D9DBF4;margin:0 0 6px;line-height:1.45;word-break:keep-all}
.sl-chips{display:flex;gap:6px;overflow-x:auto;padding:1px 0 6px;scrollbar-width:none}
.sl-chips::-webkit-scrollbar{display:none}
.sl-chips button{flex:none;display:flex;align-items:center;gap:6px;border:1px solid rgba(255,255,255,.22);background:rgba(255,255,255,.08);color:#fff;border-radius:999px;padding:5px 10px 5px 5px;font-size:12.5px;cursor:pointer;white-space:nowrap}
.sl-chips button i{width:16px;height:16px;border-radius:50%;box-shadow:inset 0 0 0 1px rgba(255,255,255,.35)}
.sl-chips button[aria-pressed=true]{background:#fff;color:#2A2457;border-color:#fff}
.sl-hud .sl-row{display:grid;grid-template-columns:48px minmax(0,1fr) 50px;align-items:center;gap:8px;margin:0}
.sl-hud .sl-row label,.sl-hud .sl-row output{color:#EEF0FC;font-size:12.5px;text-align:left}
.sl-hud .sl-row output{text-align:right;font-variant-numeric:tabular-nums}
.sl-hud .sl-seg{display:flex;gap:3px;background:rgba(255,255,255,.10);border-radius:11px;padding:3px;margin:4px 0 0}
.sl-hud .sl-seg button{flex:1 1 auto;min-width:0;border:0;background:none;border-radius:8px;color:#E3E5FA;font-size:12.5px;padding:6px 3px;cursor:pointer;white-space:nowrap}
.sl-hud .sl-seg button[aria-pressed=true]{background:#fff;color:#2A2457}
.sl-toast{position:absolute;left:50%;top:42%;z-index:3;transform:translate(-50%,-50%);background:rgba(18,16,38,.72);color:#fff;border-radius:16px;padding:12px 18px;font-size:16px;pointer-events:none;opacity:0;transition:opacity .2s;max-width:88vw;text-align:center;word-break:keep-all;line-height:1.45}
.sl-toast.on{opacity:1}
/* 조절 메뉴 = 페이지 위쪽 도구와 같은 디자인(흰 카드·프리셋 카드·연한 막대) (2026-12-27 "원래 디자인으로") */
.sl-hud{background:rgba(255,255,255,.94);border:1px solid #E6E4F5;border-radius:20px;box-shadow:0 8px 30px rgba(40,40,110,.18);padding:12px 12px 10px;color:#1E2340}
.sl-hint{color:#6B6F8E}
.sl-chips{gap:7px;padding:1px 0 8px}
.sl-chips button{gap:8px;border:1px solid #E6E4F5;background:#fff;color:#1E2340;border-radius:14px;padding:6px 10px 6px 6px;font-size:13px}
.sl-chips button i{width:24px;height:24px;border-radius:8px;box-shadow:inset 0 0 0 1px rgba(30,35,64,.10)}
.sl-chips button[aria-pressed=true]{background:#F3F0FF;color:#4B3BB5;border-color:#6E56D8;box-shadow:0 0 0 1px #6E56D8 inset}
.sl-hud .sl-row{margin:0 0 4px}
.sl-hud .sl-row label,.sl-hud .sl-row output{color:#6B6F8E;font-size:13px}
.sl-hud .sl-row output{color:#1E2340}
.sl-hud .sl-seg{background:#F4F3FB;border-radius:12px;margin:6px 0 0}
.sl-hud .sl-seg button{color:#6B6F8E;font-size:13px;padding:7px 3px}
.sl-hud .sl-seg button[aria-pressed=true]{background:#fff;color:#4B3BB5;box-shadow:0 1px 4px rgba(60,70,160,.14)}
.sl-top button{background:rgba(255,255,255,.94);color:#1E2340;border:1px solid #E6E4F5;box-shadow:0 4px 14px rgba(40,40,110,.14)}
.sl-top .nm{background:rgba(255,255,255,.78);color:#1E2340;border:1px solid rgba(230,228,245,.9)}
html.sl-lock,html.sl-lock body{overflow:hidden!important}
@media(min-width:760px){
 .sl-stage{padding:24px 26px;gap:26px}
 .sl-dev{width:150px}
 .sl-now .nm{font-size:24px}
 .sl-go,.sl-mini{max-width:360px}
 .sl-in{padding:20px 22px 22px}
 .sl-pre{grid-template-columns:repeat(4,minmax(0,1fr))}
 .sl-ck{grid-template-columns:repeat(2,minmax(0,1fr))}
 .sl-cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:18px}
 .sl-cols>.sl-sec+.sl-sec{margin-top:0}
 .sl-hud{left:16px;right:16px;bottom:16px;padding:14px 18px 12px}
 .sl-chips button{font-size:14px;padding:7px 14px 7px 7px}
 .sl-hud .sl-row{grid-template-columns:64px minmax(0,1fr) 64px}
}
@media(max-width:370px){.sl-dev{width:96px}.sl-now .nm{font-size:18px}.sl-row{grid-template-columns:62px minmax(0,1fr) 56px}}
</style>"""

ICON_BULB = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.6 10.8c.6.5 1 1.2 1.1 2h5c.1-.8.5-1.5 1.1-2A6 6 0 0 0 12 3z"/></svg>'

SL_HTML = SL_CSS + """
<section class="sl" id="sl" aria-label="휴대폰 조명판">
 <div class="sl-box">
  <div class="sl-stage">
   <button type="button" class="sl-dev" id="slDev" aria-label="이 조명으로 화면 전체 켜기"><span class="sl-scr" id="slPrev" style="display:block"><span class="sl-hole"></span></span></button>
   <div class="sl-now">
    <small>지금 고른 조명</small>
    <span class="nm" id="slName">은색 반사판</span>
    <span class="sp" id="slSpec">6000K · 밝기 100% · 화면 전체</span>
    <button type="button" class="sl-go" id="slOn">""" + ICON_BULB + """ 조명 켜기</button>
    <div class="sl-mini"><a id="slAppOpen" href="/design/screen-light.html?app=1" target="_blank" rel="noopener">조명판만 따로 열기 ↗</a><button type="button" id="slShare">설정 링크 복사</button></div>
   </div>
  </div>
  <div class="sl-in">
   <div class="sl-sec">
    <h3>① 반사판·조명 고르기 <small>누르면 바로 화면 전체가 그 빛으로 켜져요</small></h3>
    <div class="sl-pre" id="slPre"></div>
   </div>
   <div class="sl-cols">
    <div class="sl-sec">
     <h3>② 세밀하게 맞추기 <small>움직이면 전체 화면에서 이어서 조절</small></h3>
     <div class="sl-row" id="slKRow"><label for="slK">색온도</label><input class="sl-k" id="slK" type="range" min="2700" max="7500" step="100" value="6000" aria-label="색온도(켈빈)"><output id="slKo">6000K</output></div>
     <div class="sl-row" id="slHRow" hidden><label for="slH">색</label><input class="sl-hue" id="slH" type="range" min="0" max="359" step="1" value="270" aria-label="색 조명 색상"><output id="slHo">보라</output></div>
     <div class="sl-row"><label for="slB">밝기</label><input id="slB" type="range" min="10" max="100" step="5" value="100" aria-label="화면 안 밝기"><output id="slBo">100%</output></div>
     <div class="sl-seg" id="slM" role="group" aria-label="빛 모양"><button type="button" data-m="full">화면 전체</button><button type="button" data-m="soft">소프트박스</button><button type="button" data-m="ring">링라이트</button><button type="button" data-m="edge">가장자리</button><button type="button" data-m="zebra">줄무늬</button></div>
     <div class="sl-row" id="slSRow" hidden><label for="slS" id="slSL">구멍 크기</label><input id="slS" type="range" min="10" max="60" step="2" value="18" aria-label="구멍·테두리 크기"><output id="slSo">18%</output></div>
     <label class="sl-chk"><input type="checkbox" id="slCyc"> 천천히 색 바뀌기 (뮤직비디오·분위기용, 기본은 꺼짐)</label>
     <div class="sl-code" id="slCode"></div>
    </div>
    <div class="sl-sec">
     <h3>③ 켜기 전 30초 점검</h3>
     <ul class="sl-ck">
      <li><i>☀</i><div><b>휴대폰 밝기 최대</b><small>이 도구의 밝기는 화면 속 색만 바꿔요. 백라이트는 휴대폰 설정이 정해요</small></div></li>
      <li><i>A</i><div><b>자동 밝기 끄기</b><small>밝은 곳에서 화면이 저절로 어두워지는 걸 막아요</small></div></li>
      <li><i>☾</i><div><b>야간 모드·블루라이트 필터 끄기</b><small>켜져 있으면 은색도 누렇게 나와요 (편안하게 보기·Night Shift)</small></div></li>
      <li><i>↔</i><div><b>얼굴·물건과 30~50cm</b><small>멀어질수록 빛이 빠르게 약해져요. 가까울수록 또렷해요</small></div></li>
     </ul>
    </div>
   </div>
   <div class="sl-cols">
    <div class="sl-tip t"><b>휴대폰 2~3대로 쓰기</b> — 같은 설정 링크를 다른 휴대폰에 보내 열면 똑같은 색으로 켜져요. 한 대는 은색으로 얼굴 앞쪽, 한 대는 금색으로 옆에서 비추면 입체감이 생겨요.<div class="act"><button type="button" class="sl-sbtn" id="slShare2">이 설정 링크 복사</button><button type="button" class="sl-sbtn" id="slSend">다른 기기로 보내기</button></div></div>
    <div class="sl-tip s" id="slInst"><b>홈 화면에 앱으로 추가</b> — 추가해 두면 아이콘만 눌러도 지난번 설정 그대로 조명이 바로 켜져요.<div id="slInstMsg" style="margin-top:4px"></div><div class="act"><button type="button" class="sl-sbtn" id="slInstBtn">앱으로 추가하는 법</button></div></div>
   </div>
  </div>
  <div class="sl-foot">조명 화면은 휴대폰 안에서만 그려져요. 화면을 오래 최대 밝기로 켜 두면 배터리가 빨리 닳고 기기가 따뜻해질 수 있어요.</div>
 </div>
 <div class="sl-full" id="slFull" hidden role="dialog" aria-label="조명 화면">
  <div class="sl-hole"></div>
  <div class="sl-top"><button type="button" id="slOff">✕ 끄기</button><span class="nm" id="slFName"></span></div>
  <div class="sl-toast" id="slToast"></div>
  <div class="sl-hud" id="slHud">
   <p class="sl-hint">몇 초 지나면 메뉴가 숨어요 · 탭: 다시 보기 · 두 번 탭: 다음 조명 · 좌우 밀기: 밝기 · 위아래: 색온도</p>
   <div class="sl-chips" id="slFPre"></div>
   <div class="sl-row" id="slFKRow"><label for="slFK">색온도</label><input class="sl-k" id="slFK" type="range" min="2700" max="7500" step="100" value="6000" aria-label="색온도"><output id="slFKo"></output></div>
   <div class="sl-row" id="slFHRow" hidden><label for="slFH">색</label><input class="sl-hue" id="slFH" type="range" min="0" max="359" step="1" value="270" aria-label="색상"><output id="slFHo"></output></div>
   <div class="sl-row"><label for="slFB">밝기</label><input id="slFB" type="range" min="10" max="100" step="5" value="100" aria-label="밝기"><output id="slFBo"></output></div>
   <div class="sl-row" id="slFSRow" hidden><label for="slFS" id="slFSL">구멍</label><input id="slFS" type="range" min="10" max="60" step="2" value="18" aria-label="구멍·테두리 크기"><output id="slFSo"></output></div>
   <div class="sl-seg" id="slFM" role="group" aria-label="빛 모양"><button type="button" data-m="full">전체</button><button type="button" data-m="soft">소프트</button><button type="button" data-m="ring">링</button><button type="button" data-m="edge">가장자리</button><button type="button" data-m="zebra">줄무늬</button></div>
  </div>
 </div>
</section>"""

SL_JS = r"""(function(){
var $=function(i){return document.getElementById(i)};
var KEY='hl-screen-light';
var P=[
 {id:'silver',n:'은색 반사판',s:'중성 흰빛 · 약 6000K',k:6000,m:'full'},
 {id:'gold',n:'금색 반사판',s:'따뜻한 빛 · 약 3200K',k:3200,m:'full'},
 {id:'white',n:'흰색 최대',s:'화면 본래 흰색 · 가장 밝게',k:6500,m:'full',raw:[255,255,255]},
 {id:'mix',n:'은금 혼합',s:'줄무늬 반사판 · 은+금',k:5600,m:'zebra'},
 {id:'soft',n:'소프트 화이트',s:'부드러운 확산광 · 4500K',k:4500,m:'soft',b:90},
 {id:'sunset',n:'골든아워',s:'해 질 녘 주황 · 약 2700K',k:2700,m:'soft'},
 {id:'cool',n:'차가운 빛',s:'푸른 기 · 약 7500K',k:7500,m:'full'},
 {id:'color',n:'색 조명',s:'RGB 휠 · 빨강·파랑·보라',k:6500,m:'full',h:270}
];
var MN={full:'화면 전체',soft:'소프트박스',ring:'링라이트',edge:'가장자리만',zebra:'줄무늬'};
function pre(id){for(var i=0;i<P.length;i++)if(P[i].id===id)return P[i];return null}
function cl(v,a,b,d){v=Number(v);return isFinite(v)?Math.min(b,Math.max(a,v)):d}
/* 켈빈 → RGB: Tanner Helland 근사식, 화면 흰색(약 6500K)을 255,255,255 로 맞춤 */
function kraw(K){var t=K/100,r,g,b;
 if(t<=66){r=255;g=99.4708025861*Math.log(t)-161.1195681661}else{r=329.698727446*Math.pow(t-60,-0.1332047592);g=288.1221695283*Math.pow(t-60,-0.0755148492)}
 if(t>=66)b=255;else if(t<=19)b=0;else b=138.5177312231*Math.log(t-10)-305.0447927307;
 return [r,g,b]}
var W65=kraw(6500);
function k2rgb(K){var c=kraw(K);return c.map(function(v,i){return Math.round(Math.min(255,Math.max(0,v/W65[i]*255)))})}
function hsl(h){var s=.95,l=.55,a=s*Math.min(l,1-l);function f(n){var k=(n+h/30)%12;return Math.round(255*(l-a*Math.max(-1,Math.min(k-3,9-k,1))))}return [f(0),f(8),f(4)]}
function hname(h){var N=[[15,'빨강'],[40,'주황'],[65,'노랑'],[150,'초록'],[190,'청록'],[245,'파랑'],[290,'보라'],[335,'자홍'],[360,'빨강']];for(var i=0;i<N.length;i++)if(h<N[i][0])return N[i][1];return '빨강'}
var S={p:'silver',k:6000,b:100,m:'full',hs:18,h:270,cyc:false};
try{var sv=JSON.parse(localStorage.getItem(KEY)||'null');if(sv&&typeof sv==='object'){for(var x in S)if(x in sv)S[x]=sv[x]}}catch(e){}
var q=new URLSearchParams(location.search),fromLink=false;
if(q.has('p')||q.has('k')||q.has('m')){fromLink=true;var pp=pre(q.get('p'));if(pp){S.p=pp.id;S.k=pp.k;S.m=pp.m;if(pp.h!=null)S.h=pp.h}else if(q.has('k'))S.p='custom';
 if(q.has('k'))S.k=cl(q.get('k'),2700,7500,S.k);if(q.has('b'))S.b=cl(q.get('b'),10,100,S.b);if(q.has('m')&&MN[q.get('m')])S.m=q.get('m');if(q.has('h'))S.h=cl(q.get('h'),0,359,S.h);if(q.has('hs'))S.hs=cl(q.get('hs'),10,60,S.hs)}
S.k=cl(S.k,2700,7500,6000);S.b=cl(S.b,10,100,100);S.h=cl(S.h,0,359,270);S.hs=cl(S.hs,10,60,30);if(!MN[S.m])S.m='full';if(S.p!=='custom'&&!pre(S.p))S.p='silver';S.cyc=!!S.cyc;
var standalone=(window.matchMedia&&(matchMedia('(display-mode: standalone)').matches||matchMedia('(display-mode: fullscreen)').matches))||navigator.standalone===true;
var appMode=q.get('app')==='1'||q.get('source')==='pwa'||standalone;
function save(){try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}}
function base(){var p=pre(S.p);if(S.p==='color')return hsl(S.h);if(p&&p.raw&&S.k===p.k)return p.raw.slice();return k2rgb(S.k)}
function sc(c,f){return 'rgb('+c.map(function(v){return Math.round(v*f)}).join(',')+')'}
function bgOf(){var c=base(),f=S.b/100,a=sc(c,f);
 if(S.m==='soft')return 'radial-gradient(ellipse 75% 70% at 50% 50%,'+a+' 0%,'+a+' 45%,'+sc(c,f*.55)+' 100%)';
 if(S.m==='zebra'){var g=sc(k2rgb(3200),f),w=(S.p==='gold')?sc(k2rgb(5600),f):a;return 'repeating-linear-gradient(-45deg,'+w+' 0,'+w+' 26px,'+g+' 26px,'+g+' 52px)'}
 return a}
function hole(box){var h=box.querySelector('.sl-hole');if(!h)return;var w=box.clientWidth,ht=box.clientHeight,mn=Math.min(w,ht);
 if(S.m==='ring'){var d=mn*S.hs/100*1.4;h.style.display='block';h.style.width=h.style.height=d+'px';h.style.borderRadius='50%'}
 else if(S.m==='edge'){var e=mn*(.06+S.hs/100*.18);h.style.display='block';h.style.width=Math.max(0,w-2*e)+'px';h.style.height=Math.max(0,ht-2*e)+'px';h.style.borderRadius=Math.min(28,e)+'px'}
 else h.style.display='none'}
function label(){var p=pre(S.p);return S.p==='custom'?'직접 맞춘 빛':(p?p.n:'')}
function spec(){return (S.p==='color'?hname(S.h)+' 색':(S.p==='white'&&S.k===6500?'화면 흰색(약 6500K)':S.k+'K'))+' · '+S.b+'% · '+MN[S.m]}
function paint(){
 var bg=bgOf(),pv=$('slPrev');pv.style.background=bg;hole(pv);
 var c=base();$('slDev').style.setProperty('--glow','rgba('+c.join(',')+','+(0.18+S.b/100*.32).toFixed(2)+')');
 $('slName').textContent=label();$('slSpec').textContent=spec();
 var cc=c.map(function(v){return Math.round(v*S.b/100)}),hx='#'+cc.map(function(v){return ('0'+v.toString(16)).slice(-2)}).join('').toUpperCase();
 $('slCode').innerHTML='<span>화면 색 '+hx+'</span><span>RGB '+cc.join(', ')+'</span>'+(S.p==='color'?'':'<span>카메라 화이트밸런스 '+S.k+'K 근처</span>');
 [].forEach.call($('slPre').children,function(b){b.setAttribute('aria-pressed',b.dataset.p===S.p)});
 [].forEach.call($('slFPre').children,function(b){b.setAttribute('aria-pressed',b.dataset.p===S.p)});
 var isC=S.p==='color';$('slKRow').hidden=$('slFKRow').hidden=isC;$('slHRow').hidden=$('slFHRow').hidden=!isC;
 $('slK').value=$('slFK').value=S.k;$('slKo').textContent=$('slFKo').textContent=S.k+'K';
 $('slH').value=$('slFH').value=S.h;$('slHo').textContent=$('slFHo').textContent=hname(S.h);
 $('slB').value=$('slFB').value=S.b;$('slBo').textContent=$('slFBo').textContent=S.b+'%';
 [$('slM'),$('slFM')].forEach(function(g){[].forEach.call(g.children,function(b){b.setAttribute('aria-pressed',b.dataset.m===S.m)})});
 var sh=S.m==='ring'||S.m==='edge';$('slSRow').hidden=!sh;$('slSL').textContent=S.m==='ring'?'구멍 크기':'테두리 폭';$('slS').value=$('slFS').value=S.hs;$('slSo').textContent=$('slFSo').textContent=S.hs+'%';$('slFSRow').hidden=!sh;$('slFSL').textContent=S.m==='ring'?'구멍':'테두리';
 $('slCyc').checked=S.cyc;
 if(!F.hidden){F.style.background=bg;hole(F);$('slFName').textContent=label()+' · '+spec()}
 save()}
function sw(p){if(p.id==='color')return 'hsl('+(p.h||270)+',95%,55%)';if(p.id==='mix')return 'repeating-linear-gradient(-45deg,#FFF0E6 0 5px,#FFB87D 5px 10px)';if(p.id==='soft')return 'radial-gradient(#FFF6EF 35%,#E9DCCF)';if(p.raw)return '#fff';return 'rgb('+k2rgb(p.k).join(',')+')'}
$('slPre').innerHTML=P.map(function(p){return '<button type="button" data-p="'+p.id+'"><i style="background:'+sw(p)+'"></i><span><b>'+p.n+'</b><em>'+p.s+'</em></span></button>'}).join('');
$('slFPre').innerHTML=P.map(function(p){return '<button type="button" data-p="'+p.id+'"><i style="background:'+sw(p)+'"></i>'+p.n+'</button>'}).join('');
var F=$('slFull');document.body.appendChild(F);
function pick(id){var p=pre(id);if(!p)return;S.p=id;S.k=p.k;S.m=p.m;if(p.b)S.b=p.b;else if(S.b<60)S.b=100;if(id!=='color')S.cyc=false;paint()}
/* 페이지 안에서 고르거나 조절하면 그 순간 화면 전체가 그 빛으로 (전체 화면 조명으로 들어감) */
function go(){if(F.hidden)on(true);else arm()}
$('slPre').addEventListener('click',function(e){var b=e.target.closest('button');if(b){pick(b.dataset.p);go()}});
$('slFPre').addEventListener('click',function(e){var b=e.target.closest('button');if(b){pick(b.dataset.p);arm()}});
[$('slM'),$('slFM')].forEach(function(g){g.addEventListener('click',function(e){var b=e.target.closest('button');if(b){S.m=b.dataset.m;paint();go()}})});
function onK(v){S.k=cl(v,2700,7500,S.k);var p=pre(S.p);if(!p||p.k!==S.k)S.p=(S.p==='mix')?'mix':'custom';paint()}
$('slK').oninput=function(){onK(this.value);go()};$('slFK').oninput=function(){onK(this.value);arm()};
$('slH').oninput=function(){S.h=cl(this.value,0,359,S.h);paint();go()};$('slFH').oninput=function(){S.h=cl(this.value,0,359,S.h);paint();arm()};
$('slB').oninput=function(){S.b=cl(this.value,10,100,S.b);paint();go()};$('slFB').oninput=function(){S.b=cl(this.value,10,100,S.b);paint();arm()};
$('slS').oninput=function(){S.hs=cl(this.value,10,60,S.hs);paint();go()};$('slFS').oninput=function(){S.hs=cl(this.value,10,60,S.hs);paint();arm()};
/* 천천히 색 바뀌기: 켰을 때만 움직임 (기본은 깜빡임 없는 단색) */
var raf=0,last=0;function cyc(t){if(!S.cyc){raf=0;return}if(t-last>120){last=t;S.h=(S.h+0.7)%360;paint()}raf=requestAnimationFrame(cyc)}
$('slCyc').onchange=function(){S.cyc=this.checked;if(S.cyc){S.p='color';if(!raf)raf=requestAnimationFrame(cyc)}paint();if(S.cyc)go()};
if(S.cyc&&!raf)raf=requestAnimationFrame(cyc);
/* 링크 */
function link(){return location.origin+location.pathname+'?p='+encodeURIComponent(S.p)+'&k='+S.k+'&b='+S.b+'&m='+S.m+(S.p==='color'?'&h='+Math.round(S.h):'')+((S.m==='ring'||S.m==='edge')?'&hs='+S.hs:'')}
function toastBtn(b,t){var o=b.textContent;b.textContent=t;setTimeout(function(){b.textContent=o},1500)}
function copy(t,b){var ok=function(){toastBtn(b,'복사됐어요')},f=function(){var ta=document.createElement('textarea');ta.value=t;ta.style.position='fixed';ta.style.opacity='0';document.body.appendChild(ta);ta.select();try{document.execCommand('copy');ok()}catch(e){toastBtn(b,'복사 실패')}ta.remove()};
 if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(ok,f);else f()}
$('slShare').onclick=function(){copy(link(),this)};$('slShare2').onclick=function(){copy(link(),this)};
$('slSend').onclick=function(){var u=link(),b=this;if(navigator.share)navigator.share({title:'휴대폰 조명판 — '+label(),url:u}).catch(function(){});else copy(u,b)};
/* 전체 화면 조명 */
var wl=null,ht=0;
function arm(){F.classList.remove('hide');clearTimeout(ht);ht=setTimeout(function(){if(!F.hidden)F.classList.add('hide')},3500)}
function lock(){if(!('wakeLock' in navigator))return Promise.resolve(false);return navigator.wakeLock.request('screen').then(function(l){wl=l;l.addEventListener('release',function(){wl=null});return true}).catch(function(){return false})}
function toast(t,ms){var e=$('slToast');e.textContent=t;e.classList.add('on');clearTimeout(e._t);e._t=setTimeout(function(){e.classList.remove('on')},ms||1100)}
function fs(){try{if(F.requestFullscreen&&!document.fullscreenElement)F.requestFullscreen({navigationUI:'hide'}).catch(function(){});else if(F.webkitRequestFullscreen&&!document.webkitFullscreenElement)F.webkitRequestFullscreen()}catch(e){}}
var tried=false;
function on(gesture){F.hidden=false;document.documentElement.classList.add('sl-lock');paint();arm();if(gesture){fs();tried=true}
 lock().then(function(ok){if(!ok&&gesture)toast('이 브라우저는 화면 꺼짐 방지가 안 돼요 · 휴대폰 설정에서 화면 자동 꺼짐 시간을 늘려 주세요',3200)});
 if(window.gtag)gtag('event','screen_light_on',{preset:S.p,mode:S.m})}
function off(){F.hidden=true;clearTimeout(ht);document.documentElement.classList.remove('sl-lock');if(wl){wl.release().catch(function(){});wl=null}
 try{if(document.fullscreenElement&&document.exitFullscreen)document.exitFullscreen().catch(function(){});else if(document.webkitFullscreenElement&&document.webkitExitFullscreen)document.webkitExitFullscreen()}catch(e){}}
$('slOn').onclick=function(){on(true)};$('slDev').onclick=function(){on(true)};$('slOff').onclick=function(e){e.stopPropagation();off()};
$('slHud').addEventListener('pointerdown',arm);$('slHud').addEventListener('input',arm);
document.addEventListener('visibilitychange',function(){if(!F.hidden&&document.visibilityState==='visible'&&!wl)lock()});
document.addEventListener('keydown',function(e){if(F.hidden)return;if(e.key==='Escape')off();else if(e.key===' '){if(F.classList.contains('hide'))arm();else F.classList.add('hide');e.preventDefault()}else if(e.key==='ArrowRight'){next(1)}else if(e.key==='ArrowLeft'){next(-1)}else if(e.key==='ArrowUp'){S.b=cl(S.b+5,10,100,S.b);paint();toast('밝기 '+S.b+'%')}else if(e.key==='ArrowDown'){S.b=cl(S.b-5,10,100,S.b);paint();toast('밝기 '+S.b+'%')}});
window.addEventListener('resize',function(){if(!F.hidden)hole(F);hole($('slPrev'))});
function next(d){var i=0;for(var j=0;j<P.length;j++)if(P[j].id===S.p)i=j;i=(i+d+P.length)%P.length;pick(P[i].id);toast(P[i].n)}
/* 손가락: 탭=메뉴 보이기/숨기기, 두 번 탭=다음 조명, 좌우=밝기, 위아래=색온도 */
var st=null,tapT=0,tapTimer=0;
F.addEventListener('pointerdown',function(e){if(e.target.closest('.sl-hud,.sl-top'))return;st={x:e.clientX,y:e.clientY,b:S.b,k:S.k,mv:false,ax:''};if(!tried){fs();tried=true;if(!wl)lock()}});
F.addEventListener('pointermove',function(e){if(!st)return;var dx=e.clientX-st.x,dy=e.clientY-st.y;
 if(!st.ax){if(Math.abs(dx)>18)st.ax='x';else if(Math.abs(dy)>18)st.ax='y';else return}st.mv=true;
 if(st.ax==='x'){S.b=cl(Math.round((st.b+dx/F.clientWidth*120)/5)*5,10,100,S.b);paint();toast('밝기 '+S.b+'%',700)}
 else if(S.p!=='color'){var nk=cl(Math.round((st.k-dy/F.clientHeight*5000)/100)*100,2700,7500,S.k);if(nk!==S.k){S.k=nk;var p=pre(S.p);if(!p||p.k!==S.k)S.p=S.p==='mix'?'mix':'custom';paint()}toast(S.k+'K',700)}
 else{S.h=(S.h+(e.movementY||0)+360)%360;paint();toast(hname(S.h),700)}});
function up(){if(!st)return;var s=st;st=null;if(s.mv)return;var now=Date.now();
 if(now-tapT<300){clearTimeout(tapTimer);tapT=0;next(1);return}
 tapT=now;tapTimer=setTimeout(function(){if(F.classList.contains('hide'))arm();else{clearTimeout(ht);F.classList.add('hide')}},300)}
F.addEventListener('pointerup',up);F.addEventListener('pointercancel',function(){st=null});
/* 홈 화면에 앱으로 추가 (사이트 공통 설치: 이 페이지 전용 매니페스트 + hl-install.js 와 같은 순서 안내) */
var ev=null;window.addEventListener('beforeinstallprompt',function(e){ev=e;$('slInstBtn').textContent='앱으로 설치'});
var ua=navigator.userAgent,ios=/iPhone|iPad|iPod/.test(ua)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1),and=/Android/.test(ua);
if(standalone){$('slInstMsg').textContent='지금 앱으로 열려 있어요.';$('slInstBtn').hidden=true}
$('slInstBtn').onclick=function(){var m=$('slInstMsg');
 if(ev){ev.prompt();ev.userChoice.then(function(){ev=null});return}
 if(ios)m.innerHTML='Safari 아래쪽 <b>공유(□↑)</b> → <b>홈 화면에 추가</b>를 누르세요. 카톡·네이버 앱 안에서 열었다면 먼저 Safari로 열어 주세요.';
 else if(and)m.innerHTML='크롬 오른쪽 위 <b>⋮</b> → <b>앱 설치</b> 또는 <b>홈 화면에 추가</b>를 누르세요. 삼성 인터넷은 <b>≡ → 현재 페이지 추가 → 홈 화면</b>이에요.';
 else m.innerHTML='PC 크롬·엣지는 주소창 오른쪽의 <b>설치 아이콘</b>을 누르면 창 하나짜리 조명 앱이 돼요.'};
paint();
/* 앱(홈 화면·?app=1)으로 열면: 사이트 부분은 접고(사이트 공통 h2app) 마지막 설정으로 조명을 바로 켬 */
if(appMode){if(q.get('app')==='1')document.documentElement.classList.add('h2app');on(false)}
})();"""


def body_rel():
    items = [
        ('/life/golden-hour.html', '골든아워·블루아워 시간', '사진 찍기 좋은 해 질 녘 시간 계산'),
        ('/life/magnifier.html', '휴대폰 돋보기', '카메라 확대경·큰 글씨 읽기'),
        ('/design/youtube-thumbnail.html', '유튜브 썸네일 만들기', '찍은 사진으로 썸네일·쇼츠 표지'),
    ]
    li = ''.join('<li><a href="%s"><b>%s</b><span>%s</span></a></li>' % (u, t, d) for u, t, d in items)
    return '<section class="card rel"><h2>함께 쓰면 좋은 도구</h2><ul>' + li + '</ul></section>'


def tbl(head, rows):
    h = ''.join('<th>%s</th>' % x for x in head)
    r = ''.join('<tr>' + ''.join('<td>%s</td>' % c for c in row) + '</tr>' for row in rows)
    return '<div class="hk-tbl sl-t"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (h, r)


BODY = [
    ('휴대폰 조명판 쓰는 법 — 고르는 순간 화면 전체가 빛판',
     '<ol><li>위에서 <b>은색 반사판</b>, <b>금색 반사판</b>, <b>흰색 최대</b> 가운데 하나를 누릅니다. 누르는 순간 화면 전체가 그 빛깔로 켜집니다.</li>'
     '<li>켜진 화면 아래에 작고 반투명한 조절 메뉴가 겹쳐 뜹니다. 여기서 <b>색온도</b> 막대를 노르스름한 쪽(2700K)이나 푸르스름한 쪽(7500K)으로 옮기고, <b>모양</b>에서 소프트박스·링·가장자리·줄무늬를 고릅니다. 바꾸는 동안에도 화면 전체가 실시간으로 그 색입니다.</li>'
     '<li>3~4초 손을 대지 않으면 메뉴가 저절로 숨어 온전히 빛만 남습니다. 다시 조절하고 싶으면 화면을 한 번 톡 치면 됩니다.</li></ol>'
     '<p>메뉴를 열지 않고도 손가락을 <b>왼쪽·오른쪽으로 쓸면 밝기</b>, <b>위·아래로 쓸면 색온도</b>가 바뀝니다. 촬영 도중 반사판 각도를 바꾸듯 빛을 다듬을 수 있게 만든 동작입니다. 빠르게 <b>두 번 톡</b> 치면 은색 → 금색 → 흰색 → 은금 혼합 순서로 다음 조명이 켜집니다. PC에서는 방향키(←→ 다음 조명, ↑↓ 밝기), 스페이스(메뉴), Esc(끄기)를 씁니다.</p>'
     '<p>왼쪽 위 <b>✕ 끄기</b>를 누르면 조명 화면이 닫히고 원래 페이지로 돌아옵니다. 마지막으로 쓴 조합은 이 기기에 기억해 두었다가 다음에 열 때 그대로 꺼내 줍니다.</p>'),
    ('은색 반사판과 금색 반사판, 무엇이 다른가',
     '<p>야외 인물 사진에서 접이식 5in1 반사판을 펼치면 보통 흰색·은색·금색 면이 나옵니다. 세 면은 빛의 <b>세기</b>와 <b>빛깔</b>이 다릅니다.</p>'
     + tbl(['면', '빛의 성질', '어울리는 장면', '이 도구 설정'],
           [['은색', '거울처럼 많이 되튕겨 또렷하고 강함, 색은 거의 그대로(햇빛 기준 약 5500~5600K)', '흐린 날·그늘에서 얼굴 살리기, 제품 윤곽, 눈동자 반짝임', '6000K · 화면 전체'],
            ['금색', '양은 은색과 비슷, 노랑·주황 기가 섞인 따뜻한 빛', '해 질 녘 분위기, 창백한 피부를 건강하게, 겨울 그늘', '3200K · 화면 전체'],
            ['흰색', '퍼지면서 은은하게 되튕김, 그림자가 부드럽게 옅어짐', '가까운 얼굴 클로즈업, 음식, 아이 사진', '흰색 최대 또는 소프트 화이트'],
            ['은금 혼합(지브라)', '은색과 금색 줄을 섞어 살짝 따뜻하면서 밝음', '피부 톤을 과하지 않게 데우고 싶을 때', '은금 혼합 · 줄무늬']])
     + '<p>은색은 은빛 금속막이 빛을 거의 손실 없이 돌려보내므로 같은 거리에서 가장 밝고 그림자 경계가 단단합니다. 대신 너무 가까이 두면 얼굴에 번들거림이 생깁니다. 금색은 같은 햇빛을 받아도 파란 성분을 덜 돌려보내 노을빛처럼 보입니다. 사진가들이 금색을 “아껴 쓴다”고 말하는 까닭은 한낮 장면에 넣으면 피부가 귤빛으로 뜨기 쉽기 때문입니다. 흰색 면은 천처럼 빛을 흩어 돌려주므로 가장 자연스럽지만 양이 적습니다.</p>'
     '<p>여기 적은 켈빈 숫자는 도구 안에서 고르기 쉽게 정한 대푯값입니다. 진짜 반사판은 스스로 빛을 내지 않고 들어온 햇빛을 되돌리는 물건이라, 실제 색온도는 그날의 해와 구름에 따라 오르내립니다.</p>'),
    ('휴대폰 화면이 반사판을 대신할 수 있을까 — 정직한 답',
     '<p>결론부터 말하면 <b>가까운 거리에서 그림자를 덜어 주는 보조광으로는 충분히 쓸 만하고, 한낮 햇빛을 이기는 주광으로는 부족합니다.</b> 접이식 반사판은 지름 80cm 안팎의 넓은 면으로 햇빛 자체를 돌려보내지만, 휴대폰 화면은 손바닥 크기의 면에서 스스로 빛을 내야 하기 때문입니다.</p>'
     '<ul><li><b>잘 되는 곳</b>: 실내, 저녁·밤, 나무 그늘이나 건물 그늘, 차 안, 카페 창가 반대편, 제품·음식 탁상 촬영, 얼굴 클로즈업 셀카·영상 통화.</li>'
     '<li><b>약한 곳</b>: 정오 직사광선 아래, 사람 여럿을 넓게 담는 단체 사진, 1m 넘게 떨어진 전신 사진.</li></ul>'
     '<p>빛은 거리가 두 배가 되면 대략 네 분의 일로 줄어듭니다. 30cm에서 또렷하던 빛이 60cm에선 확 약해지고 1m 밖에선 거의 티가 나지 않는 이유입니다. 그러니 이 조명판은 <b>피사체에 바짝 붙여</b> 쓰는 도구라고 생각하면 실패가 적습니다. 태블릿이나 노트북 화면은 면이 넓어 같은 거리에서 더 부드럽고 넓게 비춥니다.</p>'
     '<p>또 하나, 이 페이지가 바꾸는 것은 <b>화면에 그리는 색</b>뿐입니다. 화면 뒤 백라이트의 세기는 휴대폰 설정이 쥐고 있어서 웹페이지가 손댈 수 없습니다. 그래서 켜기 전에 휴대폰 밝기 막대를 끝까지 올리고 자동 밝기를 꺼 두어야 제 밝기가 나옵니다.</p>'),
    ('인물 얼굴 촬영 — 휴대폰 조명을 어디에 둘까',
     '<p>얼굴 사진에서 보조광의 일은 <b>눈 밑·코 옆·턱 아래 그늘을 덜어 주는 것</b>입니다. 해나 창문이 주광이라면 휴대폰은 그 반대쪽 아래에서 살짝 올려 비추는 자리가 기본입니다.</p>'
     '<ol><li><b>턱 아래 45도</b>: 가슴 높이에서 화면을 위로 기울여 30~40cm 거리. 반사판을 무릎 위에 받치는 것과 같은 자리로, 눈 밑 다크서클과 팔자 그늘이 옅어집니다. 은색 또는 흰색 최대가 무난합니다.</li>'
     '<li><b>옆 45도 눈높이</b>: 창문이 한쪽 옆에 있을 때 반대편 볼이 너무 어두우면 그쪽에서 비춥니다. 금색으로 두면 그늘진 볼이 따뜻하게 살아납니다.</li>'
     '<li><b>정면 링라이트</b>: 링라이트 모양으로 켜고 카메라 바로 옆에 두면 눈동자에 동그란 반짝임(캐치라이트)이 맺힙니다. 얼굴이 평평해 보일 수 있으니 살짝 위에서 내려 비추세요.</li></ol>'
     '<p>안경을 쓴 사람은 렌즈에 네모난 화면이 비치기 쉽습니다. 화면을 조금 옆이나 아래로 옮기거나, <b>가장자리만</b> 모양으로 가운데 밝은 면을 줄이면 반사가 덜 거슬립니다.</p>'),
    ('셀카·영상 통화 — 한 대로 찍을 때와 두 대로 찍을 때',
     '<p>휴대폰 한 대로 셀카를 찍으면 앞 카메라 화면을 봐야 하므로 같은 화면을 조명으로 쓰기 어렵습니다. 브라우저는 카메라 앱 위에 빛을 겹쳐 띄울 수 없기 때문입니다. 대신 이런 방법이 있습니다.</p>'
     '<ul><li><b>두 번째 기기</b>: 쓰지 않는 예전 휴대폰이나 태블릿에서 조명판을 켜고, 찍는 휴대폰은 카메라로 씁니다. 가장 확실한 방법입니다.</li>'
     '<li><b>PC 화상 회의</b>: 노트북 옆에 휴대폰을 세워 소프트 화이트로 켜 두면 웹캠 얼굴이 한결 맑아집니다. 모니터가 두 대라면 남는 모니터에 이 페이지를 띄워 전체 화면으로 켜세요.</li>'
     '<li><b>거울 셀카</b>: 거울 앞에서 찍을 땐 조명 휴대폰을 거울에 비치지 않는 아래쪽에 두고 얼굴만 비추게 각도를 잡습니다.</li></ul>'
     '<p>아이폰과 갤럭시 기본 카메라에도 앞 카메라 플래시(화면이 잠깐 하얗게 번쩍이는 기능)가 있지만 한 번 번쩍이고 끝나서 영상에는 쓸 수 없고 색을 고를 수도 없습니다. 이 조명판은 계속 켜져 있고 색온도를 고를 수 있다는 점이 다릅니다.</p>'),
    ('제품 사진·음식 사진 — 탁상 촬영 배치',
     '<p>중고 거래 사진, 스마트스토어 상세 컷, 맛집 음식 사진처럼 작은 물건을 가까이서 찍을 때 화면 조명은 효과가 큽니다. 물건과 거리가 20~30cm라 빛이 충분히 닿기 때문입니다.</p>'
     '<ul><li><b>음식</b>: 창문을 뒤나 옆에 두고(역광·측광), 앞쪽 그늘진 면을 흰색 최대나 소프트 화이트로 살짝 채웁니다. 국물·소스의 윤기가 살아납니다. 고기·빵처럼 따뜻한 음식은 금색을 아주 낮은 밝기(40~60%)로 섞으면 먹음직스럽게 보입니다.</li>'
     '<li><b>유리·금속·화장품 병</b>: 반짝이는 물건에는 네모난 화면이 그대로 비칩니다. 이때는 오히려 그 비침을 디자인으로 쓰세요. <b>가장자리만</b> 모양은 병 옆면에 길쭉한 빛줄기를 만들어 고급 제품 사진 느낌을 냅니다.</li>'
     '<li><b>옷·천 소재</b>: 비스듬히 옆에서 비추면 짜임과 주름이 도드라지고, 정면에서 비추면 색이 정확해집니다.</li>'
     '<li><b>액세서리·반지</b>: 은색 반사판으로 아주 가까이(10~15cm) 대면 보석에 반짝임이 맺힙니다.</li></ul>'
     '<p>방 천장 조명(형광등·LED등)과 화면 빛의 색이 다르면 사진 한쪽은 노랗고 한쪽은 파랗게 갈라집니다. 방 불을 끄고 창문 빛과 화면 빛만 쓰거나, 색온도 막대를 방 조명과 비슷하게 맞추는 편이 깔끔합니다.</p>'),
    ('밤·야간 촬영과 차 안 촬영',
     '<p>어두운 곳일수록 휴대폰 화면 하나가 차지하는 빛의 비중이 커집니다. 야경을 배경으로 인물을 찍을 때 얼굴만 시커멓게 나오는 문제는 휴대폰 조명판으로 꽤 해결됩니다.</p>'
     '<ul><li><b>야경 인물</b>: 배경 불빛이 주황색 가로등이라면 금색이나 골든아워로 얼굴 색을 맞추세요. 배경이 하얀 LED 간판이면 은색이 어울립니다.</li>'
     '<li><b>캠핑·불멍</b>: 모닥불 빛은 2000K 안팎으로 아주 붉습니다. 골든아워를 낮은 밝기로 켜 불빛 반대편 얼굴을 채우면 자연스럽습니다.</li>'
     '<li><b>차 안 브이로그</b>: 대시보드 위에 휴대폰을 눕혀 위쪽으로 비추면 턱 밑에서 올라오는 빛이 되어 무섭게 보일 수 있습니다. 조수석 쪽 창틀에 세워 옆에서 비추세요.</li>'
     '<li><b>공연장·어두운 식당</b>: 주변 사람 눈부심을 줄이려면 밝기를 30~50%로 낮추고 <b>소프트박스</b> 모양을 쓰세요.</li></ul>'
     '<p>야간 모드나 블루라이트 차단(아이폰 Night Shift, 갤럭시 편안하게 화면 보기)이 켜져 있으면 은색을 골라도 누렇게 나옵니다. 밤에 찍을 때 특히 자주 놓치는 부분입니다.</p>'),
    ('색온도란? 켈빈 숫자를 고르는 기준',
     '<p>색온도는 빛이 얼마나 붉은지 푸른지를 <b>켈빈(K)</b>으로 나타낸 값입니다. 숫자가 낮을수록 촛불처럼 붉고, 높을수록 맑은 날 그늘처럼 푸릅니다.</p>'
     + tbl(['켈빈', '비슷한 빛', '이 도구에서'],
           [['2000~2700K', '촛불, 모닥불, 해 지기 직전', '골든아워'],
            ['3000~3300K', '전구색 조명, 노을빛 반사', '금색 반사판'],
            ['4000~4500K', '주백색 형광등, 아침 햇살', '소프트 화이트'],
            ['5500~5600K', '한낮 햇빛, 카메라 플래시', '은색 반사판'],
            ['6500K 안팎', '흐린 하늘, 휴대폰 화면 본래 흰색', '흰색 최대'],
            ['7000~7500K', '맑은 날 그늘, 푸른 새벽', '차가운 빛']])
     + '<p>휴대폰 화면의 하얀색은 대개 6500K 기준(D65)으로 맞춰져 있습니다. 그래서 <b>흰색 최대</b>가 가장 밝고, 숫자를 낮출수록 화면에서 파랑·초록을 덜어 내는 방식이라 빛의 양도 조금씩 줄어듭니다. 금색(3200K)이 은색보다 어둡게 느껴지는 것은 그 때문이며 고장이 아닙니다.</p>'),
    ('카메라 화이트밸런스와 맞추는 법',
     '<p>조명의 색온도를 정했다면 카메라도 그 숫자에 맞춰야 색이 정확하게 나옵니다. 이 도구는 조절 막대 아래에 “카메라 화이트밸런스 ○○K 근처”를 적어 줍니다.</p>'
     '<ul><li><b>아이폰 기본 카메라</b>: 화이트밸런스 숫자를 직접 고를 수 없어 자동으로 맞춥니다. 대신 사진 앱 <b>편집 → 따뜻함</b>으로 나중에 다듬을 수 있습니다.</li>'
     '<li><b>갤럭시 프로 모드</b>: 카메라 → 더보기 → 프로에서 <b>WB</b>를 눌러 켈빈 숫자를 고릅니다. 은색(6000K)으로 켰다면 WB도 6000K 안팎으로 두세요.</li>'
     '<li><b>미러리스·DSLR</b>: 화이트밸런스를 <b>색온도(K)</b> 모드로 바꾸고 같은 숫자를 넣습니다.</li>'
     '<li><b>라이트룸·VSCO 보정</b>: 흰 종이를 같이 찍어 두고 스포이트로 찍으면 정확히 맞춰집니다.</li></ul>'
     '<p>일부러 어긋나게 맞추는 방법도 있습니다. 카메라를 5600K에 두고 조명을 금색으로 켜면 얼굴이 노을빛으로 따뜻하게 물들고, 반대로 카메라를 3200K에 두고 조명을 은색으로 켜면 차분한 푸른 색감이 나옵니다.</p>'),
    ('켈빈 → RGB 변환식 (이 도구가 색을 만드는 방법)',
     '<p>화면은 빨강·초록·파랑 세 빛을 섞어 색을 만듭니다. 이 도구는 켈빈 값을 RGB로 바꿀 때 사진 보정 분야에서 널리 쓰이는 <b>타너 헬랜드(Tanner Helland) 근사식</b>을 씁니다. 흑체 복사 곡선을 1000~40000K 범위에서 맞춘 간단한 식입니다.</p>'
     '<ul><li>t = 켈빈 ÷ 100</li>'
     '<li>빨강: t ≤ 66이면 255, 아니면 329.70 × (t − 60)<sup>−0.1332</sup></li>'
     '<li>초록: t ≤ 66이면 99.47 × ln(t) − 161.12, 아니면 288.12 × (t − 60)<sup>−0.0755</sup></li>'
     '<li>파랑: t ≥ 66이면 255, t ≤ 19면 0, 그 사이는 138.52 × ln(t − 10) − 305.04</li></ul>'
     '<p>그대로 쓰면 6500K가 살짝 노르스름하게 나오므로, 화면 흰색(6500K)이 정확히 255·255·255가 되도록 세 값을 한 번 더 나눠 맞췄습니다. 그 결과 은색 6000K는 약 #FFF7F1(햇빛 5600K라면 #FFF0E6), 금색 3200K는 약 #FFB87D, 차가운 빛 7500K는 약 #E6ECFF가 됩니다. 마지막으로 밝기 %를 곱해 화면에 칠합니다. 조절 막대 아래에 지금 칠하는 색 코드와 RGB 숫자를 그대로 보여 주니, 다른 프로그램에서 같은 색을 재현할 때 참고하세요.</p>'),
    ('빛 모양 고르기 — 화면 전체·소프트박스·링라이트·가장자리·줄무늬',
     '<ul><li><b>화면 전체</b>: 화면 끝까지 같은 색으로 칠해 빛의 양이 가장 많습니다. 처음엔 이것부터 써 보세요.</li>'
     '<li><b>소프트박스</b>: 가운데는 밝고 가장자리로 갈수록 부드럽게 어두워집니다. 스튜디오 소프트박스처럼 빛 경계가 덜 딱딱해 피부가 매끈해 보입니다. 빛의 총량은 조금 줄어듭니다.</li>'
     '<li><b>링라이트</b>: 가운데를 비워 고리 모양을 만듭니다(태블릿·PC를 조명으로 두고 그 뒤에서 찍을 때 좋아요). 눈동자에 고리형 반짝임이 맺히고, 정면에서 볼 때 눈부심이 덜합니다. 구멍 크기는 막대로 바꿉니다.</li>'
     '<li><b>가장자리만</b>: 화면 테두리만 빛나는 액자 모양입니다. 유리·화장품 병 옆면에 가는 빛줄기를 넣거나, 안경 반사를 줄일 때 좋습니다.</li>'
     '<li><b>줄무늬</b>: 은색과 금색 띠를 비스듬히 번갈아 칠한 지브라 반사판 흉내입니다. 가까이 대면 줄이 비칠 수 있으니 30cm 이상 떨어뜨려 빛이 섞이게 쓰세요.</li></ul>'
     '<p>모든 모양은 기본적으로 <b>깜빡임 없는 고정 화면</b>입니다. 움직이는 효과가 필요한 뮤직비디오나 분위기 영상은 “천천히 색 바뀌기”를 직접 켰을 때만 색이 서서히 돕니다. 영상 촬영 중 깜빡이는 줄(플리커)이 보인다면 카메라 셔터 속도를 1/50초나 1/60초로 맞춰 보세요.</p>'),
    ('색 조명으로 분위기 사진 만들기',
     '<p><b>색 조명</b>을 고르면 색온도 막대 대신 무지개 막대가 나와 빨강·주황·초록·청록·파랑·보라·자홍을 자유롭게 고를 수 있습니다.</p>'
     '<ul><li><b>보라·자홍</b>: 네온사인 같은 감성 셀카, 클럽·파티 분위기.</li>'
     '<li><b>파랑·청록</b>: 밤 도시, 사이버펑크 느낌, 차가운 제품 컷.</li>'
     '<li><b>빨강</b>: 강렬한 인물 컷, 할로윈 연출.</li>'
     '<li><b>두 색 섞기</b>: 휴대폰 두 대를 얼굴 양옆에 두고 한쪽은 파랑, 한쪽은 자홍으로 켜면 SNS에서 많이 보는 투톤 조명이 됩니다.</li></ul>'
     '<p>원색 조명은 흰빛보다 훨씬 어둡게 느껴집니다. 화면이 빨강 하나만 켜면 초록·파랑 픽셀은 꺼지기 때문입니다. 색 조명은 아주 어두운 방에서 얼굴에 바짝 붙여 쓰는 게 요령입니다.</p>'),
    ('여러 대로 조명 세트 만들기 (2점·3점 조명)',
     '<p>휴대폰이나 태블릿이 두세 대 있으면 간단한 스튜디오 조명을 꾸밀 수 있습니다. <b>설정 링크 복사</b>를 누르면 지금 조합이 주소에 담기고(예: <code>?p=silver&amp;k=5600&amp;b=100&amp;m=ring</code>), 그 주소를 다른 기기에서 열면 똑같은 빛으로 바로 켜집니다. 카톡 나에게 보내기나 에어드롭으로 넘기면 편합니다.</p>'
     '<ol><li><b>키 라이트(주광)</b>: 태블릿이나 가장 큰 화면을 은색으로, 얼굴 앞 45도 위쪽.</li>'
     '<li><b>필 라이트(보조광)</b>: 휴대폰을 흰색이나 금색 70%로, 반대편 아래쪽.</li>'
     '<li><b>헤어·윤곽광</b>: 남는 휴대폰을 사람 뒤 머리 높이에 숨겨 은색이나 색 조명으로. 머리카락 테두리가 빛나 배경과 분리됩니다.</li></ol>'
     '<p>여러 대를 섞을 땐 색온도를 같게 맞추는 게 기본입니다. 기기마다 화면 색감이 조금씩 달라 같은 5600K라도 차이가 보일 수 있는데, 그럴 땐 막대를 100K씩 옮기며 눈으로 맞추세요.</p>'),
    ('조명판만 따로 열기 · 홈 화면 앱으로 쓰기',
     '<p>촬영 현장에서 매번 검색해 들어오기 번거롭다면 조명판만 따로 띄워 두세요. <b>조명판만 따로 열기</b>를 누르면 설명 글 없이 조명 화면이 곧장 켜지는 단독 창이 열립니다.</p>'
     '<ul><li><b>안드로이드 크롬</b>: 메뉴 ⋮ → <b>앱 설치</b>(또는 홈 화면에 추가). 설치하면 아이콘을 누르자마자 지난번 설정 그대로 조명이 켜집니다.</li>'
     '<li><b>아이폰 Safari</b>: 아래쪽 공유 버튼 → <b>홈 화면에 추가</b>. 카카오톡이나 네이버 앱 안에서 열었다면 Safari로 다시 열어야 추가 메뉴가 보입니다.</li>'
     '<li><b>PC 크롬·엣지</b>: 주소창 오른쪽 설치 아이콘을 누르면 작은 창 하나짜리 조명 앱이 생겨, 화상 회의 옆에 띄워 두기 좋습니다.</li></ul>'
     '<p>앱으로 열면 이 페이지의 설명과 메뉴는 접히고 조명 화면만 보입니다. 설명이 다시 필요하면 조명을 끈 뒤 아래쪽의 펼치기를 누르면 됩니다.</p>'),
    ('화면 꺼짐 방지와 배터리·발열',
     '<p>조명을 켜면 이 도구는 브라우저의 <b>화면 꺼짐 방지(Screen Wake Lock)</b> 기능으로 화면이 저절로 꺼지지 않게 붙잡습니다. 최신 크롬·삼성 인터넷·엣지, 그리고 iOS 16.4 이후 Safari에서 동작합니다. 지원하지 않는 브라우저에서는 켤 때 안내가 뜨니, 휴대폰 설정에서 <b>화면 자동 꺼짐 시간</b>을 10분 이상으로 늘려 두세요.</p>'
     '<p>최대 밝기로 하얀 화면을 계속 켜 두는 것은 휴대폰에게 가장 힘든 일 가운데 하나입니다. 1시간 가까이 켜면 배터리가 눈에 띄게 줄고 기기가 따뜻해집니다. 휴대폰이 뜨거워지면 스스로 밝기를 낮추기도 하므로, 긴 촬영이라면 충전기를 꽂고 케이스를 벗겨 열이 빠지게 두세요. OLED 화면은 같은 무늬를 몇 시간씩 띄우면 잔상이 남을 수 있어, 쉬는 시간엔 꺼 두는 편이 좋습니다.</p>'),
    ('반사판·LED 조명을 따로 사야 할 때',
     '<p>휴대폰 조명판은 지금 손에 있는 기기로 바로 해 보는 무료 대안입니다. 다음과 같은 경우라면 실제 장비를 고려하세요.</p>'
     '<ul><li>한낮 야외에서 전신·단체 사진을 자주 찍는다 → 지름 80~110cm 접이식 5in1 반사판(흰·은·금·검정·확산막)이 가장 가성비가 좋습니다.</li>'
     '<li>매일 라이브 방송이나 유튜브를 찍는다 → 색온도 조절되는 LED 패널이나 링라이트가 밝기와 색 정확도(CRI)에서 앞섭니다.</li>'
     '<li>1m 넘게 떨어져 비춰야 한다 → 휴대폰 화면으로는 빛이 닿지 않습니다.</li></ul>'
     '<p>반대로 가끔 찍는 중고 거래 사진, 집에서 하는 화상 면접, 여행지 카페에서의 얼굴 사진, 밤 캠핑 인물 사진 정도라면 휴대폰 두 대와 이 조명판으로 충분한 경우가 많습니다. 장비를 사기 전에 이 도구로 은색·금색 느낌을 먼저 비교해 보면 어떤 반사판이 내 취향에 맞는지도 알 수 있습니다.</p>'),
    ('상황별 추천 설정 한눈에 보기',
     tbl(['상황', '조명', '모양·밝기', '놓는 자리'],
         [['카페 창가 셀카(창이 옆)', '은색 반사판', '화면 전체 · 100%', '창 반대편 볼 쪽, 30cm'],
          ['겨울 그늘 인물', '금색 반사판', '화면 전체 · 100%', '턱 아래 45도, 무릎 높이'],
          ['줌·팀즈 화상 회의', '소프트 화이트', '소프트박스 · 70~90%', '노트북 옆 눈높이'],
          ['중고 거래 물건 사진', '흰색 최대', '화면 전체 · 100%', '물건 앞쪽 위, 20cm'],
          ['화장품·향수 병', '은색 반사판', '가장자리만 · 100%', '병 옆면, 15cm'],
          ['스테이크·빵 음식', '금색 반사판', '화면 전체 · 50%', '접시 앞쪽 아래'],
          ['야경 앞 인물', '골든아워 또는 은색', '소프트박스 · 80%', '얼굴 옆 45도'],
          ['네온 감성 셀카', '색 조명(보라·자홍)', '화면 전체 · 100%', '얼굴 한쪽 옆, 20cm']])
     + '<p>표의 값은 출발점입니다. 찍어 본 사진을 보고 그늘이 너무 남으면 더 가까이, 얼굴이 번들거리면 조금 떨어뜨리거나 소프트박스로 바꾸세요. 밝기를 낮추기보다 거리를 바꾸는 편이 빛의 질이 덜 망가집니다.</p>'),
    ('아기·반려동물 사진에 쓸 때 주의할 점',
     '<p>아기와 강아지·고양이는 갑자기 밝아지는 빛에 놀라기 쉽습니다. 처음엔 밝기 30%쯤으로 켜서 천천히 올리고, 눈 바로 앞이 아니라 옆에서 비추세요. 플래시처럼 번쩍이지 않고 계속 같은 빛이라 대개 금방 익숙해집니다.</p>'
     '<p>반려동물의 눈은 사람보다 빛을 더 많이 되돌려 보내서, 정면에서 비추면 눈이 하얗게 빛나는 사진이 나오기 쉽습니다. 조명 휴대폰을 카메라에서 한 뼘 이상 옆으로 옮기면 이런 반사가 줄어듭니다. 털이 검은 아이는 은색, 털이 하얀 아이는 소프트 화이트나 금색 낮은 밝기가 털결을 살리기 좋습니다.</p>'),
    ('자주 하는 실수 다섯 가지',
     '<ol><li><b>휴대폰 밝기를 안 올림</b> — 화면 설정 밝기가 절반이면 이 도구의 100%도 절반밖에 안 됩니다.</li>'
     '<li><b>너무 멀리 둠</b> — 1m 밖에선 효과가 거의 없습니다. 팔 길이 안으로 당기세요.</li>'
     '<li><b>방 조명과 색이 다름</b> — 주황 전등 아래에서 은색을 켜면 얼굴 한쪽만 파랗게 뜹니다. 금색이나 3000K대로 맞추세요.</li>'
     '<li><b>정면 아래에서만 비춤</b> — 턱 밑에서 바로 올려 비추면 공포 영화 조명이 됩니다. 비스듬히 옆이나 위로 옮기세요.</li>'
     '<li><b>메뉴가 켜진 채로 찍음</b> — 반투명 메뉴도 빛을 조금 가립니다. 몇 초 기다리면 저절로 숨으니 그때 셔터를 누르세요.</li></ol>'),
    ('태블릿·노트북·모니터를 조명판으로 쓸 때',
     '<p>화면이 클수록 같은 거리에서 빛이 넓고 부드럽게 퍼집니다. 아이패드나 갤럭시 탭은 휴대폰보다 면적이 서너 배 넓어서, 얼굴 전체를 고르게 채우는 소프트박스 역할을 제대로 합니다. 거치대에 세워 얼굴 옆 45도에 두고 은색이나 소프트 화이트로 켜 보세요.</p>'
     '<p>노트북은 화면을 뒤로 젖히는 각도로 빛 방향을 쉽게 조절할 수 있습니다. 탁상 제품 촬영이라면 노트북을 물건 앞에 놓고 화면을 살짝 앞으로 숙여 위에서 내려 비추게 하면 그림자가 아래로 자연스럽게 떨어집니다. 외장 모니터는 대개 휴대폰보다 최대 밝기가 낮으니 더 가까이 붙이세요.</p>'
     '<p>PC 브라우저에서는 F11이나 이 도구의 전체 화면으로 작업 표시줄까지 가린 뒤 켜야 가장자리까지 빛이 고르게 나옵니다. 모니터가 두 대라면 한쪽은 회의 화면, 다른 한쪽은 조명판으로 나눠 쓰는 구성이 재택근무에서 특히 편합니다. 모니터 자체 설정의 밝기와 색 모드(표준·sRGB)도 함께 확인하세요.</p>'),
]

FAQ = [
    ('휴대폰 화면을 조명으로 쓰면 정말 효과가 있나요?', '30~50cm 안의 얼굴이나 탁상 위 물건에는 그늘을 덜어 주는 효과가 분명히 있습니다. 실내·그늘·밤일수록 효과가 크고, 한낮 직사광선 아래 1m 넘는 거리에서는 거의 티가 나지 않습니다.'),
    ('은색 반사판과 금색 반사판 중 뭘 고를까요?', '색을 그대로 살리며 밝게 채우려면 은색, 피부를 따뜻하게 보이게 하거나 노을 분위기를 내려면 금색입니다. 잘 모르겠으면 은색으로 시작하세요.'),
    ('흰색 최대와 은색 반사판은 뭐가 달라요?', '흰색 최대는 화면이 낼 수 있는 가장 밝은 흰색(대개 약 6500K)이고, 은색은 6000K라 흰색보다 아주 조금 부드럽습니다. 햇빛과 똑같이 맞추려면 막대로 5600K까지 내리세요. 밝기가 가장 필요하면 흰색 최대가 낫습니다.'),
    ('밝기를 100%로 했는데도 어두워요.', '이 도구의 밝기는 화면 속 색만 바꿉니다. 휴대폰 설정의 밝기 막대를 끝까지 올리고 자동 밝기를 꺼야 화면 백라이트가 최대로 켜집니다.'),
    ('은색을 골랐는데 누렇게 나와요.', '야간 모드, 블루라이트 차단, 아이폰 Night Shift나 True Tone, 갤럭시 편안하게 화면 보기가 켜져 있는지 확인하세요. 켜져 있으면 화면 전체가 노랗게 바뀝니다.'),
    ('화면이 자꾸 꺼져요.', '조명을 켜면 화면 꺼짐 방지를 요청하지만 일부 브라우저나 절전 모드에서는 막힙니다. 휴대폰의 화면 자동 꺼짐 시간을 늘리거나 절전 모드를 꺼 주세요.'),
    ('셀카 찍는 휴대폰 하나로 조명까지 쓸 수 있나요?', '웹페이지는 카메라 앱 위에 빛을 띄울 수 없어 한 대로 동시에 쓰기는 어렵습니다. 예전 휴대폰이나 태블릿을 조명으로, 다른 휴대폰을 카메라로 쓰세요.'),
    ('조절 메뉴가 빛을 가려요.', '3~4초 손을 대지 않으면 메뉴가 저절로 숨습니다. 다시 조절하려면 화면을 한 번 톡 치세요. 메뉴 없이 좌우로 밀면 밝기, 위아래로 밀면 색온도가 바뀝니다.'),
    ('링라이트 모양은 언제 쓰나요?', '정면에서 얼굴을 비출 때 눈동자에 동그란 반짝임을 넣고 싶을 때 씁니다. 가운데가 어두워 정면에서 볼 때 눈부심도 덜합니다.'),
    ('색온도는 몇 K로 맞추면 되나요?', '주변 빛과 맞추는 게 기본입니다. 낮 창가는 5600K, 전구색 방은 3000~3200K, 흐린 날·그늘은 6500K 안팎이 출발점입니다.'),
    ('카메라 화이트밸런스는 어떻게 맞추나요?', '갤럭시 프로 모드나 미러리스에서 WB를 켈빈으로 바꾸고 조명과 같은 숫자를 넣으세요. 아이폰 기본 카메라는 자동이라 나중에 사진 편집의 따뜻함으로 조절합니다.'),
    ('여러 휴대폰을 같은 색으로 켜려면요?', '설정 링크 복사를 눌러 나온 주소를 다른 기기로 보내 열면 색온도·밝기·모양이 똑같이 켜집니다.'),
    ('홈 화면에 추가하면 뭐가 좋아요?', '아이콘을 누르면 설명 없이 조명 화면이 바로 켜지고, 지난번에 쓴 프리셋·색온도·밝기·모양이 그대로 기억돼 있습니다. 가입이나 결제는 없습니다.'),
    ('영상에서 화면이 깜빡여 보여요.', '이 조명판은 기본적으로 움직이지 않는 단색입니다. 그래도 줄이 생기면 카메라 셔터 속도를 1/50초나 1/60초로 맞추고, 천천히 색 바뀌기는 꺼 두세요.'),
    ('오래 켜 두면 휴대폰에 무리가 가나요?', '최대 밝기 흰 화면은 배터리 소모와 발열이 큽니다. 긴 촬영이면 충전기를 꽂고, 쉬는 동안엔 꺼 두는 편이 좋습니다.'),
]

NAME = '휴대폰 조명판 – 은색·금색 반사판, 링라이트 화면 조명'
P = dict(
    slug='screen-light', url='/design/screen-light.html', sec=('디자인', '/design/'),
    crumb3=' › 휴대폰 조명판', nosafe=True, warn='',
    name=NAME,
    desc='휴대폰·태블릿 화면을 촬영 보조광으로. 은색 반사판(6000K)·금색 반사판(3200K)·흰색 최대·은금 혼합, 2700~7500K 색온도, 링라이트·소프트박스 모양, 화면 꺼짐 방지. 인물·제품·음식·야간 촬영 배치법까지, 무료.',
    h1='휴대폰 <b>조명판</b>',
    lead='휴대폰 화면을 은색·금색 반사판이나 링라이트처럼 켜서 얼굴·제품 그늘을 덜어 보세요. 조명을 고르는 순간 화면 전체가 그 빛이 되고, 손가락으로 밀어 밝기·색온도를 바로 바꿀 수 있어요.',
    tool=(SL_HTML, '<script>' + SL_JS + '</script>'),
    body=BODY,
    faq=FAQ,
    rel=body_rel(),
    src='<li><a href="https://www.adobe.com/creativecloud/photography/hub/guides/how-to-use-photo-reflectors.html" rel="noopener" target="_blank">Adobe — How to use photo reflectors</a> — 흰색·은색·금색 반사판의 차이</li>'
        '<li><a href="https://www.manfrotto.com/us-en/stories/photography-lighting-reflectors" rel="noopener" target="_blank">Manfrotto — Photography lighting reflectors</a> — 은색(단단하고 차가운 빛)·금색(따뜻한 빛)·혼합 면</li>'
        '<li><a href="https://tannerhelland.com/2012/09/18/convert-temperature-rgb-algorithm-code.html" rel="noopener" target="_blank">Tanner Helland — 색온도(K)를 RGB로 바꾸는 식</a></li>'
        '<li><a href="https://developer.mozilla.org/ko/docs/Web/API/Screen_Wake_Lock_API" rel="noopener" target="_blank">MDN — Screen Wake Lock API</a> — 화면 꺼짐 방지</li>',
)


def build():
    url = G.page(P)
    dst = os.path.join(G.ROOT, 'overlay', url.lstrip('/'))
    s = open(dst, encoding='utf-8').read()
    # 한글(HWP) 틀에서 온 무거운 문서 엔진 스크립트는 이 페이지에 필요 없어 뺀다
    s = re.sub(r'<script src="/assets/js/(hlpdf|hlocr|hlhwp|hlhwpkit)\.js[^"]*"></script>\n?', '', s)
    s = s.replace('"applicationCategory": "UtilitiesApplication"', '"applicationCategory": "PhotographyApplication"')
    open(dst, 'w', encoding='utf-8').write(s)
    return url


if __name__ == '__main__':
    print('wrote', build())
