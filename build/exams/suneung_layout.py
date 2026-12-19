"""수능·모의평가 기출 페이지 틀 — 공무원 기출(2단계 목록·3단계 회차)과 같은 구성으로 (2026-12-19)
gen_exams.py 가 불러 쓴다. 색: 블루바이올렛 저채도, 버튼 작게, 글자 굵기 700 이하."""

# 버튼 공통색 (저채도)
BTN_BG, BTN_FG, BTN_BD = '#ECEDF4', '#3E4260', '#D6D8E5'

PDFI = ('<svg class="sn-pi" width="18" height="22" viewBox="0 0 18 22" aria-hidden="true"><path d="M2 1h9l5 5v15H2z" fill="#fff" stroke="#3E4260" stroke-width="1.3"/>'
        '<rect x=".5" y="11" width="13" height="7" rx="1.5" fill="%s"/><text x="7" y="16.6" font-size="5.2" font-family="sans-serif" font-weight="700" fill="#fff" text-anchor="middle">%s</text></svg>')
DLI = ('<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#5E6286" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>')


def file_icon(ext):
    return PDFI % (('#7A6FB0', 'ZIP') if ext == 'zip' else ('#B4234A', 'PDF'))


# 3단계(학년도) 페이지: 시험마다 카드 + 파일 목록
YEAR_CSS = ('<style id="sn-css">'
            'main header.top h1{font-weight:700}main header.top h1 b{font-weight:700;color:#4A4FB8}'
            '.sn-ex h2{margin:0 0 4px;font-size:19px;font-weight:700;color:#1B1E3A;line-height:1.35}.sn-ex h2 span{font-size:14px;font-weight:500;color:#4D5480}'
            '.sn-ex .sn-note{margin:0 0 4px;font-size:13.5px;color:#4D5480;line-height:1.6}'
            '.sn-box{margin:10px 0 0;padding:2px 14px;border-radius:16px;background:#fff;border:1px solid #E1E3F2}'
            '.sn-f{padding:12px 0;border-bottom:1px dashed #D3D6EC}.sn-f:last-child{border-bottom:0}'
            '.sn-fl{display:flex;align-items:center;gap:8px;min-width:0}.sn-pi{flex:none}'
            '.sn-fl a.sn-n{flex:1;min-width:0;font-weight:700;font-size:15px;line-height:1.35;text-decoration:none;color:#2B2E6A;overflow-wrap:anywhere}'
            '.sn-fl a.sn-dl{flex:none;display:flex;align-items:center;justify-content:center;width:28px;height:28px;border-radius:8px}.sn-fl a.sn-dl:hover{background:#F1F2F7}'
            'html body .sn-fl a.omr-solve{flex:none;display:inline-flex;align-items:center;height:28px;min-height:28px;padding:0 11px;margin:0;border-radius:14px;'
            'background:' + BTN_BG + ';color:' + BTN_FG + ';border:1px solid ' + BTN_BD + ';font-size:12px;font-weight:700;line-height:1;white-space:nowrap;text-decoration:none;box-shadow:none;cursor:pointer;width:auto}'
            'html body .sn-fl a.omr-solve:hover{background:#E1E3EE}'
            '.sn-m{margin:3px 0 0 26px;font-size:12px;color:#4D5480}'
            '.sn-l{display:flex;flex-wrap:wrap;gap:5px;margin:7px 0 0 26px}'
            '.sn-l a{display:inline-flex;align-items:center;height:26px;padding:0 9px;border-radius:7px;background:' + BTN_BG + ';color:' + BTN_FG + ';border:1px solid ' + BTN_BD + ';'
            'font-size:12px;font-weight:600;text-decoration:none;white-space:nowrap}.sn-l a:hover{background:#E1E3EE}'
            '.sn-l a.a{background:#EEEDF7;color:#4A4380}.sn-l a.l{background:#F3F4F8;color:#4D5480}'
            '.sn-src{margin:8px 2px 0;font-size:12.5px;color:#4D5480;line-height:1.6}.sn-src a{color:#4A4FB8}'
            '.sn-anc{display:block;position:relative;top:-70px;visibility:hidden}'
            '.sn-jump{display:flex;gap:6px;flex-wrap:wrap;margin:12px 0 0}.sn-jump a{display:inline-flex;align-items:center;height:30px;padding:0 12px;border-radius:15px;'
            'background:#fff;border:1px solid ' + BTN_BD + ';color:' + BTN_FG + ';font-size:13px;font-weight:600;text-decoration:none}.sn-jump a:hover{background:' + BTN_BG + '}'
            '.sn-sum{font-size:14.5px;line-height:1.7;color:#2B2E4A}.sn-sum b{font-weight:700}.sn-sum a{color:#4A4FB8}'
            '@media(max-width:560px){.sn-box{padding:2px 10px}.sn-ex h2{font-size:17px}.sn-ex h2 span{display:block;font-size:13px}.sn-m,.sn-l{margin-left:0}}'
            '</style>')


