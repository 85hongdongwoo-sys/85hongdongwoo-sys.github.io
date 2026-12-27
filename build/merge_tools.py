# -*- coding: utf-8 -*-
"""같은 기능 도구 합치기 1차 (2026-12-27) — 대표 페이지에 합쳐지는 쪽의 기능·검색어를 옮겨 넣는다.
옛 주소를 대표로 넘기는 일(넘김 페이지·내부 링크·사이트맵 정리)은 build/fix_redirects.py 가 배포 맨 끝에 한다.
목록은 build/merged_tools.json (옛 주소 → 대표 주소).

 - 타이머   /calendar/timer.html  ← /life/big-timer.html : 25분(집중) 빠른 설정, 끝나면 화면 깜빡임·진동
 - OCR      /image/ocr.html       ← /image/photo-ocr.html : 일본어·중국어 인식, 읽은 글자 번역
 - 달력 인쇄 /calendar/print.html ← /doc/calendar-print.html : '꾸미기 달력'(제목·앞뒤 달 미니 달력·메모 칸·흑백) 칸을 그대로 옮김
 - 이사      /life/moving-checklist.html ← /sheet/moving-checklist.html : 'D-60 이사 일정표 엑셀' 칸을 그대로 옮김
 - 카톡 분석 /life/kakao-chat-analysis.html ← /text/kakao-analyze.html : 대표 페이지(overlay)가 엑셀 리포트·이름 가리기를 직접 가짐 → 여기선 손대지 않음
옮겨 오는 칸은 배포 때 합쳐지는 쪽 페이지에서 그대로 떼어 온다(기능 코드가 한 곳에만 있게).
사용: python3 build/merge_tools.py _site   (cp -r overlay/. _site/ 바로 다음, patch_site.py 전에)"""
import html, os, re, sys

root = sys.argv[1] if len(sys.argv) > 1 else '_site'


def rd(rel):
    p = os.path.join(root, rel)
    return open(p, encoding='utf-8').read() if os.path.isfile(p) else None


def wr(rel, s):
    open(os.path.join(root, rel), 'w', encoding='utf-8').write(s)


def tool_section(s):
    """<section class="card tool" id="tool"> … </section> (안에 section 이 없을 때만)"""
    i = s.find('<section class="card tool" id="tool">')
    if i < 0:
        return None, -1, -1
    j = s.find('</section>', i)
    if j < 0 or '<section' in s[i + 10:j]:
        return None, -1, -1
    j += len('</section>')
    return s[i:j], i, j


def inline_script(s, key):
    for m in re.finditer(r'<script>(.*?)</script>', s, re.S):
        if key in m.group(1):
            return m.group(1)
    return None


def rename_ids(block, js, ids, pre):
    for x in ids:
        block = re.sub(r'\b(id|for)="%s"' % re.escape(x), r'\1="%s%s"' % (pre, x), block)
        js = js.replace("$('#%s')" % x, "$('#%s%s')" % (pre, x))
    return block, js


def set_meta(s, title=None, desc=None):
    """제목·설명(+og/twitter) 바꾸기. 제목 뒤 ' | 홍라이프 도구' 꼬리는 원래 있던 대로."""
    if title:
        m = re.search(r'<title>(.*?)</title>', s, re.S)
        if m:
            tail = ' | 홍라이프 도구' if m.group(1).endswith(' | 홍라이프 도구') else ''
            s = s[:m.start()] + '<title>' + html.escape(title, quote=False) + tail + '</title>' + s[m.end():]
        for k in ('og:title', 'twitter:title'):
            s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % k, lambda m: m.group(1) + html.escape(title) + m.group(2), s)
    if desc:
        for k in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
            s = re.sub(r'(<meta %s content=")[^"]*(")' % k, lambda m: m.group(1) + html.escape(desc) + m.group(2), s)
    return s


def inject_before_body(s, frag):
    i = s.rfind('</body>')
    return s[:i] + frag + s[i:] if i >= 0 else s + frag


done = []

