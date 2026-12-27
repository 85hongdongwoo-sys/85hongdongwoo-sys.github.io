# -*- coding: utf-8 -*-
"""홍라이프 도구 — 카톡 대화 분석 (/life/kakao-chat-analysis.html, URL 유지)
1:1 썸·친밀도 지수, 누가 더 좋아하나, 단톡방 순위·잠수 멤버·답장 관계, 사람별 답장 시간·먼저 연락,
월별 추이·요일×시간 히트맵, 말버릇, 공유 카드(9:16·1:1). 아이폰·안드로이드·PC(윈도우)·맥 CSV·영어 설정·ZIP.
전부 브라우저(Web Worker) 안에서만 처리 — 서버로 보내지 않음.
파서·통계: kakao/core.js (node 시험 가능), 화면: kakao/ui.js, 꾸밈: kakao/style.css"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G
G.DATE = '2026-12-27'
sys.path.insert(0, os.path.join(HERE, 'seo'))
import kakao_body as SEO


def rd(n):
    return open(os.path.join(HERE, 'kakao', n), encoding='utf-8').read()


HOW = [
    ('ios', '아이폰', [
        '카카오톡에서 분석할 <b>채팅방</b>을 열어요.',
        '오른쪽 위 <span class="k">☰</span> → 아래쪽 <span class="k">⚙ 채팅방 설정</span>을 눌러요.',
        '<b>대화 내용 내보내기</b> → <b>텍스트 메시지만 보내기</b>를 골라요.<small>사진까지 고르면 파일이 너무 커져요. 텍스트만 보내도 사진 개수는 셀 수 있어요.</small>',
        '공유 창에서 <b>‘파일’에 저장</b>을 누르고, 이 페이지에서 <b>파일 올리기</b>로 그 파일(.txt 또는 .zip)을 골라요.'
    ]),
    ('and', '안드로이드', [
        '분석할 <b>채팅방</b>을 열어요.',
        '오른쪽 위 <span class="k">☰</span> → 오른쪽 위 <span class="k">⚙</span>(채팅방 설정)을 눌러요.',
        '<b>대화 내용 내보내기</b> → <b>텍스트만 보내기</b> 또는 <b>모든 메시지 내부저장소에 저장</b>을 골라요.',
        '<b>파일 올리기</b>를 눌러 <span class="k">내 파일 → Download</span>(또는 KakaoTalk 폴더)의 .txt를 골라요.'
    ]),
    ('pc', 'PC(윈도우)', [
        'PC 카카오톡에서 채팅방을 열어요.',
        '오른쪽 위 <span class="k">☰</span> 메뉴 → <b>대화 내용</b> → <b>대화 내보내기</b>를 눌러요.<small>단축키 <span class="k">Ctrl</span>+<span class="k">S</span>로도 돼요.</small>',
        '저장된 .txt를 이 페이지로 끌어다 놓거나 <b>파일 올리기</b>로 골라요.'
    ]),
    ('mac', '맥', [
        '맥 카카오톡에서 채팅방을 열어요.',
        '오른쪽 위 <span class="k">☰</span> → <b>대화 내용 내보내기</b>를 눌러요.',
        '저장된 <b>.csv</b> 파일을 그대로 올리면 돼요. 여러 번 나눠 받은 파일도 한 번에 고르면 겹친 부분을 빼고 합쳐요.'
    ]),
]


def how_html():
    seg = ''.join('<button type="button" data-v="%s" aria-pressed="%s">%s</button>' % (k, 'true' if i == 0 else 'false', n) for i, (k, n, _) in enumerate(HOW))
    ols = ''.join('<ol class="kk-hl" data-v="%s"%s>%s</ol>' % (k, '' if i == 0 else ' hidden', ''.join('<li><div>%s</div></li>' % s for s in steps)) for i, (k, n, steps) in enumerate(HOW))
    return ('<div class="kk-how"><h3>카톡 대화 내보내는 법</h3><div class="kk-seg" id="kkHowTabs">' + seg + '</div>' + ols +
            '<p class="kk-note">메뉴 이름은 카카오톡 버전에 따라 조금 다를 수 있어요.</p></div>')


KK_HTML = ('<style>' + rd('style.css') + '</style>\n'
'<div class="kk" id="kk"><div class="kk-box">'
'<ol class="kk-steps"><li id="kkS1"><i>1</i><span>내보내기</span></li><li id="kkS2"><i>2</i><span>올리기</span></li><li id="kkS3"><i>3</i><span>결과 보기</span></li></ol>'
'<div class="kk-in" id="kkStart">'
'<div class="kk-drop" id="kkDrop"><span class="kk-badge"><em></em>카톡 대화 분석 · 무료</span>'
'<h3>내보낸 카톡 대화 파일을 올려 주세요</h3>'
'<p>1:1 대화면 썸 지수·누가 더 좋아하나, 단톡방이면 순위·잠수 멤버까지 나와요.</p>'
'<button type="button" class="kk-up" id="kkUp"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 16V4M6 10l6-6 6 6M4 20h16"/></svg>카톡 대화 파일 올리기</button>'
'<input type="file" id="kkFile" class="kk-file" multiple accept=".txt,.csv,.zip,text/plain,text/csv,application/zip">'
'<p class="kk-fmt">아이폰·안드로이드 .txt · PC .txt · 맥 .csv · .zip · 여러 파일 한 번에</p>'
'<div class="kk-sub"><button type="button" class="kk-sb" data-demo="1on1">예시로 보기 (1:1)</button><button type="button" class="kk-sb" data-demo="group">예시로 보기 (단톡방)</button></div>'
'<details class="kk-paste"><summary>파일 대신 대화 붙여 넣기</summary><textarea id="kkPasteT" rows="5" placeholder="내보내기 파일 내용을 날짜·시각 줄까지 그대로 붙여 넣어 주세요" aria-label="카톡 대화 붙여 넣기"></textarea><button type="button" class="kk-btn m" id="kkPasteGo">붙여 넣은 대화 분석</button></details>'
'<div class="kk-prog" id="kkProg"><div><i id="kkBar"></i></div><span id="kkPT">읽는 중…</span></div>'
'<div class="kk-msg" id="kkMsg"></div></div>'
+ how_html() +
'<p class="kk-safe">대화 파일은 서버로 보내지 않고 이 기기 안에서만 분석해요.</p>'
'</div>'
'<div class="kk-in" id="kkRes" hidden>'
'<div class="kk-top"><h3 id="kkHead"></h3><button type="button" class="kk-sb" id="kkAgain">다른 파일</button></div>'
'<button type="button" class="kk-wb" id="kkWrapBtn" hidden><span class="kk-wb-ic" aria-hidden="true">🎉</span><span class="kk-wb-t"><b id="kkWrapT">우리 단톡방 결산</b><small id="kkWrapS"></small></span><em>결산 보기</em></button>'
'<section class="kk-wrap" id="kkWrap" hidden aria-label="올해 결산"><div class="kk-wrap-h"><h3 id="kkWrapH"></h3><button type="button" class="kk-sb" id="kkWrapX">닫기</button></div>'
'<div id="kkWrapBody"></div>'
'<div class="kk-sh kk-wsh"><div class="kk-prev"><img id="kkWPrev" alt="결산 카드 미리 보기"></div><div class="kk-shc">'
'<div class="kk-seg" id="kkWRatio"><button type="button" data-v="story" aria-pressed="true">스토리 9:16</button><button type="button" data-v="sq" aria-pressed="false">정사각 1:1</button></div>'
'<div class="kk-seg" id="kkWName"><button type="button" data-v="mask" aria-pressed="true">이름 가리기</button><button type="button" data-v="show" aria-pressed="false">이름 보이기</button></div>'
'<small class="kk-wtip">우리 단톡방 안에만 올릴 거면 ‘이름 보이기’로 바꿔도 돼요. 대화 내용은 카드에 안 들어가요.</small>'
'<button type="button" class="kk-btn m" id="kkWSave">결산 카드 저장</button><button type="button" class="kk-btn" id="kkWShare">단톡방에 공유하기</button><button type="button" class="kk-btn" id="kkWCopy">단톡방에 보낼 글 복사</button>'
'</div></div><canvas id="kkWCv" width="1080" height="1920" hidden></canvas></section>'
'<div class="kk-info" id="kkInfo"></div>'
'<div class="kk-ctl"><small>기간</small><div class="kk-seg" id="kkRange"><button type="button" data-v="all">전체</button><button type="button" data-v="1y">최근 1년</button><button type="button" data-v="6m">6개월</button><button type="button" data-v="1m">한 달</button><button type="button" data-v="cu">직접</button></div>'
'<div class="kk-cu" id="kkCustom" hidden><input type="date" id="kkFrom" aria-label="시작 날짜"><span>~</span><input type="date" id="kkTo" aria-label="끝 날짜"></div>'
'<div id="kkPeopleWrap"><small style="display:block;font-size:12.5px;color:var(--sub);margin:10px 2px 0">사람 고르기 <span style="opacity:.8">· 두 명만 고르면 그 둘의 썸 지수가 나와요</span></small><div class="kk-pp" id="kkPeople"></div></div></div>'
'<div class="kk-tabs" id="kkTabs" role="tablist" aria-label="결과 보기"></div>'
'<div id="kkPanes"></div>'
'<section class="kk-share"><h3>공유 카드 만들기</h3><p>통계만 들어가고 대화 내용은 안 들어가요. 이름은 기본으로 가려져요.</p>'
'<div class="kk-sh"><div class="kk-prev"><img id="kkPrev" alt="공유 카드 미리 보기"></div><div class="kk-shc">'
'<div class="kk-seg" id="kkRatio"><button type="button" data-v="story" aria-pressed="true">스토리 9:16</button><button type="button" data-v="sq" aria-pressed="false">정사각 1:1</button></div>'
'<label class="kk-chk"><input type="checkbox" id="kkMask" checked>이름 가리기 (김*수)</label>'
'<button type="button" class="kk-btn m" id="kkSave">카드 이미지 저장</button><button type="button" class="kk-btn" id="kkShare">바로 공유하기</button>'
'</div></div><canvas id="kkCv" width="1080" height="1920" hidden></canvas></section>'
'<div class="kk-acts"><button type="button" class="kk-btn" id="kkPrint">결과 PDF·인쇄</button><button type="button" class="kk-btn" id="kkLink">도구 링크 복사</button></div>'
'</div></div></div>')

KK_JS = '<script>' + rd('core.js').replace("if(typeof module!=='undefined')module.exports=HLKK;", '') + '\n' + rd('ui.js') + '</script>'


def body_rel():
    items = [
        ('/life/insta-follow.html', '인스타 맞팔 확인', '언팔한 사람·맞팔 안 한 사람 찾기'),
        ('/text/kakao-excel.html', '카톡 대화 엑셀로 바꾸기', '내보낸 대화를 표로 정리'),
        ('/design/sns-profile.html', 'SNS 프로필 사진 만들기', '카톡·인스타 프로필 이미지'),
    ]
    li = ''.join('<li><a href="%s"><b>%s</b><span>%s</span></a></li>' % (u, t, d) for u, t, d in items)
    return '<section class="card rel"><h2>함께 쓰면 좋은 도구</h2><ul>' + li + '</ul></section>'


NAME = '카톡 대화 분석 – 카톡 썸 분석·단톡방 순위·2026 연말결산'
P = dict(
    slug='kakao-chat-analysis', url='/life/kakao-chat-analysis.html', sec=('생활·건강', '/living/'),
    crumb3=' › 카톡 대화 분석', nosafe=True, warn='',
    name=NAME,
    desc='카톡 대화 분석 사이트, 파일만 올리면 끝. 카톡 썸 분석·호감도, 답장 시간, 단톡방 순위·수다왕·잠수 멤버, 단톡방 결산 2026 카드까지. 아이폰·갤럭시·PC 대화 내보내기 방법도, 가입 없이 무료.',
    h1='카톡 <b>대화 분석</b>',
    lead='카톡에서 내보낸 대화 파일만 올리면 카톡 분석 끝. 1:1은 카톡 썸 분석(호감도)과 누가 더 좋아하는지, 단톡방은 단톡방 순위·수다왕·잠수 멤버와 2026 결산 카드까지, 사람별 답장 시간과 달마다 흐름도 보여 줘요.',
    tool=('<div id="tool">' + KK_HTML + '</div>', KK_JS),
    body=SEO.BODY,
    faq=SEO.FAQ,
    rel=body_rel(),
    src='<li><a href="https://cs.kakao.com/helps?service=8&category=94&locale=ko" rel="noopener" target="_blank">카카오톡 고객센터</a> · 대화 내용 내보내기</li>',
)


THIN = '<style>.card.guide h2,.card.guide h3,.card.faq h2,.card.rel h2,.card.guide b,.card.guide strong,.card.faq b,.card.faq summary,.card.guide th{font-weight:600}</style>'  # 글자 굵기 600 이하 (2026-12-27)


def build():
    url = G.page(P)
    dst = os.path.join(G.ROOT, 'overlay', url.lstrip('/'))
    s = open(dst, encoding='utf-8').read()
    # 한글(HWP) 틀에서 온 무거운 문서 엔진 스크립트는 이 페이지에 필요 없어 뺀다
    s = re.sub(r'<script src="/assets/js/(hlpdf|hlocr|hlhwp|hlhwpkit)\.js[^"]*"></script>\n?', '', s)
    s = s.replace('</head>', THIN + '</head>', 1)
    open(dst, 'w', encoding='utf-8').write(s)
    return url


if __name__ == '__main__':
    print('wrote', build())
