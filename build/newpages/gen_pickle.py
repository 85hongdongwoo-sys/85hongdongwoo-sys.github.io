# -*- coding: utf-8 -*-
"""홍라이프 도구 — 피클(Pickle) AI 되는/막힌 서비스 현황판 + 안전 요청문 생성기.
사이트 템플릿(gen_hwp_tools.page) 사용. 라이트 테마, 블루바이올렛."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G

SEC = ('AI 활용', '/ai/')
URL = '/ai/pickle-ai-service-status.html'

CSS = """<style>
.pk{--b:#2563EB;--v:#6741D9;--bg:#F5F6FB;--line:#E4E7EE;--ink:#1E2330;--sub:#5B6475;--ok:#1F9D55;--lim:#F08C00;--blk:#E03131;--unk:#868E96}
.pk,.pk *{box-sizing:border-box}
.pk-wrap{margin:14px 0}
.pk-card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:16px;margin:12px 0;box-shadow:0 1px 2px rgba(30,35,48,.04)}
.pk-card h2{font-size:17px;margin:0 0 4px;display:flex;align-items:center;gap:7px}
.pk-card h2 .pk-dot{width:9px;height:9px;border-radius:50%;background:linear-gradient(135deg,var(--b),var(--v));flex:none}
.pk-sub{color:var(--sub);font-size:13px;margin:0 0 12px}
.pk-tools{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:12px}
.pk-search{flex:1;min-width:160px;border:1px solid var(--line);border-radius:12px;padding:11px 13px;font-size:15px;font-family:inherit;background:#fff}
.pk-fil{display:flex;gap:6px;flex-wrap:wrap}
.pk-fil button{border:1px solid var(--line);background:#fff;color:var(--ink);border-radius:999px;padding:8px 13px;font-size:13.5px;font-weight:700;cursor:pointer;font-family:inherit}
.pk-fil button[aria-pressed=true]{background:linear-gradient(135deg,var(--b),var(--v));border-color:transparent;color:#fff}
.pk-count{font-size:13px;color:var(--sub);margin:0 0 8px}
.pk-list{display:grid;gap:9px}
.pk-item{border:1px solid var(--line);border-radius:14px;padding:12px 13px;display:flex;gap:11px;align-items:flex-start}
.pk-badge{flex:none;font-size:12px;font-weight:800;color:#fff;padding:4px 9px;border-radius:999px;margin-top:1px;white-space:nowrap}
.pk-badge.ok{background:var(--ok)}.pk-badge.lim{background:var(--lim)}.pk-badge.blk{background:var(--blk)}.pk-badge.unk{background:var(--unk)}
.pk-it-b{min-width:0}
.pk-it-b b{font-size:15px;display:block;line-height:1.3}
.pk-it-b .pk-cat{font-size:11.5px;color:var(--v);font-weight:700}
.pk-it-b p{margin:4px 0 0;font-size:13.5px;color:var(--sub);line-height:1.5}
.pk-empty{text-align:center;color:var(--sub);padding:22px;font-size:14px}
.pk-legend{display:flex;flex-wrap:wrap;gap:12px;margin:10px 2px 0;font-size:12.5px;color:var(--sub)}
.pk-legend span{display:inline-flex;align-items:center;gap:5px}
.pk-legend i{width:10px;height:10px;border-radius:3px;display:inline-block}
.pk-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.pk-sel{border:1px solid var(--line);border-radius:12px;padding:11px 13px;font-size:15px;font-family:inherit;background:#fff;flex:1;min-width:160px}
.pk-in{border:1px solid var(--line);border-radius:12px;padding:11px 13px;font-size:15px;font-family:inherit;background:#fff;flex:1;min-width:140px}
.pk-ta{width:100%;border:1px solid var(--line);border-radius:12px;padding:12px 13px;font-size:14.5px;font-family:inherit;background:#F8F9FC;min-height:132px;resize:vertical;line-height:1.6;margin-top:11px;color:var(--ink)}
.pk-btn{border:0;background:linear-gradient(135deg,var(--b),var(--v));color:#fff;border-radius:12px;padding:12px 18px;font-size:15px;font-weight:800;cursor:pointer;font-family:inherit}
.pk-btn.gh{background:#fff;color:var(--ink);border:1px solid var(--line)}
.pk-chk{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 2px}
.pk-chk label{border:1px solid var(--line);border-radius:999px;padding:7px 12px;font-size:13px;font-weight:700;cursor:pointer;background:#fff;display:inline-flex;align-items:center;gap:6px}
.pk-chk input{accent-color:var(--v)}
.pk-toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%) translateY(16px);background:#1E2330;color:#fff;padding:11px 18px;border-radius:12px;font-size:14px;opacity:0;pointer-events:none;transition:.25s;z-index:60}
.pk-toast.on{opacity:1;transform:translateX(-50%) translateY(0)}
.pk-note3{background:#F5F3FE;border:1px solid #E5DEFB;border-radius:12px;padding:12px 14px;margin:10px 0 0;font-size:13.5px;color:#3B2E6B;line-height:1.6}
</style>"""

TOOL_HTML = """<div class="pk pk-wrap">
<div class="pk-card">
  <h2><span class="pk-dot"></span>피클로 되는 서비스 · 막힌 서비스</h2>
  <p class="pk-sub">최근 보도·사용자 후기 기준으로 정리했어요. 서비스 정책은 수시로 바뀌니 <b>참고용</b>으로 보고, 중요한 건 직접 확인하세요.</p>
  <div class="pk-tools">
    <input class="pk-search" id="pkSearch" type="search" placeholder="서비스 검색 (예: 코레일, 네이버, 예약)" autocomplete="off">
  </div>
  <div class="pk-fil" id="pkFil" role="group" aria-label="상태 필터">
    <button data-f="all" aria-pressed="true">전체</button>
    <button data-f="ok">✅ 됨</button>
    <button data-f="lim">⚠️ 제한</button>
    <button data-f="blk">⛔ 막힘</button>
  </div>
  <p class="pk-count" id="pkCount"></p>
  <div class="pk-list" id="pkList"></div>
  <div class="pk-legend">
    <span><i style="background:#1F9D55"></i>됨 — 대행 가능</span>
    <span><i style="background:#F08C00"></i>제한 — 일부·본인확인 필요</span>
    <span><i style="background:#E03131"></i>막힘 — 차단됨</span>
  </div>
</div>

<div class="pk-card">
  <h2><span class="pk-dot"></span>안전한 '요청문' 만들기</h2>
  <p class="pk-sub">피클은 요청을 잘못 읽으면 엉뚱한 전화·결제로 이어질 수 있어요. 아래에서 고르면 <b>안전장치 문구가 들어간 요청문</b>을 만들어 드려요.</p>
  <div class="pk-row">
    <select class="pk-sel" id="pkTask">
      <option value="restaurant">식당 예약 문의</option>
      <option value="hospital">병원 예약 변경</option>
      <option value="refund">환불·해지 문의</option>
      <option value="schedule">약속 일정 조율</option>
      <option value="cs">고객센터 문의</option>
    </select>
    <input class="pk-in" id="pkWhere" placeholder="상대/장소 (예: OO식당, OO피부과)">
  </div>
  <div class="pk-chk" id="pkOpts">
    <label><input type="checkbox" id="pkNoPay" checked> 결제·확정은 하지 말 것</label>
    <label><input type="checkbox" id="pkAskInfo" checked> 필요한 내 정보 먼저 물어보기</label>
    <label><input type="checkbox" id="pkReport" checked> 끝나면 결과 알려주기</label>
  </div>
  <textarea class="pk-ta" id="pkOut" readonly></textarea>
  <div class="pk-row" style="margin-top:10px">
    <button class="pk-btn" id="pkCopy">요청문 복사</button>
    <button class="pk-btn gh" id="pkRe">다시 만들기</button>
  </div>
  <p class="pk-note3">💡 <b>전화를 맡길 땐</b> 상대가 보이스피싱으로 오해해 끊는 경우가 많아요. "처음에 AI 비서라고 밝히고, 안 되면 끊고 내게 알려줘"를 넣어두면 덜 당황스러워요.</p>
</div>

<div class="pk-toast" id="pkToast">복사됐어요</div>
</div>"""

TOOL_JS = r"""<script>
(function(){
  var $=function(id){return document.getElementById(id)};
  var DATA=[
    {n:'코레일 KTX 예매',c:'예매',s:'blk',d:'매크로·AI 에이전트 접근을 차단했다는 보도. 승차권 예매는 직접 하세요.'},
    {n:'SKT·KT·LG U+ 고객센터',c:'통신',s:'lim',d:'AI 상담을 제한. 가입자 연락처를 받아 본인에게 다시 연락하는 방식(SKT).'},
    {n:'네이버 (쇼핑·예약·고객문의)',c:'포털',s:'lim',d:'본인 외에는 대응 안 함. 허용 여부 검토 중이라는 보도. 검색·정보는 가능.'},
    {n:'카카오 선물하기',c:'쇼핑',s:'lim',d:'앱에서만 되도록 바뀌었다는 사용자 이야기. 웹 대행은 제한될 수 있음.'},
    {n:'무신사 체험단 신청',c:'쇼핑',s:'lim',d:'앱에서만 신청되도록 바뀌었다는 후기.'},
    {n:'정부24 (주민등록등본 등)',c:'행정',s:'ok',d:'한국 서비스 연동이 강점. 서류 발급 대행 사례가 있음(본인인증 필요한 건 직접).'},
    {n:'식당 예약·문의 전화',c:'전화',s:'ok',d:'대신 전화해 자리 확인·예약 문의. 단, 상대가 AI라고 끊을 수 있어 2~3번 걸리기도.'},
    {n:'병원 예약 변경 전화',c:'전화',s:'ok',d:'예약 시간 변경·취소를 대신 전화. 변경 성공 후기 있음.'},
    {n:'올리브영·쿠팡·네이버쇼핑 주문',c:'쇼핑',s:'ok',d:'장바구니 담기·주문 진행 사례. 실제 결제는 본인 승인 단계가 있음.'},
    {n:'Gmail·구글/애플 캘린더',c:'계정',s:'ok',d:'이메일 정리, 일정 훑어 브리핑, 캘린더 연동이 핵심 기능.'},
    {n:'해외 서비스 환불 문의',c:'전화/메일',s:'ok',d:'환불 메일 작성·웹 절차 진행으로 실제 환불받은 사례(예: 해외 구독).'},
    {n:'통신·금융 환불/해지(본인확인)',c:'고객센터',s:'lim',d:'본인확인이 걸린 일은 결국 직접 처리해야 하는 경우가 많음.'},
    {n:'식당·카페 음식 배달 주문',c:'주문',s:'ok',d:'메뉴 고르고 주문까지 진행 사례. 결제·주소는 미리 확인.'},
    {n:'안 쓰는 사이트 회원탈퇴',c:'웹작업',s:'ok',d:'로그인해 탈퇴 절차를 대신 진행하는 데 활용하는 후기.'}
  ];
  var LABEL={ok:'✅ 됨',lim:'⚠️ 제한',blk:'⛔ 막힘',unk:'❔ 미확인'};
  var filt='all',q='';
  function render(){
    var list=$('pkList'),kw=q.trim().toLowerCase();
    var rows=DATA.filter(function(x){
      if(filt!=='all' && x.s!==filt) return false;
      if(kw && (x.n+ ' '+x.c+' '+x.d).toLowerCase().indexOf(kw)<0) return false;
      return true;
    });
    $('pkCount').textContent='총 '+rows.length+'개'+(filt!=='all'||kw?' (필터 적용)':'');
    if(!rows.length){list.innerHTML='<div class="pk-empty">해당하는 서비스가 없어요. 검색어를 바꿔보세요.</div>';return}
    list.innerHTML=rows.map(function(x){
      return '<div class="pk-item"><span class="pk-badge '+x.s+'">'+LABEL[x.s]+'</span>'
        +'<div class="pk-it-b"><span class="pk-cat">'+x.c+'</span><b>'+x.n+'</b><p>'+x.d+'</p></div></div>';
    }).join('');
  }
  $('pkSearch').addEventListener('input',function(e){q=e.target.value;render()});
  $('pkFil').addEventListener('click',function(e){
    var b=e.target.closest('button'); if(!b)return;
    filt=b.dataset.f;
    [].forEach.call($('pkFil').children,function(x){x.setAttribute('aria-pressed',x===b)});
    render();
  });

  // 요청문 생성기
  var TPL={
    restaurant:function(w){return w+'에 전화해서 '+ASK+'자리가 있는지 문의해 줘. '+PAY+'자리가 있어도 예약 확정이나 예약금 결제는 하지 마.'},
    hospital:function(w){return w+'에 전화해서 예약 시간을 바꿀 수 있는지 문의해 줘. '+ASK+PAY+'가능한 시간 후보만 받아서 알려 줘. 확정은 내가 직접 할게.'},
    refund:function(w){return w+'에 환불(또는 해지)이 가능한지, 어떻게 신청하는지 문의해 줘. '+PAY+'본인확인이 필요하면 거기서 멈추고 무엇이 필요한지 알려 줘.'},
    schedule:function(w){return (w||'상대방')+'와 약속 시간을 조율해 줘. 내 캘린더에서 비는 시간을 먼저 확인하고, '+ASK+'확정 전에 후보를 나에게 보여 줘.'},
    cs:function(w){return (w||'고객센터')+'에 전화해서 문의해 줘. '+ASK+PAY+'처리 결과만 정리해서 알려 줘.'}
  };
  var ASK='',PAY='';
  function build(){
    var t=$('pkTask').value, w=$('pkWhere').value.trim();
    ASK=$('pkAskInfo').checked?'필요한 내 정보(이름·연락처 등)가 있으면 먼저 물어봐 줘. ':'';
    PAY=$('pkNoPay').checked?'결제나 최종 확정은 절대 하지 말고 내 승인을 받아. ':'';
    var head='';
    if(t==='restaurant'||t==='hospital'||t==='refund'||t==='cs'){
      head='처음에 "저는 ○○님의 AI 비서입니다"라고 밝히고 시작해 줘. 상대가 불편해하거나 안 되면 끊고 나에게 알려 줘.\n\n';
    }
    var body=TPL[t](w|| (t==='restaurant'?'(식당 이름)':t==='hospital'?'(병원 이름)':t==='refund'?'(업체/서비스 이름)':''));
    var tail=$('pkReport').checked?'\n\n끝나면 어떻게 됐는지(성공·실패·다음 할 일) 짧게 정리해서 알려 줘.':'';
    $('pkOut').value=head+body+tail;
  }
  ['pkTask','pkWhere','pkNoPay','pkAskInfo','pkReport'].forEach(function(id){
    $(id).addEventListener('input',build); $(id).addEventListener('change',build);
  });
  $('pkRe').addEventListener('click',build);
  $('pkCopy').addEventListener('click',function(){
    var v=$('pkOut').value;
    function done(){var t=$('pkToast');t.classList.add('on');setTimeout(function(){t.classList.remove('on')},1400)}
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(v).then(done,done)}
    else{try{$('pkOut').select();document.execCommand('copy');done()}catch(e){}}
    try{gtag('event','pickle_prompt_copy')}catch(e){}
  });

  render(); build();
})();
</script>"""

BODY = [
 ('피클(Pickle)이 뭐길래',
  '<p>피클은 질문에 답만 하는 챗봇이 아니라, <b>전화·예약·주문·결제·일정 조율을 대신 실행</b>하는 개인용 AI 에이전트예요. 한국인 창업자들이 만들었고, 국내 출시 한 달 만에 월 사용자 약 40만 명에 이를 만큼 빠르게 퍼졌어요. 무료로 쓰되 하루 사용량 한도가 있고, 매일 새벽 4시에 초기화됩니다.</p>'),
 ('안전하게 맡기는 3원칙',
  '<p>편한 만큼, 잘못 맡기면 엉뚱한 전화나 원치 않는 결제로 이어질 수 있어요. 이 3가지만 지키면 사고를 크게 줄입니다.</p>'
  '<ul><li><b>돈·확정은 따로 승인.</b> "결제·예약 확정은 하지 말고 내 승인을 받아"를 요청에 꼭 넣으세요.</li>'
  '<li><b>본인확인 필요한 건 직접.</b> 환불·해지처럼 본인확인이 걸린 일은 결국 내가 해야 하는 경우가 많아요.</li>'
  '<li><b>"완료" 떠도 결과 확인.</b> AI가 "완료했습니다"라고 해도 실제로는 실패했을 수 있고, 반대로 오류가 떠도 처리됐을 수 있어요. 예약·결제는 꼭 재확인하세요.</li></ul>'),
 ('하루 한도(사용량) 아끼는 법',
  '<p>로그인·인증·계정 연결·분석이 모두 한도를 써요. 그래서 <b>계정을 한꺼번에 많이 연결하면 그것만으로 하루 한도가 끝</b>나기도 합니다(서비스 21개를 하루에 연결해 100%를 쓴 사례도 있어요).</p>'
  '<ul><li>계정 연결은 <b>하루 한두 개씩</b> 며칠에 나눠서.</li><li>가장 급한 작업부터, 한 번에 하나씩 맡기기.</li><li>한도는 새벽 4시에 초기화 — 급하지 않으면 다음 날로.</li></ul>'),
 ('피클 vs 피클플러스 — 다른 앱이에요',
  '<p>헷갈리기 쉬운데 <b>완전히 다른 회사·앱</b>입니다. 네이버에서 "피클"을 치면 피클플러스가 먼저 나오기도 해요.</p>'
  '<ul><li><b>피클(Pickle)</b> — 전화·예약을 대신하는 AI 에이전트(Pickle, Inc.).</li>'
  '<li><b>피클플러스</b> — 넷플릭스 같은 구독을 나눠 내는 공동구독 플랫폼(주식회사 피클플러스).</li></ul>'
  '<p>앱을 받을 땐 <b>개발사 이름이 Pickle, Inc.</b>인지 확인하세요.</p>'),
]

FAQ = [
 ('피클은 무료인가요?', '국내에서는 하루 사용량 한도까지 무료로 쓸 수 있고, 한도는 매일 새벽 4시에 초기화됩니다. 한도를 즉시 다시 채우려면 유료 결제가 필요한 것으로 안내됩니다. 요금 정책은 바뀔 수 있으니 앱에서 확인하세요.'),
 ('코레일 KTX 예매는 왜 안 되나요?', '코레일이 공정한 예매 환경을 위해 매크로·AI 에이전트 등 자동화 프로그램의 접근을 차단했다는 보도가 있었어요. 승차권 예매는 직접 하시는 게 안전합니다.'),
 ('AI가 전화하면 상대가 끊어요.', '자영업자·상담원 입장에선 AI 전화를 스팸으로 오해해 끊는 경우가 많아요. 요청할 때 "처음에 AI 비서라고 밝히고, 안 되면 끊고 알려줘"를 넣으면 조금 낫습니다. 위 요청문 생성기가 이 문구를 자동으로 넣어 줘요.'),
 ('카드·비밀번호를 넣어도 안전한가요?', '피클은 비밀번호·카드 정보를 휴대폰에서 암호화해 "금고"에 저장하고, AI 모델에는 비밀번호를 전달하지 않는다고 설명합니다(아이디와 카드 끝 4자리는 AI가 읽을 수 있음). 그래도 민감한 계정은 꼭 필요할 때만, 하나씩 연결하는 걸 권합니다.'),
 ('이 현황판 정보는 정확한가요?', '최근 보도와 사용자 후기를 모아 정리한 참고용이에요. 각 서비스의 정책은 수시로 바뀌니, 중요한 작업은 해당 서비스에서 직접 확인하세요.'),
]

SRC = ('<li><a href="https://byline.network/2026/11/27_2918273/" rel="noopener" target="_blank">바이라인네트워크 — 한 달 새 40만명 쓴 AI 에이전트 피클</a></li>'
       '<li><a href="https://www.yna.co.kr/" rel="noopener" target="_blank">연합뉴스 — 개인용 AI 비서 피클 기능·개인정보 보호 과제</a></li>'
       '<li><a href="https://www.pickle.com/" rel="noopener" target="_blank">Pickle 공식 사이트·도움말</a> — 기능·한도·금고 안내</li>')

P = {
  'url': URL, 'slug': 'pickle-ai-service-status', 'sec': SEC, 'nosafe': True,
  'crumb3': ' › 피클',
  'warn': '이 페이지는 피클(Pickle)과 제휴·무관한 정보 정리 페이지예요. 서비스별 상태는 보도·후기 기준 참고용이며 수시로 바뀝니다.',
  'name': '피클 AI 되는 서비스·막힌 서비스 현황 + 안전 요청문 생성기',
  'h1': '피클 AI, <b>되는 서비스 · 막힌 서비스</b>',
  'lead': '코레일·네이버·통신사까지 — 피클로 되는 것과 막힌 것을 한눈에. 안전한 요청문도 바로 만들어 드려요.',
  'desc': '피클(Pickle) AI 에이전트로 되는 서비스와 막힌 서비스(코레일·네이버·카카오·통신사 등)를 한눈에 정리하고, 결제·확정 안전장치가 들어간 요청문을 바로 만들어 주는 무료 도구. 한도 관리·피클플러스 구분까지.',
  'tool': (CSS + TOOL_HTML, TOOL_JS),
  'body': BODY, 'faq': FAQ, 'src': SRC,
}

if __name__ == '__main__':
    print('wrote', G.page(P))