# ── 1) 타이머 ← 큰 타이머 ──
s = rd('calendar/timer.html')
if s and 'id="hl-mg-timer"' not in s:
    s = s.replace('<button type="button" class="chip" data-q="900">15분</button>',
                  '<button type="button" class="chip" data-q="900">15분</button><button type="button" class="chip" data-q="1500">25분(집중)</button>', 1)
    s = s.replace('<label class="chk"><input type="checkbox" id="snd" checked> 끝나면 소리</label>',
                  '<label class="chk"><input type="checkbox" id="snd" checked> 끝나면 소리</label>'
                  '<label class="chk"><input type="checkbox" id="mgfl" checked> 깜빡임·진동</label>', 1)
    css = ('<style id="hl-mg-timer-css">@keyframes hlmgfl{0%,100%{background:transparent}50%{background:rgba(220,60,60,.22)}}'
           '.hl-mg-fl{animation:hlmgfl .5s 8}#tv:fullscreen,#sv:fullscreen{display:flex;align-items:center;justify-content:center;font-size:22vw;background:#fff}</style>')
    js = ('<script id="hl-mg-timer">(function(){var tv=document.getElementById("tv"),ck=document.getElementById("mgfl");if(!tv||!window.MutationObserver)return;'
          'var was=false;new MutationObserver(function(){var on=tv.classList.contains("done");if(on&&!was&&(!ck||ck.checked)){var e=tv.closest("[data-p]")||tv;'
          'e.classList.remove("hl-mg-fl");void e.offsetWidth;e.classList.add("hl-mg-fl");try{navigator.vibrate&&navigator.vibrate([400,200,400,200,400])}catch(x){}}was=on})'
          '.observe(tv,{attributes:true,attributeFilter:["class"]})})();</script>')
    s = s.replace('</head>', css + '</head>', 1)
    s = inject_before_body(s, js)
    s = set_meta(s, '타이머·스톱워치 (전체화면 큰 타이머·알림음)',
                 '화면 가득 큰 숫자로 보이는 온라인 타이머·스톱워치예요. 시간을 정하면 거꾸로 세다가 끝날 때 소리·알림·화면 깜빡임·진동으로 알려 주고, 스톱워치는 1/100초 랩 기록을 남겨요. 1·3·5·10·25분 빠른 설정, 전체 화면.')
    wr('calendar/timer.html', s); done.append('timer')

# ── 2) OCR ← 사진 글자 추출·번역 ──
s = rd('image/ocr.html')
if s and 'id="hl-mg-ocr"' not in s:
    s = s.replace('<option value="eng">영어만</option></select>',
                  '<option value="eng">영어만</option><option value="jpn+eng">일본어 + 영어</option><option value="chi_sim+eng">중국어(간체) + 영어</option><option value="chi_tra+eng">중국어(번체) + 영어</option></select>', 1)
    tr = ('<div class="f" id="hl-mg-ocr" style="margin-top:12px"><label for="trto">읽은 글자 번역</label>'
          '<div class="btns" style="margin-top:4px"><select id="trto" style="max-width:180px"><option value="ko">한국어로</option><option value="en">영어로</option><option value="ja">일본어로</option><option value="zh-CN">중국어로</option></select>'
          '<button class="btn ghost" id="trgo" type="button">번역하기</button><button class="btn ghost" id="trcp" type="button">번역 복사</button><span class="note" id="trn"></span></div>'
          '<textarea id="trout" rows="6" placeholder="번역 결과가 여기에 나와요" hidden></textarea>'
          '<p class="note">번역을 누를 때만 읽은 글자(이미지 아님)가 무료 번역 서비스 MyMemory로 보내져요. 앞부분 480자까지 번역해요.</p></div>')
    s = s.replace('<span class="note" id="conf"></span></div>', '<span class="note" id="conf"></span></div>' + tr, 1)
    js = ('<script id="hl-mg-ocr-js">(function(){var $=function(i){return document.getElementById(i)};if(!$("trgo"))return;'
          'function cnt(){var v=($("out")||{}).value||"";$("trn").textContent=v?v.replace(/\\s/g,"").length+"자 · 공백 포함 "+v.length+"자":""}'
          'if($("out")){$("out").addEventListener("input",cnt);new MutationObserver(cnt).observe($("conf"),{childList:true,characterData:true,subtree:true})}'
          '$("trgo").onclick=function(){var q=($("out").value||"").trim();if(!q){$("trn").textContent="먼저 글자를 읽어 주세요";return}var o=$("trout");o.hidden=false;o.value="번역 중…";'
          'fetch("https://api.mymemory.translated.net/get?q="+encodeURIComponent(q.slice(0,480))+"&langpair=autodetect|"+$("trto").value).then(function(r){return r.json()})'
          '.then(function(d){o.value=(d.responseData&&d.responseData.translatedText)||"번역 결과를 받지 못했어요."}).catch(function(){o.value="번역 서비스에 연결하지 못했어요. 잠시 후 다시 해 주세요."})};'
          '$("trcp").onclick=function(){var v=$("trout").value;if(v&&window.HL&&HL.copy)HL.copy(v,"번역을 복사했어요");else if(v&&navigator.clipboard)navigator.clipboard.writeText(v)}})();</script>')
    s = inject_before_body(s, js)
    # 제목·설명은 patch_titles_kr.py 의 image/ocr.html 항목이 정함(거기서 '사진 글자 추출·번역' 흡수)
    wr('image/ocr.html', s); done.append('ocr')

