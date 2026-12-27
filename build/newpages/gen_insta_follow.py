# -*- coding: utf-8 -*-
"""홍라이프 도구 — 인스타 맞팔 확인 (언팔한 사람·맞팔 안 한 사람 찾기)
인스타그램 '내 정보 내보내기' 파일(ZIP·JSON·HTML)을 브라우저 안에서만 읽어
맞팔 안 한 사람 / 나만 팔로우받는 사람(팬) / 맞팔 / 지난번과 비교(언팔·새 팔로워·사라진 계정)를 보여준다.
서버로 아무것도 보내지 않는다. 지난번 결과는 이 기기 localStorage 에만 저장.
인스타 프로필·스토리·DM 링크로 열면 인스타 앱 안 브라우저에서 바로 쓰도록 가볍게(JSZip 은 ZIP 올릴 때만 불러옴)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G

IG_CSS = """<style>
.ig{--p:#6E56D8;--p2:#4F6FE0;--pd:#4B36A8;--ps:#F1EDFD;--pl:#DDD5FA;--tl:#1F9E95;--tld:#137A72;--tls:#E4F6F3;--cr:#E0607E;--crd:#B83A5A;--crs:#FDEBEF;--sk:#3D8FE0;--skd:#2B6FB8;--sks:#E8F2FD;--ink:#1E2340;--sub:#596081;--line:#E2E5F3;--bg:#F6F7FD;--ig:linear-gradient(45deg,#DD2A7B,#8134AF 55%,#515BD4);
 margin:0 0 18px;color:var(--ink);font-weight:400}