# 2단계(허브) 목록: 시험별·과목별·연도별 탭 + 칩 + 30줄씩
LIST_CSS = ('<style id="sn-list-css">'
            'main header.top h1{font-weight:700}main header.top h1 b{font-weight:700;color:#4A4FB8}'
            '#tool [hidden]{display:none!important}'
            '.gl-hd{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin:0 0 8px}.gl-hd b{font-size:20px;font-weight:700;color:#1B1E3A}.gl-hd span{font-size:13.5px;color:#4D5480}'
            '.gl-tabs{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin:6px 0}.gl-tabs button{min-height:32px;padding:0 12px;border:1px solid ' + BTN_BD + ';border-radius:8px;background:#fff;font:inherit;font-size:13.5px;color:#2B2E4A;cursor:pointer}'
            '.gl-tabs button.on{background:#5E6286;color:#fff;border-color:#5E6286}.gl-tabs .gl-st{margin-left:auto;font-size:13px;color:#4D5480}'
            '.gl-chips{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;padding:4px 0 8px}.gl-chips::-webkit-scrollbar{display:none}'
            '.gl-chips button{flex:none;min-height:30px;padding:0 12px;border-radius:15px;border:1px solid ' + BTN_BD + ';background:#fff;font:inherit;font-size:13px;color:#3E4260;cursor:pointer;white-space:nowrap}'
            '.gl-chips button.on{background:' + BTN_BG + ';border-color:#A3A6C0;color:#2F3352;font-weight:700}'
            '@media(min-width:700px){.gl-chips{flex-wrap:wrap}}'
            'a.gl-i{display:flex;gap:12px;align-items:center;padding:11px 2px;border-bottom:1px solid #ECEEF8;text-decoration:none;color:#1B1E3A}a.gl-i:hover b{color:#4A4FB8}'
            '.gl-i i{flex:none;width:42px;height:42px;border-radius:10px;color:#fff;font-style:normal;font-weight:700;font-size:12.5px;display:flex;align-items:center;justify-content:center}'
            '.gl-i span{min-width:0;font-size:14.5px;line-height:1.4}.gl-i b{font-weight:600;overflow-wrap:anywhere}.gl-i em{font-style:normal;font-size:12px;font-weight:700;color:#4E53A0;white-space:nowrap}'
            '.gl-i small{display:block;font-size:12px;color:#4D5480}'
            '.gl-pg{display:flex;gap:4px;justify-content:center;flex-wrap:wrap;margin:14px 0 4px}.gl-pg:empty{display:none}'
            '.gl-pg button{min-width:34px;height:34px;border:1px solid ' + BTN_BD + ';border-radius:8px;background:#fff;font:inherit;font-size:14px;cursor:pointer;color:#2B2E4A}.gl-pg button.on{background:#5E6286;color:#fff;border-color:#5E6286}'
            '.gl-none{padding:14px 2px;font-size:14px;color:#4D5480}'
            '#tool .note{font-size:13px;color:#4D5480;line-height:1.6;margin:10px 0 0}'
            '.sn-sum{font-size:14.5px;line-height:1.7;color:#2B2E4A}.sn-sum b{font-weight:700}.sn-sum a{color:#4A4FB8}'
            '</style>')

LIST_JS = r'''<script>(function(){var T=document.getElementById("tool");if(!T)return;var PER=30,pg=1,F={e:"",s:"",y:""},M="e";
var it=[].slice.call(T.querySelectorAll("a.gl-i")),P=T.querySelector(".gl-pg"),N=T.querySelector(".gl-none"),ST=T.querySelector(".gl-st");
var NM={e:{su:"수능",m9:"9월 모평",m6:"6월 모평"}};
function draw(){var R=it.filter(function(a){return(!F.e||a.dataset.e===F.e)&&(!F.s||a.dataset.s===F.s)&&(!F.y||a.dataset.y===F.y)}),n=Math.max(1,Math.ceil(R.length/PER));if(pg>n)pg=n;
 it.forEach(function(a){a.hidden=true});R.slice((pg-1)*PER,pg*PER).forEach(function(a){a.hidden=false});N.hidden=R.length>0;
 var lb=[F.y&&F.y+"학년도",F.e&&NM.e[F.e],F.s].filter(Boolean).join(" · ");ST.textContent=(lb?lb+" · ":"")+R.length+"개 · 최신순";
 var h="",a=Math.max(1,pg-3),b=Math.min(n,a+6);if(n>1){if(pg>1)h+='<button type="button" data-p="'+(pg-1)+'" aria-label="이전">‹</button>';for(var i=a;i<=b;i++)h+='<button type="button" data-p="'+i+'"'+(i===pg?' class="on"':'')+'>'+i+'</button>';if(pg<n)h+='<button type="button" data-p="'+(pg+1)+'" aria-label="다음">›</button>'}P.innerHTML=h}
P.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;pg=+b.dataset.p;draw();T.scrollIntoView({block:"start"})});
T.querySelectorAll(".gl-tabs button").forEach(function(b){b.addEventListener("click",function(){M=b.dataset.m;T.querySelectorAll(".gl-tabs button").forEach(function(o){o.classList.toggle("on",o===b)});
 T.querySelectorAll(".gl-chips").forEach(function(c){c.hidden=c.dataset.m!==M})})});
T.querySelectorAll(".gl-chips").forEach(function(c){c.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;F[c.dataset.m]=b.dataset.v;
 c.querySelectorAll("button").forEach(function(o){o.classList.toggle("on",o===b)});pg=1;draw()})});
var q=location.search.match(/[?&]y=(\d{4})/);if(q){var yb=T.querySelector('.gl-chips[data-m="y"] button[data-v="'+q[1]+'"]');if(yb){T.querySelector('.gl-tabs button[data-m="y"]').click();yb.click();return}}
draw();})();</script>'''