# ── 3) 달력 인쇄 ← 달력 만들기(doc) : 꾸미기 달력 칸 통째로 ──
s, d = rd('calendar/print.html'), rd('doc/calendar-print.html')
if s and d and 'id="hl-mg-cal"' not in s:
    blk, _, _ = tool_section(d)
    js = inline_script(d, "$('#form')")
    _, i, j = tool_section(s)
    if blk and js and j > 0:
        inner = blk[len('<section class="card tool" id="tool">'):-len('</section>')]
        inner, js = rename_ids(inner, js, ['form', 'hl', 'pdf', 'png', 'pv'], 'cp')
        sec = ('<section class="card tool" id="hl-mg-cal"><h2>꾸미기 달력 만들기 — 제목·앞뒤 달 미니 달력·메모 칸</h2>'
               '<p class="note">달력 제목을 넣고, 한 달씩 뽑을 때 메모 칸과 앞뒤 달 미니 달력을 함께 넣어요. 흑백(잉크 절약)과 한 번만 있는 일정(2027-05-02 이사)도 돼요.</p>'
               + inner + '</section>')
        s = s[:j] + sec + s[j:]
        s = inject_before_body(s, '<script id="hl-mg-cal-js">' + js + '</script>')
        s = set_meta(s, '달력 인쇄·만들기 (2027 공휴일 달력 PDF)',
                     '공휴일·대체공휴일이 빨갛게 표시된 연간 달력(A4 한 장 12개월)과 월간 달력(한 달 한 장, 메모 칸)을 PDF로 만들어요. 달력 제목, 앞뒤 달 미니 달력, 음력, 기념일, 시작 요일, 가로·세로, 흑백까지 골라 2025~2030년 달력을 인쇄해요.')
        wr('calendar/print.html', s); done.append('calendar-print')
    else:
        print('merge: calendar-print block not found — skipped')

# ── 4) 이사 체크리스트 ← 이사 체크리스트 엑셀(sheet) : D-60 일정표 칸 통째로 ──
s, d = rd('life/moving-checklist.html'), rd('sheet/moving-checklist.html')
if s and d and 'id="hl-mg-move"' not in s:
    blk, _, _ = tool_section(d)
    js = inline_script(d, "$('#md')")
    _, i, j = tool_section(s)
    if blk and js and j > 0:
        inner = blk[len('<section class="card tool" id="tool">'):-len('</section>')]
        inner, js = rename_ids(inner, js, ['md', 'kind', 'who', 'kid', 'pet', 'car', 'pv', 'go'], 'mv')
        js = js.replace("$('#tool')", "$('#hl-mg-move')")
        sec = ('<section class="card tool" id="hl-mg-move"><h2>이사 일정표 엑셀 — D-60부터 전입신고까지</h2>'
               '<p class="note">이사 날짜를 넣으면 업체 견적·인터넷 이전·도시가스·우편물·보증금·전입신고·확정일자까지 할 일에 실제 날짜가 붙은 체크리스트 엑셀을 받아요. 완료 표시하면 진행률이 오르고 기한 지난 일은 빨갛게 보여요.</p>'
               + inner + '</section>')
        s = s[:j] + sec + s[j:]
        s = inject_before_body(s, '<script id="hl-mg-move-js">' + js + '</script>')
        s = set_meta(s, '이사 체크리스트 (짐 싸기·D-60 일정 엑셀·박스 라벨)',
                     '이사 짐을 방별로 빠짐없이 싸는 체크리스트와 D-60부터 전입신고·확정일자까지 날짜가 붙은 이사 일정표 엑셀, ‘방 이름 + 박스 번호’ 라벨 PDF를 한곳에서 만들어요. 체크 상태는 이 브라우저에 저장돼요.')
        wr('life/moving-checklist.html', s); done.append('moving')
    else:
        print('merge: moving block not found — skipped')

print('merge_tools:', ', '.join(done) or 'nothing')