.ig,.ig *{box-sizing:border-box}
.ig b,.ig strong,.ig h3,.ig h4{font-weight:600}
.ig button,.ig input,.ig select{font-family:inherit;color:var(--ink)}
.ig-box{background:#fff;border:1px solid var(--line);border-radius:20px;overflow:hidden;box-shadow:0 2px 14px rgba(60,70,160,.06)}
/* 단계 표시 */
.ig-steps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;margin:0;padding:12px 12px 10px;list-style:none;border-bottom:1px solid var(--line);background:linear-gradient(135deg,#F4F1FE,#EEF5FE 60%,#ECF8F6)}
.ig-steps li{display:flex;align-items:center;gap:7px;min-width:0;font-size:13.5px;color:var(--sub);position:relative;padding:0 4px}
.ig-steps li+li:before{content:"";position:absolute;left:-6px;top:50%;width:8px;height:1px;background:var(--pl)}
.ig-steps i{flex:none;width:24px;height:24px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:12.5px;background:#fff;border:1px solid var(--pl);color:var(--pd)}
.ig-steps span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ig-steps li.on{color:var(--ink)}
.ig-steps li.on i{background:var(--p);border-color:var(--p);color:#fff}
.ig-steps li.ok i{background:var(--tls);border-color:var(--tl);color:var(--tld)}
.ig-in{padding:16px 14px 18px}
/* 올리기 */
.ig-drop{position:relative;border:1.5px dashed #C9BFF5;border-radius:18px;background:linear-gradient(160deg,#FAF8FF,#F3F7FF);padding:22px 14px 18px;text-align:center}
.ig-drop.over{border-color:var(--p);background:var(--ps)}
.ig-badge{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;color:var(--pd);background:#fff;border:1px solid var(--pl);border-radius:999px;padding:4px 10px 4px 5px;margin-bottom:10px}
.ig-badge em{width:18px;height:18px;border-radius:6px;background:var(--ig);display:inline-flex;align-items:center;justify-content:center}
.ig-badge em:after{content:"";width:8px;height:8px;border:1.6px solid #fff;border-radius:50%}
.ig-drop h3{margin:0 0 6px;font-size:18px;line-height:1.4;word-break:keep-all}
.ig-drop p{margin:0 0 14px;font-size:13.5px;color:var(--sub);line-height:1.55;word-break:keep-all}
.ig-up{display:inline-flex;align-items:center;justify-content:center;gap:8px;width:100%;max-width:340px;min-height:56px;border:0;border-radius:16px;background:linear-gradient(120deg,#7A63DC,#5C78E2);color:#fff!important;font-size:17px;font-weight:600;cursor:pointer;box-shadow:0 6px 18px rgba(92,90,220,.25)}
.ig-up:active{transform:translateY(1px)}
.ig-file{position:absolute;width:1px;height:1px;opacity:0;pointer-events:none}
.ig-sub{display:flex;gap:6px;justify-content:center;flex-wrap:wrap;margin-top:12px}
.ig-sbtn{border:1px solid var(--line);background:#fff;border-radius:999px;padding:6px 12px;font-size:13px;cursor:pointer;color:var(--sub);white-space:nowrap}
.ig-sbtn:hover{border-color:var(--pl);color:var(--pd)}
.ig-have{display:flex;gap:6px;justify-content:center;flex-wrap:wrap;margin-top:10px;font-size:12.5px}
.ig-have span{border-radius:999px;padding:3px 9px;background:var(--bg);color:var(--sub)}
.ig-have span.y{background:var(--tls);color:var(--tld)}
.ig-msg{margin:10px 0 0;font-size:13.5px;line-height:1.55;border-radius:12px;padding:9px 12px;background:var(--crs);color:var(--crd);text-align:left;display:none}
.ig-msg.on{display:block}
.ig-msg.info{background:var(--sks);color:var(--skd)}
.ig-tip{margin:12px 0 0;font-size:12.5px;color:var(--sub);line-height:1.55;text-align:left;background:#fff;border:1px solid var(--line);border-radius:12px;padding:9px 12px}
.ig-tip b{color:var(--pd)}
/* 받는 법 */
.ig-how{margin-top:16px}
.ig-how h3{margin:0 0 4px;font-size:16px;display:flex;align-items:center;gap:8px}
.ig-how h3 small{font-weight:400;color:var(--sub);font-size:12.5px}
.ig-how>p{margin:0 0 10px;font-size:13px;color:var(--sub);line-height:1.55}
.ig-hl{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr;gap:8px;counter-reset:h}
.ig-hl li{counter-increment:h;display:flex;gap:10px;align-items:flex-start;background:var(--bg);border-radius:14px;padding:10px 12px;font-size:14px;line-height:1.5;min-width:0;word-break:keep-all;overflow-wrap:anywhere}
.ig-hl li:before{content:counter(h);flex:none;width:24px;height:24px;border-radius:8px;background:#fff;border:1px solid var(--pl);color:var(--pd);font-size:12.5px;display:flex;align-items:center;justify-content:center;margin-top:1px}
.ig-hl li:nth-child(3n+2):before{border-color:#BFE6E1;color:var(--tld)}
.ig-hl li:nth-child(3n):before{border-color:#F6C9D4;color:var(--crd)}
.ig-hl b{font-weight:600;color:var(--ink)}
.ig-hl small{display:block;color:var(--sub);font-size:12.5px;margin-top:2px}
.ig-hl .k{display:inline-block;background:#fff;border:1px solid var(--line);border-radius:6px;padding:0 6px;margin:1px 1px;font-size:13px;white-space:nowrap}
.ig-wait{margin-top:10px;border-radius:14px;padding:11px 12px;background:linear-gradient(120deg,#F1EDFD,#E8F2FD);font-size:13.5px;line-height:1.55;display:flex;gap:10px;align-items:flex-start;flex-wrap:wrap}
.ig-wait div{flex:1 1 200px;min-width:0}
/* 결과 */
.ig-top{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:10px}
.ig-top h3{margin:0;font-size:16px;flex:1 1 auto;min-width:0}
.ig-top h3 small{display:block;font-weight:400;font-size:12.5px;color:var(--sub);margin-top:2px}
.ig-demo{font-size:12px;background:var(--crs);color:var(--crd);border-radius:6px;padding:2px 7px;margin-left:4px;vertical-align:2px;font-weight:400}
.ig-kpi{display:grid;grid-template-columns:116px minmax(0,1fr);gap:10px;align-items:stretch;margin-bottom:12px}
.ig-ring{background:linear-gradient(150deg,#F3F0FE,#EAF3FE);border-radius:16px;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:8px 4px}
.ig-ring svg{display:block;width:84px;height:84px}
.ig-ring small{font-size:12px;color:var(--sub);margin-top:2px}
.ig-nums{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
.ig-nums div{background:var(--bg);border-radius:12px;padding:9px 8px;min-width:0;text-align:center}
.ig-nums small{display:block;font-size:12px;color:var(--sub);white-space:nowrap}
.ig-nums b{display:block;font-size:19px;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ig-nums div:nth-child(1) b{color:var(--pd)}.ig-nums div:nth-child(2) b{color:var(--skd)}.ig-nums div:nth-child(3) b{color:var(--tld)}
.ig-nums .w{grid-column:1/-1;text-align:left;font-size:13px;color:var(--sub);background:#fff;border:1px solid var(--line);line-height:1.5}
.ig-nums .w b{display:inline;font-size:13px;color:var(--crd)}
.ig-tabs{display:flex;gap:6px;flex-wrap:wrap;padding:2px 0 8px}
.ig-tabs::-webkit-scrollbar{display:none}
.ig-tabs button{flex:none;border:1px solid var(--line);background:#fff;border-radius:999px;padding:7px 12px;font-size:13.5px;cursor:pointer;color:var(--sub);white-space:nowrap}
.ig-tabs button em{font-style:normal;font-size:12px;margin-left:4px;opacity:.85}
.ig-tabs button[aria-pressed=true]{background:var(--p);border-color:var(--p);color:#fff}
.ig-tabs button[data-t=fan][aria-pressed=true]{background:var(--sk);border-color:var(--sk)}
.ig-tabs button[data-t=mu][aria-pressed=true]{background:var(--tl);border-color:var(--tl)}
.ig-tabs button[data-t=diff][aria-pressed=true]{background:var(--cr);border-color:var(--cr)}
.ig-tabs button[data-t=pd][aria-pressed=true]{background:#7C88B8;border-color:#7C88B8}
.ig-desc{font-size:13px;color:var(--sub);margin:0 0 8px;line-height:1.55;word-break:keep-all}
.ig-bar{display:flex;gap:6px;align-items:center;margin-bottom:8px;flex-wrap:wrap}
.ig-q{position:relative;flex:1 1 160px;min-width:0}
.ig .ig-q input{width:100%;border:1px solid var(--line);border-radius:10px;padding:7px 10px 7px 30px;min-height:38px;font-size:16px;background:var(--bg)}
.ig .ig-q input:focus,.ig .ig-sort:focus{outline:0;box-shadow:0 0 0 3px var(--pl);border-color:var(--p)}
.ig-q svg{position:absolute;left:10px;top:12px;color:var(--sub)}
.ig .ig-sort{width:auto;min-height:38px;border:1px solid var(--line);background:#fff url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6'%3E%3Cpath d='M1 1l4 4 4-4' fill='none' stroke='%23596081' stroke-width='1.4'/%3E%3C/svg%3E") no-repeat right 9px center;appearance:none;-webkit-appearance:none;border-radius:10px;padding:7px 26px 7px 10px;font-size:13.5px;cursor:pointer;flex:none}
.ig-seg{display:flex;gap:4px;background:var(--bg);border-radius:12px;padding:3px;margin-bottom:8px;flex-wrap:wrap}
.ig-seg::-webkit-scrollbar{display:none}
.ig-seg button{flex:1 1 auto;min-width:0;border:0;background:none;border-radius:9px;padding:7px 10px;font-size:13px;cursor:pointer;color:var(--sub);white-space:nowrap}
.ig-seg button[aria-pressed=true]{background:#fff;color:var(--ink);box-shadow:0 1px 4px rgba(60,70,160,.14)}
.ig-seg button[data-s=un][aria-pressed=true]{color:var(--crd)}
.ig-seg button[data-s=nw][aria-pressed=true]{color:var(--tld)}
.ig-seg button[data-s=gone][aria-pressed=true]{color:var(--skd)}
.ig-list{border:1px solid var(--line);border-radius:14px;overflow:hidden}
.ig-it{display:flex;align-items:center;gap:10px;padding:9px 10px 9px 12px;border-bottom:1px solid var(--line);min-width:0}
.ig-it:last-child{border-bottom:0}
.ig-av{flex:none;width:36px;height:36px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:14px;color:#fff;text-transform:uppercase}
.ig-it .l{flex:1;min-width:0}
.ig-it a.u{display:block;font-size:15px;color:var(--ink);text-decoration:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ig-it a.u:hover{color:var(--pd);text-decoration:underline}
.ig-it .m{font-size:12.5px;color:var(--sub);margin-top:1px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ig-tag{display:inline-block;font-size:11px;border-radius:5px;padding:0 5px;margin-right:4px;vertical-align:1px}
.ig-tag.c{background:var(--crs);color:var(--crd)}.ig-tag.t{background:var(--tls);color:var(--tld)}.ig-tag.s{background:var(--sks);color:var(--skd)}.ig-tag.p{background:var(--ps);color:var(--pd)}
.ig-go{flex:none;border:1px solid var(--line);border-radius:9px;padding:5px 9px;font-size:12.5px;color:var(--sub);text-decoration:none;white-space:nowrap}
.ig-go:hover{border-color:var(--pl);color:var(--pd)}
.ig-empty{text-align:center;color:var(--sub);padding:26px 14px;font-size:14px;line-height:1.6;word-break:keep-all}
.ig-more{display:block;margin:10px auto 2px}
.ig-acts{display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end;margin-top:8px}
.ig-trend{background:#fff;border:1px solid var(--line);border-radius:14px;padding:8px 8px 4px;margin-bottom:10px}
.ig-trend svg{display:block;width:100%;height:auto}
.ig-trend p{margin:0 4px 4px;font-size:12px;color:var(--sub)}
/* 공유 카드 */
.ig-share{margin-top:16px;border-radius:18px;padding:14px;background:linear-gradient(150deg,#F5F2FE,#EEF5FE 55%,#EEF8F6)}
.ig-share h3{margin:0 0 3px;font-size:16px}
.ig-share>p{margin:0 0 10px;font-size:13px;color:var(--sub);line-height:1.5}
.ig-sh{display:flex;gap:14px;align-items:flex-start;flex-wrap:wrap}
.ig-prev{flex:none;width:150px;max-width:44%}
.ig-prev img{display:block;width:100%;height:auto;border-radius:12px;box-shadow:0 6px 20px rgba(60,60,150,.18);background:#fff}
.ig-shc{flex:1 1 160px;min-width:0;display:flex;flex-direction:column;gap:8px}
.ig-shc .ig-seg{background:#fff;margin:0}
.ig-save{border:1px solid #CFC5F6;border-radius:12px;background:#fff;color:var(--pd)!important;padding:9px 14px;font-size:14.5px;cursor:pointer;font-weight:500}
.ig-shc small{font-size:12px;color:var(--sub);line-height:1.5}
.ig-foot{font-size:12px;color:var(--sub);padding:9px 14px 11px;line-height:1.55;border-top:1px solid var(--line);background:#FBFBFE}
.ig-foot b{font-weight:600}
.ig-load{display:none;align-items:center;justify-content:center;gap:8px;font-size:14px;color:var(--pd);margin-top:12px}
.ig-load.on{display:flex}
.ig-load i{width:16px;height:16px;border-radius:50%;border:2px solid var(--pl);border-top-color:var(--p);animation:igs .8s linear infinite}
@keyframes igs{to{transform:rotate(360deg)}}
@media(min-width:760px){
 .ig-in{padding:20px 22px 22px}
 .ig-hl{grid-template-columns:repeat(2,minmax(0,1fr))}
 .ig-kpi{grid-template-columns:150px minmax(0,1fr)}
 .ig-nums{grid-template-columns:repeat(3,minmax(0,1fr))}
 .ig-nums b{font-size:22px}
 .ig-prev{width:170px}
}
@media(max-width:380px){.ig-steps li{font-size:12.5px;gap:5px}.ig-steps i{width:22px;height:22px}.ig-kpi{grid-template-columns:100px minmax(0,1fr)}.ig-nums b{font-size:17px}}
</style>"""

ICON_UP = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 16V4M6 10l6-6 6 6"/><path d="M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3"/></svg>'
ICON_Q = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>'

IG_HTML = IG_CSS + """
<section class="ig" id="ig" aria-label="인스타 맞팔 확인">
 <div class="ig-box">
  <ol class="ig-steps" id="igSteps"><li data-n="1" class="on"><i>1</i><span>파일 받기</span></li><li data-n="2" class="on"><i>2</i><span>올리기</span></li><li data-n="3"><i>3</i><span>확인</span></li></ol>
  <div class="ig-in">
   <div id="igStart">
    <div class="ig-drop" id="igDrop">
     <div class="ig-badge"><em></em>비밀번호·로그인 없이</div>
     <h3>인스타 ‘내 정보’ 파일을 올려 주세요</h3>
     <p>받은 <b>ZIP 그대로</b> 올리면 돼요. 압축을 풀었다면 <b>followers_1.json</b>과 <b>following.json</b>을 같이 골라 주세요. HTML 형식도 돼요.</p>
     <label class="ig-up" for="igFile">""" + ICON_UP + """ 파일 올리기</label>
     <input class="ig-file" id="igFile" type="file" accept=".zip,.json,.html,.htm,application/zip,application/json,text/html" multiple>
     <div class="ig-have" id="igHave" hidden></div>
     <div class="ig-load" id="igLoad"><i></i><span>파일 읽는 중…</span></div>
     <div class="ig-msg" id="igMsg" role="status"></div>
     <div class="ig-sub"><button type="button" class="ig-sbtn" id="igSample">예시로 먼저 보기</button><button type="button" class="ig-sbtn" id="igCopyUrl">이 페이지 주소 복사</button></div>
     <div class="ig-tip" id="igApp" hidden>인스타 앱 안에서 열었어요. <b>파일 올리기</b>를 누르고 <b>파일(내 파일)</b>에서 받은 ZIP을 고르면 돼요. 파일이 안 보이면 오른쪽 위 <b>⋯ → 외부 브라우저로 열기</b>를 눌러 주세요.</div>
    </div>
    <div class="ig-how" id="igHow">
     <h3>① 파일 받는 법 <small>휴대폰 인스타 앱 · 1분</small></h3>
     <p>인스타그램이 직접 만들어 주는 내 팔로워·팔로잉 목록이에요. 이 도구는 그 파일만 읽어요.</p>
     <ol class="ig-hl">
      <li><div>내 프로필에서 오른쪽 위 <span class="k">☰</span> → <b>계정 센터</b><small>‘설정 및 활동’ 맨 위에 있어요</small></div></li>
      <li><div><b>내 정보 및 권한</b> → <b>내 정보 내보내기</b><small>예전 이름: 내 정보 다운로드</small></div></li>
      <li><div><b>내보내기 만들기</b> → 내 인스타 계정 고르기 → <b>기기로 내보내기</b></div></li>
      <li><div><b>정보 맞춤 설정</b>에서 다 끄고 <b>팔로워 및 팔로잉</b>만 켜기<small>‘연결된 계정’ 묶음 안에 있어요 · 파일이 작아져 빨리 와요</small></div></li>
      <li><div>기간 <b>전체 기간</b> · 형식 <b>JSON</b> → <b>내보내기 시작</b><small>‘지난 1년’으로 두면 오래된 팔로워가 빠져요 · HTML로 받아도 돼요</small></div></li>
      <li><div>알림·메일이 오면 같은 화면 <b>사용 가능한 다운로드</b>에서 <b>다운로드</b><small>보통 몇 분~몇 시간 · 다운로드는 4일 동안만 돼요</small></div></li>
     </ol>
     <div class="ig-wait"><div><b>파일 준비되면 여기서 이어서</b> — 이 페이지로 돌아와 위의 <b>② 파일 올리기</b>만 누르면 끝이에요. 다음 달에 또 올리면 그사이 누가 언팔했는지도 알려 드려요.</div></div>
    </div>
   </div>

   <div id="igRes" hidden>
    <div class="ig-top"><h3 id="igTitle">맞팔 결과</h3><button type="button" class="ig-sbtn" id="igAgain">다른 파일 올리기</button></div>
    <div class="ig-kpi">
     <div class="ig-ring" id="igRing"></div>
     <div class="ig-nums" id="igNums"></div>
    </div>
    <div class="ig-tabs" id="igTabs" role="tablist"></div>
    <p class="ig-desc" id="igDesc"></p>
    <div id="igTrend"></div>
    <div class="ig-seg" id="igSeg" hidden></div>
    <div class="ig-bar">
     <div class="ig-q">""" + ICON_Q + """<input id="igQ" type="search" placeholder="아이디 검색" autocomplete="off" aria-label="아이디 검색"></div>
     <select class="ig-sort" id="igSort" aria-label="정렬"><option value="new">최근 팔로우 순</option><option value="old">오래된 순</option><option value="abc">가나다·ABC 순</option></select>
    </div>
    <div class="ig-list" id="igList"></div>
    <div class="ig-acts"><button type="button" class="ig-sbtn" id="igCopy">아이디 복사</button><button type="button" class="ig-sbtn" id="igCsv">CSV 저장</button></div>
    <div class="ig-share" id="igShare">
     <h3>스토리 공유 카드</h3>
     <p>아이디 명단은 빼고 숫자만 넣었어요. 저장해서 스토리에 올려 보세요.</p>
     <div class="ig-sh">
      <div class="ig-prev"><img id="igCardImg" alt="맞팔 통계 공유 카드 미리보기" width="1080" height="1920"></div>
      <div class="ig-shc">
       <div class="ig-seg" id="igRatio"><button type="button" data-r="story" aria-pressed="true">스토리 9:16</button><button type="button" data-r="sq" aria-pressed="false">게시물 1:1</button></div>
       <button type="button" class="ig-save" id="igSave">이미지 저장</button>
       <small>인스타 앱 안에서는 저장이 안 될 수 있어요. 그럴 땐 미리보기 그림을 <b>길게 눌러 저장</b>하세요.</small>
      </div>
     </div>
    </div>
   </div>
  </div>
  <p class="ig-foot">파일은 <b>서버로 전송되지 않고</b> 이 기기 브라우저 안에서만 읽어요. ‘지난번과 비교’용 아이디 목록만 이 기기에 저장돼요(<button type="button" class="ig-sbtn" id="igForget" style="padding:2px 8px;font-size:12px">저장 지우기</button>). 인스타그램·Meta와 무관한 독립 도구예요.</p>
 </div>
</section>"""

IG_JS = r"""
(function(){
var $=function(i){return document.getElementById(i)};
var R=$('ig');if(!R)return;
var KEY='hl_igfollow_v1',MAXH=6;
var S,cur={tab:'nf',seg:'un',sort:'new',q:'',lim:50},res=null,prev=null,hist=[],demo=false,ratio='story',got={};
var COLS=['#6E56D8','#1F9E95','#E0607E','#3D8FE0','#8E6BE0','#2A9BB8','#C8577E','#5A7BE0'];
function blank(){return {fr:{},fg:{},pd:{},date:0}}
S=blank();
function esc(s){return String(s==null?'':s).replace(/[<>&"]/g,function(c){return{'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;'}[c]})}
function pad(n){return (n<10?'0':'')+n}
function day(ts){if(!ts)return '';var d=new Date(ts*1000);return d.getFullYear()+'.'+pad(d.getMonth()+1)+'.'+pad(d.getDate())}
function num(n){return Number(n||0).toLocaleString('ko-KR')}
function norm(u){return String(u||'').trim().replace(/^@/,'').replace(/\/+$/,'').toLowerCase()}
function fromHref(h){var m=String(h||'').match(/instagram\.com\/(?:_u\/)?([A-Za-z0-9._]{1,30})(?:[\/?#]|$)/);return m&&!/^(accounts|explore|p|reel|reels|stories|direct)$/i.test(m[1])?m[1]:''}
function okId(u){return /^[a-z0-9._]{1,30}$/.test(u)}
function add(map,u,ts){u=norm(u);if(!okId(u))return 0;var t=+ts||0;if(!(u in map))map[u]=t;else if(t&&(!map[u]||t<map[u]))map[u]=t;return 1}
function kindOf(name){var n=String(name).toLowerCase().split('/').pop();
 if(/^followers(_\d+)?\.(json|html?)$/.test(n))return 'fr';
 if(/^following(_\d+)?\.(json|html?)$/.test(n))return 'fg';
 if(/^pending_follow_requests\.(json|html?)$/.test(n))return 'pd';
 return ''}
/* ── JSON: followers_1.json(배열) / following.json({relationships_following:[…]}) / 새 형식(title=아이디, href=/_u/아이디) ── */
function parseJSON(txt,name){
 var j;try{j=JSON.parse(txt)}catch(e){return 0}
 var k=kindOf(name),arr=null;
 if(Array.isArray(j)){arr=j;k=k||'fr'}
 else if(j&&typeof j==='object'){var ks=Object.keys(j);for(var i=0;i<ks.length;i++){var key=ks[i];if(!Array.isArray(j[key]))continue;
  var kk=/following/.test(key)?'fg':/follow_requests_sent|pending/.test(key)?'pd':/followers/.test(key)?'fr':'';if(kk){arr=j[key];k=k||kk;break}}}
 if(!arr||!k)return 0;
 var n=0;arr.forEach(function(it){if(!it||typeof it!=='object')return;var s=(it.string_list_data||[])[0]||{};
  var u=s.value||fromHref(s.href)||it.title||it.value||fromHref(it.href);n+=add(S[k],u,s.timestamp||it.timestamp)});
 if(n)got[k]=(got[k]||0)+1;return n;
}
/* ── HTML 형식 내보내기 ── */
var MON={jan:1,feb:2,mar:3,apr:4,may:5,jun:6,jul:7,aug:8,sep:9,oct:10,nov:11,dec:12};
function pdate(s){s=String(s||'');var m=s.match(/\b([A-Za-z]{3})[a-z]*\.?\s+(\d{1,2}),?\s+(\d{4})/),y,mo,d;
 if(m&&MON[m[1].toLowerCase()]){y=+m[3];mo=MON[m[1].toLowerCase()];d=+m[2]}
 else if(m=s.match(/(\d{4})\s*[.\-\/년]\s*(\d{1,2})\s*[.\-\/월]\s*(\d{1,2})/)){y=+m[1];mo=+m[2];d=+m[3]}
 else if(m=s.match(/(\d{1,2})월\s*(\d{1,2})일?,?\s*(\d{4})/)){y=+m[3];mo=+m[1];d=+m[2]}
 else return 0;
 if(y<2010||mo<1||mo>12)return 0;return Math.floor(new Date(y,mo-1,d,12).getTime()/1000)}
function parseHTML(txt,name){
 var k=kindOf(name);if(!k)return 0;
 var doc;try{doc=new DOMParser().parseFromString(txt,'text/html')}catch(e){return 0}
 var n=0;doc.querySelectorAll('a[href*="instagram.com"]').forEach(function(a){
  var u=fromHref(a.getAttribute('href'));if(!u)return;
  var box=a.closest('._a6-g,.pam')||(a.parentNode&&a.parentNode.parentNode)||a.parentNode;var tx=box?box.textContent.replace(a.textContent,''):'';
  n+=add(S[k],u,pdate(tx))});
 if(n)got[k]=(got[k]||0)+1;return n;
}
function parseAny(txt,name){return /\.html?$/i.test(name)?parseHTML(txt,name):parseJSON(txt,name)}
/* ── ZIP (JSZip 은 이때만 불러옴) ── */
var zipP=null;
function loadZip(){if(window.JSZip)return Promise.resolve(window.JSZip);if(zipP)return zipP;
 var v=(window.HL_V&&HL_V['/assets/vendor/jszip.min.js'])||'1';
 zipP=new Promise(function(ok,no){function tag(src,next){var s=document.createElement('script');s.src=src;s.onload=function(){window.JSZip?ok(window.JSZip):next()};s.onerror=next;document.head.appendChild(s)}
  tag('/assets/vendor/jszip.min.js?v='+v,function(){tag('https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js',function(){zipP=null;no(new Error('zip'))})})});
 return zipP}
function readZip(f){return loadZip().then(function(JZ){return JZ.loadAsync(f)}).then(function(z){var jobs=[];
 z.forEach(function(path,e){if(e.dir||!kindOf(path))return;if(/(^|\/)__MACOSX\//.test(path))return;
  jobs.push(e.async('string').then(function(t){var n=parseAny(t,path);if(n&&e.date){var ts=Math.floor(e.date.getTime()/1000);if(ts>S.date)S.date=ts}}))});
 return Promise.all(jobs)})}
function msg(t,info){var m=$('igMsg');m.innerHTML=t||'';m.className='ig-msg'+(t?' on':'')+(info?' info':'')}
function loading(on){$('igLoad').classList.toggle('on',!!on)}
function handle(list){
 var files=[].slice.call(list||[]);if(!files.length)return;msg('');loading(true);demo=false;
 var jobs=files.map(function(f){var nm=f.name||'';
  if(/\.zip$/i.test(nm)||/zip/.test(f.type))return readZip(f).catch(function(e){throw e&&e.message==='zip'?'zipload':'zip'});
  if(/\.(json|html?)$/i.test(nm))return f.text().then(function(t){var n=parseAny(t,nm);if(n&&f.lastModified){var ts=Math.floor(f.lastModified/1000);if(ts>S.date)S.date=ts}if(!n)got.bad=(got.bad||[]).concat(nm)});
  got.bad=(got.bad||[]).concat(nm);return Promise.resolve()});
 Promise.all(jobs).then(done,function(e){loading(false);
  msg(e==='zipload'?'ZIP을 여는 도구를 불러오지 못했어요. 인터넷 연결을 확인하거나, 압축을 풀고 <b>followers_1.json</b>·<b>following.json</b>을 올려 주세요.':'ZIP 파일을 열지 못했어요. 인스타에서 받은 원래 ZIP인지 확인해 주세요. 나뉘어 온 ZIP은 모두 같이 고르면 돼요.')});
}
function haveBox(){var h=$('igHave'),a=Object.keys(S.fr).length,b=Object.keys(S.fg).length;h.hidden=!(a||b);
 h.innerHTML='<span class="'+(a?'y':'')+'">'+(a?'✓ 팔로워 '+num(a)+'명':'팔로워 파일 없음')+'</span><span class="'+(b?'y':'')+'">'+(b?'✓ 팔로잉 '+num(b)+'명':'팔로잉 파일 없음')+'</span>'}
function done(){
 loading(false);haveBox();
 var a=Object.keys(S.fr).length,b=Object.keys(S.fg).length;
 if(!a&&!b){msg('팔로워·팔로잉 목록을 찾지 못했어요. 내보낼 때 <b>팔로워 및 팔로잉</b>을 골랐는지 확인해 주세요. (안에 <b>connections/followers_and_following</b> 폴더가 있어야 해요)'+(got.bad?'<br>읽지 못한 파일: '+esc(got.bad.slice(0,3).join(', ')):''));got={};return}
 if(!a||!b){msg((a?'팔로워':'팔로잉')+' 목록은 읽었어요. <b>'+(a?'following.json':'followers_1.json')+'</b>도 올려 주세요. (같이 골라도 돼요)',true);return}
 if(!S.date)S.date=Math.floor(Date.now()/1000);
 cur.tab='nf';cur.seg='un';cur.lim=50;
 compute();snapshot();show();
}
/* ── 계산 ── */
function compute(){
 var fr=S.fr,fg=S.fg,nf=[],fan=[],mu=[];
 Object.keys(fg).forEach(function(u){if(u in fr)mu.push(u);else nf.push(u)});
 Object.keys(fr).forEach(function(u){if(!(u in fg))fan.push(u)});
 res={nf:nf,fan:fan,mu:mu,pd:Object.keys(S.pd).filter(function(u){return !(u in fg)}),nfr:Object.keys(fr).length,nfg:Object.keys(fg).length};
 res.rate=res.nfg?Math.round(mu.length/res.nfg*1000)/10:0;
}
function loadHist(){try{var h=JSON.parse(localStorage.getItem(KEY)||'[]');return Array.isArray(h)?h:[]}catch(e){return []}}
function saveHist(h){for(var i=0;i<MAXH;i++){try{localStorage.setItem(KEY,JSON.stringify(h));return true}catch(e){if(h.length<=1)break;h=h.slice(1)}}try{localStorage.removeItem(KEY)}catch(e){}return false}
function sameSnap(a,b){return a.fr.length===b.fr.length&&a.fg.length===b.fg.length&&Math.abs(a.d-b.d)<86400*2&&a.fr.slice(0,40).join()===b.fr.slice(0,40).join()}
function snapshot(){
 var me={d:S.date,fr:Object.keys(S.fr).sort(),fg:Object.keys(S.fg).sort()};
 hist=loadHist();prev=null;
 var dup=-1;hist.forEach(function(h,i){if(sameSnap(h,me))dup=i});
 var older=hist.filter(function(h,i){return i!==dup&&h.d<me.d-3600}).sort(function(x,y){return x.d-y.d});
 prev=older.length?older[older.length-1]:null;
 if(dup<0){hist.push(me);hist.sort(function(x,y){return x.d-y.d});if(hist.length>MAXH)hist=hist.slice(hist.length-MAXH);saveHist(hist)}
 diffCalc();
}
function diffCalc(){
 res.diff=null;if(!prev)return;
 var pf={},pg={};prev.fr.forEach(function(u){pf[u]=1});prev.fg.forEach(function(u){pg[u]=1});
 var un=[],gone=[],nw=[];
 prev.fr.forEach(function(u){if(u in S.fr)return;if(pg[u]&&!(u in S.fg))gone.push(u);else un.push(u)});
 Object.keys(S.fr).forEach(function(u){if(!pf[u])nw.push(u)});
 res.diff={un:un,nw:nw,gone:gone,d:prev.d,days:Math.max(0,Math.round((S.date-prev.d)/86400)),pfr:prev.fr.length};
}
/* ── 그리기 ── */
function setSteps(n){[].forEach.call($('igSteps').children,function(li){var k=+li.dataset.n;li.className=n===3?(k<3?'ok':'on'):(k<3?'on':'');li.querySelector('i').textContent=n===3&&k<3?'✓':k})}
function ring(p){var r=34,c=2*Math.PI*r,o=c*(1-Math.min(100,p)/100);
 return '<svg viewBox="0 0 84 84" role="img" aria-label="맞팔률 '+p+'%"><defs><linearGradient id="igRg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6E56D8"/><stop offset="1" stop-color="#1F9E95"/></linearGradient></defs><circle cx="42" cy="42" r="'+r+'" fill="none" stroke="#E4E0F8" stroke-width="9"/><circle cx="42" cy="42" r="'+r+'" fill="none" stroke="url(#igRg)" stroke-width="9" stroke-linecap="round" stroke-dasharray="'+c.toFixed(1)+'" stroke-dashoffset="'+o.toFixed(1)+'" transform="rotate(-90 42 42)"/><text x="42" y="47" text-anchor="middle" font-size="16" font-weight="600" fill="#1E2340">'+p+'%</text></svg><small>맞팔률</small>'}
var TABS=[['nf','맞팔 안 한 사람'],['fan','나만 팔로우받음'],['mu','맞팔'],['diff','지난번과 비교'],['pd','보낸 요청']];
var DESC={nf:'내가 팔로우하는데 <b>나를 팔로우하지 않는</b> 계정이에요. 연예인·브랜드 계정도 여기 들어가요.',fan:'나를 팔로우하지만 <b>내가 팔로우하지 않는</b> 계정(팬)이에요.',mu:'서로 팔로우하는 <b>맞팔</b> 계정이에요.',pd:'내가 팔로우 요청을 보냈지만 아직 <b>수락하지 않은 비공개 계정</b>이에요.'};
function show(){
 $('igStart').hidden=true;$('igRes').hidden=false;setSteps(3);
 $('igTitle').innerHTML='맞팔 결과'+(demo?'<span class="ig-demo">예시</span>':'')+'<small>'+(S.date?day(S.date)+' 파일 기준':'')+(res.diff?' · 지난번 '+day(res.diff.d)+'과 비교':'')+'</small>';
 $('igRing').innerHTML=ring(res.rate);
 var w='';if(res.diff){var d=res.diff;w='<div class="w">지난번('+day(d.d)+', '+d.days+'일 전)보다 <b>언팔 '+num(d.un.length)+'명</b> · 새 팔로워 '+num(d.nw.length)+'명'+(d.gone.length?' · 사라진 계정 '+num(d.gone.length):'')+'</div>'}
 else w='<div class="w">맞팔률 = 맞팔 ÷ 팔로잉. 다음에 새 파일을 올리면 그사이 <b>언팔한 사람</b>을 찾아 드려요.</div>';
 $('igNums').innerHTML='<div><small>팔로워</small><b>'+num(res.nfr)+'</b></div><div><small>팔로잉</small><b>'+num(res.nfg)+'</b></div><div><small>맞팔</small><b>'+num(res.mu.length)+'</b></div>'+w;
 if(cur.tab==='pd'&&!res.pd.length)cur.tab='nf';
 drawTabs();drawList();drawCard();
 try{R.scrollIntoView({behavior:'smooth',block:'start'})}catch(e){}
}
function cnt(t){return t==='diff'?(res.diff?res.diff.un.length:''):res[t].length}
function drawTabs(){
 $('igTabs').innerHTML=TABS.filter(function(t){return t[0]!=='pd'||res.pd.length}).map(function(t){var c=cnt(t[0]);return '<button type="button" role="tab" data-t="'+t[0]+'" aria-pressed="'+(cur.tab===t[0])+'">'+t[1]+(c!==''?'<em>'+num(c)+'</em>':'')+'</button>'}).join('');
 [].forEach.call($('igTabs').children,function(b){b.onclick=function(){cur.tab=b.dataset.t;cur.lim=50;drawTabs();drawList()}});
}
function tsOf(u,t){if(t==='fan'||t==='nw')return S.fr[u]||0;if(t==='pd')return S.pd[u]||0;return S.fg[u]||S.fr[u]||0}
function rows(){
 var t=cur.tab,a;
 if(t==='diff'){if(!res.diff)return null;a=res.diff[cur.seg].slice();t=cur.seg}else a=res[t].slice();
 var q=norm(cur.q);if(q)a=a.filter(function(u){return u.indexOf(q)>=0});
 var s=cur.sort;a.sort(function(x,y){if(s==='abc')return x.localeCompare(y);var d=tsOf(y,t)-tsOf(x,t);return (s==='old'?-d:d)||x.localeCompare(y)});
 return {t:t,a:a};
}
function av(u){var h=0;for(var i=0;i<u.length;i++)h=(h*31+u.charCodeAt(i))>>>0;var ch=u.replace(/[^a-z0-9]/g,'').charAt(0)||'#';return '<span class="ig-av" style="background:'+COLS[h%COLS.length]+'" aria-hidden="true">'+esc(ch)+'</span>'}
function meta(u,t){
 if(t==='nf')return S.fg[u]?'내가 팔로우 '+day(S.fg[u]):'내가 팔로우 중';
 if(t==='fan')return S.fr[u]?'나를 팔로우 '+day(S.fr[u]):'나를 팔로우 중';
 if(t==='mu')return '<span class="ig-tag t">맞팔</span>'+(S.fr[u]?'나를 팔로우 '+day(S.fr[u]):'')+(S.fg[u]?' · 내가 '+day(S.fg[u]):'');
 if(t==='pd')return '<span class="ig-tag p">요청 대기</span>'+(S.pd[u]?day(S.pd[u])+' 보냄':'');
 if(t==='un')return '<span class="ig-tag c">언팔</span>'+(u in S.fg?'나는 아직 팔로우 중':'지난번엔 나를 팔로우');
 if(t==='nw')return '<span class="ig-tag t">새 팔로워</span>'+(S.fr[u]?day(S.fr[u]):'')+(u in S.fg?' · 맞팔':'');
 if(t==='gone')return '<span class="ig-tag s">사라짐</span>계정 삭제·비활성화·차단·이름 변경일 수 있어요';
 return '';
}
function drawSeg(){
 var g=$('igSeg'),d=res.diff;g.hidden=!(cur.tab==='diff'&&d);if(g.hidden)return;
 var it=[['un','그사이 언팔',d.un.length],['nw','새 팔로워',d.nw.length],['gone','사라진 계정',d.gone.length]];
 g.innerHTML=it.map(function(x){return '<button type="button" data-s="'+x[0]+'" aria-pressed="'+(cur.seg===x[0])+'">'+x[1]+' '+num(x[2])+'</button>'}).join('');
 [].forEach.call(g.children,function(b){b.onclick=function(){cur.seg=b.dataset.s;cur.lim=50;drawList()}});
}
function trend(){
 var el=$('igTrend');
 var pts=(demo?hist:loadHist()).slice(-MAXH);if(cur.tab!=='diff'||pts.length<2){el.innerHTML='';return}
 var W=340,H=96,L=10,Rr=10,T=18,B=20,vs=pts.map(function(p){return p.fr.length}),mx=Math.max.apply(null,vs),mn=Math.min.apply(null,vs),pd_=(mx-mn)*.25||Math.max(1,mx*.05);
 var X=function(i){return L+(pts.length===1?0:i*(W-L-Rr)/(pts.length-1))},Y=function(v){return T+(1-(v-(mn-pd_))/((mx+pd_)-(mn-pd_)))*(H-T-B)};
 var s='<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="저장된 팔로워 수 변화"><polyline points="'+pts.map(function(p,i){return X(i).toFixed(1)+','+Y(p.fr.length).toFixed(1)}).join(' ')+'" fill="none" stroke="#6E56D8" stroke-width="2" stroke-linejoin="round"/>';
 pts.forEach(function(p,i){var x=X(i),y=Y(p.fr.length);s+='<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="3.2" fill="#fff" stroke="#6E56D8" stroke-width="1.8"/><text x="'+x.toFixed(1)+'" y="'+(y-7).toFixed(1)+'" text-anchor="'+(i===0?'start':i===pts.length-1?'end':'middle')+'" font-size="10" fill="#1E2340">'+num(p.fr.length)+'</text><text x="'+x.toFixed(1)+'" y="'+(H-5)+'" text-anchor="'+(i===0?'start':i===pts.length-1?'end':'middle')+'" font-size="9.5" fill="#596081">'+day(p.d).slice(2)+'</text>'});
 el.innerHTML='<div class="ig-trend"><p>올린 파일별 팔로워 수 (이 기기에 저장된 최근 '+pts.length+'번)</p>'+s+'</svg></div>';
}
function drawList(){
 var t=cur.tab;$('igDesc').innerHTML=t==='diff'?(res.diff?'지난번 파일('+day(res.diff.d)+')과 이번 파일을 비교했어요. <b>사라진 계정</b>은 맞팔이었다가 두 목록에서 모두 빠진 계정이라 계정 삭제·비활성화·차단·이름 변경 중 무엇인지는 알 수 없어요.':''):DESC[t];
 drawSeg();trend();
 var r=rows(),L=$('igList');
 if(!r){L.innerHTML='<div class="ig-empty"><b>처음 올린 파일이에요.</b><br>이번 결과(아이디 목록·날짜)를 이 기기에 저장해 두었어요.<br>다음에 새로 받은 파일을 올리면 그사이 <b>언팔한 사람</b>·<b>새 팔로워</b>·<b>사라진 계정</b>이 여기 나와요.<br><small>한 달에 한 번 정도 받아 올리면 좋아요.</small></div>';return}
 if(!r.a.length){L.innerHTML='<div class="ig-empty">'+(cur.q?'검색한 아이디가 없어요.':t==='diff'&&cur.seg==='un'?'그사이 언팔한 사람이 없어요. 🎉':'해당하는 계정이 없어요.')+'</div>';return}
 var h=r.a.slice(0,cur.lim).map(function(u){var href='https://www.instagram.com/'+encodeURIComponent(u)+'/';
  return '<div class="ig-it">'+av(u)+'<div class="l"><a class="u" href="'+href+'" target="_blank" rel="noopener nofollow">@'+esc(u)+'</a><div class="m">'+meta(u,r.t)+'</div></div><a class="ig-go" href="'+href+'" target="_blank" rel="noopener nofollow">프로필</a></div>'}).join('');
 if(r.a.length>cur.lim)h+='<div style="padding:4px 0 10px"><button type="button" class="ig-sbtn ig-more" id="igMore">더 보기 ('+num(r.a.length-cur.lim)+'명)</button></div>';
 L.innerHTML=h;var m=$('igMore');if(m)m.onclick=function(){cur.lim+=200;drawList()};
}
function curIds(){var r=rows();return r?r.a:[]}
function toast(b,t){var o=b.textContent;b.textContent=t;setTimeout(function(){b.textContent=o},1400)}
function copyText(t,b,ok){var f=function(){var ta=document.createElement('textarea');ta.value=t;ta.style.position='fixed';ta.style.opacity='0';document.body.appendChild(ta);ta.select();try{document.execCommand('copy');toast(b,ok)}catch(e){toast(b,'복사 실패')}ta.remove()};
 if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(function(){toast(b,ok)},f);else f()}
function dl(blob,name){var a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},2000)}
/* ── 공유 카드 (아이디 없이 숫자만) ── */
function rr(c,x,y,w,h,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath()}
function drawCard(){
 if(!res)return;var W=1080,H=ratio==='story'?1920:1080,cv=document.createElement('canvas');cv.width=W;cv.height=H;var c=cv.getContext('2d');
 var F='"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif';
 var g=c.createLinearGradient(0,0,W,H);g.addColorStop(0,'#5B46C9');g.addColorStop(.55,'#4E66D6');g.addColorStop(1,'#1F8F96');c.fillStyle=g;c.fillRect(0,0,W,H);
 c.globalAlpha=.10;c.fillStyle='#fff';c.beginPath();c.arc(W*.88,H*.12,260,0,7);c.fill();c.beginPath();c.arc(W*.08,H*.9,220,0,7);c.fill();c.globalAlpha=1;
 var st=ratio==='story',cx=W/2,y0=st?340:110;
 /* 작은 인스타 포인트 */
 var ig=c.createLinearGradient(cx-150,y0-40,cx-110,y0);ig.addColorStop(0,'#DD2A7B');ig.addColorStop(.6,'#8134AF');ig.addColorStop(1,'#515BD4');
 c.font='500 44px '+F;var lab='인스타 맞팔 리포트',lw=c.measureText(lab).width,bx=cx-(lw+80)/2;
 c.fillStyle='rgba(255,255,255,.16)';rr(c,bx-20,y0-58,lw+120,84,42);c.fill();
 c.fillStyle=ig;rr(c,bx,y0-44,56,56,16);c.fill();c.strokeStyle='#fff';c.lineWidth=5;c.beginPath();c.arc(bx+28,y0-16,12,0,7);c.stroke();
 c.fillStyle='#fff';c.textAlign='left';c.textBaseline='middle';c.fillText(lab,bx+76,y0-16);
 c.textAlign='center';c.font='400 36px '+F;c.fillStyle='rgba(255,255,255,.82)';c.fillText((S.date?day(S.date):'')+' 기준',cx,y0+64);
 /* 링 */
 var ry=st?y0+470:y0+330,rad=st?250:190,p=Math.min(100,res.rate)/100;
 c.lineWidth=st?46:36;c.strokeStyle='rgba(255,255,255,.22)';c.beginPath();c.arc(cx,ry,rad,0,Math.PI*2);c.stroke();
 var rg=c.createLinearGradient(cx-rad,ry-rad,cx+rad,ry+rad);rg.addColorStop(0,'#FFFFFF');rg.addColorStop(1,'#A6F0E6');
 c.strokeStyle=rg;c.lineCap='round';c.beginPath();c.arc(cx,ry,rad,-Math.PI/2,-Math.PI/2+Math.PI*2*Math.max(.005,p));c.stroke();c.lineCap='butt';
 c.fillStyle='#fff';c.font='600 '+(st?140:120)+'px '+F;c.fillText(res.rate+'%',cx,ry-6);
 c.font='400 '+(st?44:38)+'px '+F;c.fillStyle='rgba(255,255,255,.88)';c.fillText('맞팔률',cx,ry+(st?100:82));
 /* 숫자 3칸 */
 var by=st?ry+rad+130:ry+rad+70,bw=st?290:296,bh=st?200:170,gap=st?30:24,sx=cx-(bw*3+gap*2)/2;
 [['팔로워',res.nfr],['팔로잉',res.nfg],['맞팔',res.mu.length]].forEach(function(x,i){var X=sx+i*(bw+gap);c.fillStyle='rgba(255,255,255,.14)';rr(c,X,by,bw,bh,36);c.fill();
  c.fillStyle='rgba(255,255,255,.85)';c.font='400 '+(st?38:34)+'px '+F;c.fillText(x[0],X+bw/2,by+(st?62:52));
  var s=num(x[1]);c.fillStyle='#fff';var fs=st?76:66;c.font='600 '+fs+'px '+F;while(c.measureText(s).width>bw-30&&fs>36){fs-=4;c.font='600 '+fs+'px '+F}c.fillText(s,X+bw/2,by+(st?135:115))});
 /* 언팔 줄 */
 var ly=by+bh+(st?110:68);
 if(res.diff){var t='이번에 언팔 '+num(res.diff.un.length)+'명 · 새 팔로워 '+num(res.diff.nw.length)+'명';c.font='500 '+(st?46:40)+'px '+F;var tw=c.measureText(t).width;c.fillStyle='rgba(255,255,255,.95)';rr(c,cx-tw/2-44,ly-46,tw+88,92,46);c.fill();c.fillStyle='#4B36A8';c.fillText(t,cx,ly)}
 else{c.font='400 '+(st?40:36)+'px '+F;c.fillStyle='rgba(255,255,255,.9)';c.fillText('맞팔 안 한 사람 '+num(res.nf.length)+'명 · 나만 팔로우받음 '+num(res.fan.length)+'명',cx,ly)}
 c.font='400 '+(st?34:30)+'px '+F;c.fillStyle='rgba(255,255,255,.7)';c.fillText('honglife.co.kr · 인스타 맞팔 확인',cx,H-(st?170:56));
 cv.toBlob(function(b){if(!b)return;var img=$('igCardImg');if(img._u)URL.revokeObjectURL(img._u);img._u=URL.createObjectURL(b);img.src=img._u;img.width=W;img.height=H;img._b=b});
}
/* ── 예시 (저장 안 함) ── */
function rnd(s){return function(){s=(s*1103515245+12345)&0x7fffffff;return s/0x7fffffff}}
function sample(){
 var r=rnd(7),A='minji,seoyeon,jiwoo,hayoon,doyun,siwoo,juwon,yuna,eunwoo,haeun,coffee,daily,travel,photo,studio,cafe,film,run,book,cook'.split(','),B='_kim,.lee,_park,.choi,_jung,.han,_seoul,.busan,_diary,.log,_official,_99,.zip,_x'.split(',');
 var ids=[];while(ids.length<520){var u=A[Math.floor(r()*A.length)]+B[Math.floor(r()*B.length)]+(r()<.6?Math.floor(r()*99):'');if(ids.indexOf(u)<0)ids.push(u)}
 S=blank();got={};var now=Math.floor(Date.now()/1000),t=function(){return now-Math.floor(r()*86400*1500)-86400*40};
 ids.slice(0,300).forEach(function(u){S.fr[u]=t()});ids.slice(60,410).forEach(function(u){S.fg[u]=t()});ids.slice(410,416).forEach(function(u){S.pd[u]=t()});
 ids.slice(470,480).forEach(function(u){S.fr[u]=now-86400*Math.floor(r()*30)});
 S.date=now;demo=true;compute();
 var pfr=Object.keys(S.fr).filter(function(u){return ids.indexOf(u)<470}).concat(ids.slice(300,308)).concat(ids.slice(480,483)),pfg=Object.keys(S.fg).concat(ids.slice(480,483));
 prev={d:now-86400*31,fr:pfr,fg:pfg};hist=[{d:now-86400*92,fr:pfr.slice(0,288),fg:[]},{d:now-86400*61,fr:pfr.slice(0,301),fg:[]},prev,{d:now,fr:Object.keys(S.fr),fg:[]}];
 diffCalc();cur.tab='nf';show();
}
/* ── 이벤트 ── */
var fi=$('igFile');fi.onchange=function(){handle(fi.files);fi.value=''};
var dz=$('igDrop');['dragenter','dragover'].forEach(function(e){dz.addEventListener(e,function(ev){ev.preventDefault();dz.classList.add('over')})});
['dragleave','drop'].forEach(function(e){dz.addEventListener(e,function(ev){ev.preventDefault();dz.classList.remove('over')})});
dz.addEventListener('drop',function(ev){if(ev.dataTransfer&&ev.dataTransfer.files)handle(ev.dataTransfer.files)});
$('igSample').onclick=sample;
$('igCopyUrl').onclick=function(){copyText(location.origin+location.pathname,this,'주소 복사됨')};
$('igAgain').onclick=function(){S=blank();got={};res=null;prev=null;demo=false;cur.q='';$('igQ').value='';$('igRes').hidden=true;$('igStart').hidden=false;haveBox();msg('');setSteps(1);try{$('igDrop').scrollIntoView({block:'center'})}catch(e){}};
$('igQ').oninput=function(){cur.q=this.value;cur.lim=50;drawList()};
$('igSort').onchange=function(){cur.sort=this.value;drawList()};
$('igCopy').onclick=function(){var a=curIds();if(!a.length)return;copyText(a.map(function(u){return '@'+u}).join('\n'),this,a.length+'명 복사됨')};
$('igCsv').onclick=function(){var r=rows();if(!r||!r.a.length)return;var csv='\ufeff아이디,프로필 링크,날짜\n'+r.a.map(function(u){return u+',https://www.instagram.com/'+u+'/,'+day(tsOf(u,r.t))}).join('\n');dl(new Blob([csv],{type:'text/csv'}),'insta_'+(r.t)+'_'+day(S.date).replace(/\./g,'')+'.csv')};
[].forEach.call($('igRatio').children,function(b){b.onclick=function(){ratio=b.dataset.r;[].forEach.call($('igRatio').children,function(x){x.setAttribute('aria-pressed',x===b)});drawCard()}});
$('igSave').onclick=function(){var b=$('igCardImg')._b;if(b)dl(b,'insta_mutual_'+(ratio==='story'?'story':'square')+'.png')};
$('igForget').onclick=function(){try{localStorage.removeItem(KEY)}catch(e){}toast(this,'지웠어요')};
if(/Instagram/i.test(navigator.userAgent))$('igApp').hidden=false;
})();"""


def body_rel():
    items = [
        ('/life/kakao-chat-analysis.html', '카톡 대화 분석기', '단톡방 통계·수다왕, 내 기기 안에서만'),
        ('/design/sns-profile.html', 'SNS 프로필 사진 만들기', '인스타·카톡 프로필 이미지'),
        ('/design/youtube-thumbnail.html', '유튜브 썸네일 만들기', '쇼츠·릴스 표지 디자인'),
    ]
    li = ''.join('<li><a href="%s"><b>%s</b><span>%s</span></a></li>' % (u, t, d) for u, t, d in items)
    return '<section class="card rel"><h2>관련 생활 도구</h2><ul>' + li + '</ul></section>'


NAME = '인스타 맞팔 확인 – 언팔한 사람·맞팔 안 한 사람 찾기'
P = dict(
    slug='insta-follow', url='/life/insta-follow.html', sec=('생활·행정', '/life/'),
    crumb3=' › 인스타 맞팔 확인', nosafe=True, warn='',
    name=NAME,
    desc='인스타 맞팔 안 한 사람, 나를 언팔한 사람을 비밀번호 없이 확인하세요. 인스타 ‘내 정보 내보내기’ 파일만 올리면 맞팔·팬·맞팔률, 지난번과 비교한 언팔·새 팔로워까지. 파일은 서버로 안 보내요. 무료.',
    h1='인스타 <b>맞팔 확인</b>',
    lead='인스타에서 받은 팔로워 파일을 올리면 맞팔 안 한 사람, 나만 팔로우받는 사람, 그사이 언팔한 사람이 바로 나와요. 비밀번호·로그인·앱 설치 없이, 인스타 앱 안 브라우저에서도 돼요.',
    tool=(IG_HTML, '<script>' + IG_JS + '</script>'),
    body=[
        ('인스타 맞팔 확인 방법 (3단계)',
         '<ol><li><b>파일 받기</b> — 인스타 앱 <b>계정 센터 → 내 정보 및 권한 → 내 정보 내보내기</b>에서 ‘팔로워 및 팔로잉’만 골라 <b>기기로 내보내기</b>해요. 기간은 <b>전체 기간</b>, 형식은 <b>JSON</b>을 추천해요.</li>'
         '<li><b>올리기</b> — 인스타가 만들어 준 ZIP 파일을 위의 <b>파일 올리기</b>로 그대로 골라요. 압축을 풀었다면 <code>followers_1.json</code>과 <code>following.json</code> 두 개를 같이 고르면 돼요.</li>'
         '<li><b>확인</b> — 팔로워·팔로잉·맞팔 수와 맞팔률이 나오고, 탭을 눌러 <b>맞팔 안 한 사람</b>·<b>나만 팔로우받는 사람</b>·<b>맞팔</b> 명단을 볼 수 있어요. 아이디를 누르면 인스타 프로필이 새 탭으로 열려요.</li></ol>'),
        ('인스타 언팔 확인 — 누가 나를 언팔했는지 보는 법',
         '<p>인스타그램은 누가 나를 언팔했는지 알려 주지 않아요. 대신 <b>두 시점의 팔로워 목록을 비교</b>하면 알 수 있어요. 이 도구는 파일을 올릴 때마다 아이디 목록과 날짜를 <b>이 기기(브라우저)에만</b> 저장해 두고, 다음에 새로 받은 파일을 올리면 <b>지난번과 비교</b> 탭에 이렇게 나눠 보여 줘요.</p>'
         '<ul><li><b>그사이 언팔</b> — 지난번엔 나를 팔로우했는데 이번엔 없는 계정</li><li><b>새로 팔로우</b> — 이번에 새로 생긴 팔로워</li><li><b>목록에서 사라진 계정</b> — 맞팔이었다가 팔로워·팔로잉 두 목록에서 모두 빠진 계정. 계정 삭제·비활성화, 나를 차단, 아이디 변경일 수 있어요.</li></ul>'
         '<p>한 달에 한 번쯤 파일을 받아 올리면 팔로워 수 변화 그래프도 함께 쌓여요. 같은 휴대폰·같은 브라우저에서 올려야 지난번 기록이 이어져요.</p>'),
        ('인스타 내 정보 다운로드 — 팔로워 파일 받는 법 (휴대폰·PC)',
         '<p><b>휴대폰 앱</b>: 내 프로필 → 오른쪽 위 ☰ → <b>계정 센터</b> → <b>내 정보 및 권한</b> → <b>내 정보 내보내기</b> → <b>내보내기 만들기</b> → 계정 선택 → <b>기기로 내보내기</b> → 정보 맞춤 설정에서 <b>팔로워 및 팔로잉</b>만 선택 → 기간 <b>전체 기간</b> · 형식 <b>JSON</b> → <b>내보내기 시작</b>.</p>'
         '<p><b>PC</b>: instagram.com 왼쪽 아래 <b>더 보기 → 설정 → 계정 센터</b>로 들어가 같은 순서로 하면 돼요. 예전에는 ‘내 정보 다운로드’라는 이름이었어요.</p>'
         '<p>파일이 준비되면 알림과 메일이 오고, 같은 화면의 <b>사용 가능한 다운로드</b>에서 받을 수 있어요. 팔로워·팔로잉만 고르면 보통 몇 분~몇 시간이면 되고, 다운로드 링크는 <b>4일</b> 동안만 유지돼요. 팔로워가 아주 많으면 <code>followers_1.json</code>, <code>followers_2.json</code>처럼 여러 개로 나뉘는데, ZIP을 그대로 올리면 모두 합쳐서 읽어요.</p>'),
        ('비밀번호 없이 확인하는 이유 — 언팔 앱이 위험한 까닭',
         '<p>‘인스타 아이디·비밀번호를 넣으면 언팔한 사람을 알려 준다’는 앱이나 사이트는 계정을 남에게 맡기는 것이라 <b>해킹·스팸 게시·계정 정지</b> 위험이 있어요. 인스타그램도 다른 앱에 비밀번호를 주지 말라고 안내해요.</p>'
         '<p>이 도구는 인스타그램이 <b>공식으로 내보내 준 파일</b>만 읽고, 그 파일도 서버로 보내지 않고 휴대폰·PC 브라우저 안에서만 처리해요. 인스타 계정에 접속하지 않으니 상대방에게 알림이 가지도 않아요.</p>'),
        ('인스타 차단 확인은 왜 안 되나요? (정직한 답)',
         '<p>누가 나를 <b>차단했는지</b>는 인스타그램이 어디에도 알려 주지 않고, 내 정보 파일에도 들어 있지 않아요. 내 파일의 <code>blocked_profiles</code>는 <b>내가 차단한</b> 계정이에요. 그래서 이 도구도, 다른 어떤 도구도 ‘차단’을 확실히 알려 줄 수는 없어요.</p>'
         '<p>‘목록에서 사라진 계정’은 차단일 수도 있지만 계정 삭제·잠시 비활성화·아이디 변경일 수도 있어요. 아이디를 눌러 프로필이 ‘페이지를 사용할 수 없음’으로 나오면 계정이 없어졌거나 차단됐을 가능성이 있다는 정도로만 참고하세요. 아이디를 바꾼 사람은 새 아이디로 ‘새로 팔로우’에 다시 나타나기도 해요.</p>'),
        ('비공개 계정·팔로우 요청은 어떻게 나오나요',
         '<p>내 계정이 비공개여도 내보내기 파일은 똑같이 받을 수 있어서 문제없이 확인돼요. 내가 비공개 계정에 팔로우 요청을 보냈지만 아직 수락되지 않았다면 그 계정은 팔로잉에 들어가지 않고, 파일에 <code>pending_follow_requests</code>가 있으면 <b>보낸 요청</b> 탭에 따로 보여 줘요.</p>'),
        ('맞팔률이란? 계산 방법',
         '<p>이 도구의 <b>맞팔률 = 맞팔 수 ÷ 팔로잉 수</b>예요. 내가 팔로우한 사람 중 몇 %가 나를 다시 팔로우하는지 보여 줘요. 연예인·브랜드·뉴스 계정을 많이 팔로우하면 맞팔률이 낮게 나오는 게 자연스러워요. 맞팔 안 한 사람 목록을 <b>오래된 순</b>으로 정렬하면 오래전에 팔로우했는데 아직 맞팔이 없는 계정부터 볼 수 있어요.</p>'),
        ('숫자가 인스타 프로필과 조금 다를 때',
         '<p>파일은 <b>내보내기를 시작한 순간</b>의 목록이라 그 뒤 변화는 들어 있지 않아요. 또 비활성화된 계정은 파일에서 빠지지만 프로필 숫자에는 한동안 남아 있을 수 있어서 몇 명 차이가 날 수 있어요. 기간을 ‘지난 1년’ 등으로 골랐다면 그 전에 팔로우한 사람이 빠지니 <b>전체 기간</b>으로 다시 받아 주세요.</p>'),
        ('HTML로 받았거나 파일이 여러 개일 때',
         '<p>형식을 <b>HTML</b>로 받았어도 <code>followers_1.html</code>·<code>following.html</code>을 읽을 수 있어요. ZIP이 여러 개로 나뉘어 왔다면 모두 한 번에 고르면 합쳐서 계산해요. 최근 인스타 파일은 팔로잉 목록의 아이디가 <code>title</code> 칸에 들어 있는 새 형식인데, 이것도 자동으로 처리해요.</p>'),
        ('인스타 앱 안에서 열었을 때',
         '<p>인스타 프로필 링크·스토리 링크·DM으로 이 페이지를 열면 인스타 앱 안 브라우저에서 바로 쓸 수 있어요. <b>파일 올리기</b>를 누르고 아이폰은 ‘파일’ 앱의 다운로드 폴더, 안드로이드는 ‘내 파일 → 다운로드’에서 ZIP을 고르면 돼요. 파일이 안 보이거나 저장이 안 되면 오른쪽 위 메뉴에서 <b>외부 브라우저로 열기</b>를 눌러 주세요.</p>'
         '<p class="note">홍라이프 도구는 인스타그램·Meta와 관련 없는 독립 도구예요. Instagram은 Meta Platforms, Inc.의 상표예요.</p>'),
    ],
    faq=[('인스타 언팔한 사람 확인할 수 있나요?', '네. 인스타 ‘내 정보 내보내기’ 파일을 지금 한 번, 나중에 한 번 올리면 그사이 나를 언팔한 사람을 보여 줘요. 첫 파일은 이 기기에 저장해 두고 다음 파일과 비교해요.'),
         ('비밀번호나 로그인이 필요한가요?', '아니요. 인스타 계정에 접속하지 않고, 인스타그램이 공식으로 내보내 준 파일만 읽어요. 비밀번호를 요구하는 언팔 앱은 쓰지 않는 게 안전해요.'),
         ('올린 파일이 서버로 전송되나요?', '아니요. 파일은 휴대폰·PC 브라우저 안에서만 읽고 어디로도 보내지 않아요. 비교용 아이디 목록만 이 기기에 저장되고, ‘저장 지우기’로 언제든 지울 수 있어요.'),
         ('누가 나를 차단했는지도 알 수 있나요?', '확실히는 알 수 없어요. 인스타그램은 차단 정보를 파일에도 넣지 않아요. 맞팔이었다가 두 목록에서 모두 사라진 계정을 ‘사라진 계정’으로 보여 주지만, 계정 삭제·비활성화·아이디 변경일 수도 있어요.'),
         ('상대방에게 알림이 가나요?', '아니요. 인스타 계정에 접속하지 않고 내 파일만 읽어서 누구에게도 알림이 가지 않아요.'),
         ('인스타 내 정보 파일은 얼마나 걸려서 오나요?', '팔로워 및 팔로잉만 고르면 보통 몇 분~몇 시간이에요. 길면 며칠 걸릴 수 있고, 준비되면 알림과 메일이 와요. 다운로드는 4일 동안만 할 수 있어요.'),
         ('JSON과 HTML 중 뭘 골라야 하나요?', 'JSON을 추천하지만 HTML로 받아도 읽을 수 있어요.'),
         ('압축을 풀어야 하나요?', '아니요. 받은 ZIP을 그대로 올리면 돼요. 이미 풀었다면 connections/followers_and_following 폴더의 followers_1.json과 following.json을 같이 고르세요.'),
         ('팔로워 수가 프로필 숫자와 달라요.', '파일은 내보내기 시작 시점 기준이고, 비활성화된 계정은 파일에서 빠져서 몇 명 차이가 날 수 있어요. 기간을 전체 기간으로 받았는지도 확인하세요.'),
         ('비공개 계정도 되나요?', '네. 내 계정이 비공개여도 파일을 받을 수 있어요. 아직 수락되지 않은 팔로우 요청은 ‘보낸 요청’ 탭에 따로 나와요.')],
    rel=body_rel(),
    src='<li><a href="https://help.instagram.com/181231772500920" rel="noopener" target="_blank">Instagram 고객 센터 — 내 정보 사본 다운로드</a></li>'
        '<li><a href="https://accountscenter.instagram.com/info_and_permissions/" rel="noopener" target="_blank">Meta 계정 센터 — 내 정보 및 권한</a></li>',
)


def build():
    url = G.page(P)
    dst = os.path.join(G.ROOT, 'overlay', url.lstrip('/'))
    s = open(dst, encoding='utf-8').read()
    # 한글(HWP) 틀에서 온 무거운 문서 엔진 스크립트는 이 페이지에 필요 없어 뺀다 (인스타 앱 안 브라우저에서 가볍게)
    s = re.sub(r'<script src="/assets/js/(hlpdf|hlocr|hlhwp|hlhwpkit)\.js[^"]*"></script>\n?', '', s)
    open(dst, 'w', encoding='utf-8').write(s)
    return url


if __name__ == '__main__':
    print('wrote', build())
