#!/usr/bin/env python3
"""무료 MBTI 검사 (/fun/mbti-test.html) — 2027-01-02.
경쟁 확인: 16Personalities(60문항 7단계, 유형+A/T, 지표별 %), 국내 무료 MBTI 사이트(93문항 양자택일·광고 많음),
 네이버 'MBTI 검사' 검색 결과(외부 사이트 연결), 기존 홍라이프 계산기 120문항(현재 다른 사이트).
+10%: 간단 24문항(약 3분)·정밀 60문항(약 8분) 중 고르기, 7단계 응답, 지표별 %와 막대, 자기확신(A)·신중(T),
 16유형 풀이(별명·강점·약점·연애·직업·잘 맞는 유형·인지기능), 경계 지표 안내(50%에 가까우면 두 유형 모두 보여 줌),
 결과 링크 공유·결과 카드 이미지 저장, 지난 결과 기록(이 기기), 문항 중간 저장, 16유형 한눈에 표.
검색어(네이버 2027-01): mbti검사 330,500 / mbti검사무료 167,300 / mbti 111,800 / mbti유형 31,350 / 무료mbti검사 26,830 /
 infp 20,880 / intj 20,300 / mbti궁합 17,780 / mbti테스트 9,760 / mbti간단검사 830."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'hwp'))
import gen_hwp_tools as G
G.DATE = '2027-01-02'

# (축, 방향 +1=앞 글자(E/S/T/J/A) 쪽, 문장, 간단검사 포함)
Q = [
 ('EI', 1, '처음 만난 사람과도 금방 이야기를 시작하는 편이다', 1),
 ('EI', -1, '사람들과 오래 어울리고 나면 혼자 쉬는 시간이 꼭 필요하다', 1),
 ('EI', 1, '주말에 약속이 없으면 누군가에게 먼저 연락해 본다', 1),
 ('EI', -1, '말하기 전에 속으로 한 번 정리한 뒤 말하는 편이다', 1),
 ('EI', 1, '모임에서 분위기를 띄우는 역할을 자주 맡는다', 1),
 ('EI', -1, '여러 사람보다 한두 명과 깊게 이야기하는 게 좋다', 0),
 ('EI', 1, '생각은 말하면서 정리되는 편이다', 0),
 ('EI', -1, '전화보다 메시지가 편하다', 0),
 ('EI', 1, '새로운 동아리·모임에 들어가는 게 설렌다', 0),
 ('EI', -1, '조용한 카페에서 혼자 보내는 시간이 충전이 된다', 0),
 ('EI', 1, '여러 사람 앞에서 발표하는 것이 크게 부담스럽지 않다', 0),
 ('EI', -1, '주목받는 자리보다 뒤에서 돕는 자리가 편하다', 0),
 ('SN', 1, '설명서나 순서대로 따라 하는 방법이 있으면 마음이 놓인다', 1),
 ('SN', -1, '“만약에 ~라면?” 같은 상상을 자주 한다', 1),
 ('SN', 1, '지금 눈앞의 일을 해결하는 게 먼 미래 계획보다 중요하다', 1),
 ('SN', -1, '겉으로 드러난 것보다 숨은 의미나 가능성에 끌린다', 1),
 ('SN', 1, '경험해 본 방법이 새로운 방법보다 믿음직하다', 1),
 ('SN', -1, '대화가 자주 다른 주제로 튀고 연결된다', 0),
 ('SN', 1, '숫자·날짜·사실 같은 구체적인 정보를 잘 기억한다', 0),
 ('SN', -1, '아무도 안 해 본 방식을 시도해 보는 게 재미있다', 0),
 ('SN', 1, '요리할 때 레시피의 계량을 정확히 지키는 편이다', 0),
 ('SN', -1, '책이나 영화를 보면 작가의 의도와 상징을 찾게 된다', 0),
 ('SN', 1, '현실적으로 가능한지 먼저 따진다', 0),
 ('SN', -1, '큰 그림이 보이면 세부는 나중에 채워도 된다고 생각한다', 0),
 ('TF', 1, '결정할 때 감정보다 근거와 논리가 먼저다', 1),
 ('TF', -1, '친구가 고민을 말하면 해결책보다 공감이 먼저 나온다', 1),
 ('TF', 1, '틀린 건 틀렸다고 말해 주는 게 상대를 위한 거라고 생각한다', 1),
 ('TF', -1, '누군가 속상해 보이면 내 기분도 같이 가라앉는다', 1),
 ('TF', 1, '토론에서 이기는 것이 즐겁다', 1),
 ('TF', -1, '규칙보다 그 사람의 사정을 먼저 생각하게 된다', 0),
 ('TF', 1, '칭찬보다 정확한 피드백이 더 고맙다', 0),
 ('TF', -1, '팀에서 갈등이 생기면 분위기를 먼저 풀고 싶다', 0),
 ('TF', 1, '물건을 살 때 성능·가격 비교표를 만들어 본다', 0),
 ('TF', -1, '거절해야 할 때 상대가 상처받을까 봐 오래 고민한다', 0),
 ('TF', 1, '공정함은 모두에게 같은 기준을 적용하는 것이다', 0),
 ('TF', -1, '영화나 드라마를 보다가 잘 운다', 0),
 ('JP', 1, '여행 가기 전에 일정표를 시간대별로 짜 둔다', 1),
 ('JP', -1, '마감 직전에 집중이 가장 잘 된다', 1),
 ('JP', 1, '할 일 목록을 지워 나갈 때 기분이 좋다', 1),
 ('JP', -1, '계획이 바뀌어도 크게 스트레스받지 않는다', 1),
 ('JP', 1, '책상과 방이 정리돼 있어야 마음이 편하다', 1),
 ('JP', -1, '선택지는 끝까지 열어 두는 게 좋다', 0),
 ('JP', 1, '약속 시간보다 일찍 도착하는 편이다', 0),
 ('JP', -1, '그날 기분에 따라 할 일을 정하는 게 좋다', 0),
 ('JP', 1, '일을 시작하면 끝을 내야 다른 일을 할 수 있다', 0),
 ('JP', -1, '여러 일을 동시에 벌여 놓고 왔다 갔다 한다', 0),
 ('JP', 1, '장보기 전에 살 것 목록을 적는다', 0),
 ('JP', -1, '즉흥 여행 제안이 오면 일단 가고 본다', 0),
 ('AT', 1, '실수를 해도 금방 털고 다음으로 넘어간다', 1),
 ('AT', -1, '남들이 나를 어떻게 볼지 자주 신경 쓰인다', 1),
 ('AT', 1, '중요한 일을 앞두고도 잠을 잘 자는 편이다', 1),
 ('AT', -1, '결과가 좋아도 더 잘할 수 있었다는 생각이 든다', 1),
 ('AT', 1, '내 결정에 대체로 자신이 있다', 0),
 ('AT', -1, '기분이 하루에도 여러 번 오르내린다', 0),
 ('AT', 1, '비판을 들어도 크게 흔들리지 않는다', 0),
 ('AT', -1, '작은 일에도 걱정이 꼬리를 문다', 0),
 ('AT', 1, '예상 못 한 일이 생겨도 침착한 편이다', 0),
 ('AT', -1, '칭찬을 들어도 정말인지 의심될 때가 있다', 0),
 ('AT', 1, '지난 선택을 오래 후회하지 않는다', 0),
 ('AT', -1, '완벽하지 않으면 시작하기가 어렵다', 0),
]
QJS = json.dumps([[a, d, t, s] for a, d, t, s in Q], ensure_ascii=False)

TY = {
 'ISTJ': ('청렴결백한 관리자', '약속과 책임을 지키는 믿음직한 사람', ['꼼꼼함과 성실함', '원칙을 지키는 일관성', '맡은 일을 끝까지'], ['변화에 적응이 느린 편', '감정 표현이 서툴 수 있음'], '표현은 적어도 약속을 지키는 것으로 사랑을 보여 줘요.', ['공무원', '회계사', '감사·품질관리', '군인·경찰', '데이터 관리'], ['ESFP', 'ESTP'], 'Si-Te-Fi-Ne'),
 'ISFJ': ('용감한 수호자', '주변 사람을 조용히 챙기는 따뜻한 사람', ['배려와 세심함', '책임감', '좋은 기억력'], ['거절을 잘 못함', '스트레스를 혼자 쌓음'], '상대의 작은 취향까지 기억해 챙겨 주는 연인이에요.', ['간호사', '교사', '사회복지사', '행정·인사', '약사'], ['ESFP', 'ESTP'], 'Si-Fe-Ti-Ne'),
 'INFJ': ('선의의 옹호자', '깊은 통찰로 사람을 이해하는 이상주의자', ['통찰력', '공감과 신념', '글·상담 능력'], ['완벽주의', '갑자기 관계를 정리할 때가 있음'], '깊고 진지한 관계를 원하고, 마음이 통하는 한 사람에게 집중해요.', ['상담가', '작가', '심리학자', '기획자', '교사'], ['ENFP', 'ENTP'], 'Ni-Fe-Ti-Se'),
 'INTJ': ('용의주도한 전략가', '큰 그림을 그리고 계획대로 해내는 전략가', ['분석력과 전략', '독립성', '높은 기준'], ['차갑게 보일 수 있음', '남의 감정을 놓칠 때가 있음'], '말보다 함께 미래를 설계하는 것으로 마음을 보여 줘요.', ['연구원', '개발자', '전략 기획', '변호사', '데이터 과학자'], ['ENFP', 'ENTP'], 'Ni-Te-Fi-Se'),
 'ISTP': ('만능 재주꾼', '손으로 직접 해 보며 문제를 푸는 실용주의자', ['문제 해결력', '침착함', '도구·기계 감각'], ['속마음을 잘 말하지 않음', '계획이 쉽게 바뀜'], '구속보다 각자의 시간을 존중하는 편한 연애를 좋아해요.', ['엔지니어', '정비사', '파일럿', '개발자', '응급구조사'], ['ESTJ', 'ESFJ'], 'Ti-Se-Ni-Fe'),
 'ISFP': ('호기심 많은 예술가', '감각이 섬세하고 지금을 즐기는 예술가', ['미적 감각', '따뜻함과 겸손', '유연함'], ['갈등을 피함', '장기 계획이 약함'], '말보다 작은 선물과 함께하는 시간으로 사랑을 표현해요.', ['디자이너', '작곡가', '사진가', '요리사', '수의사'], ['ESFJ', 'ESTJ'], 'Fi-Se-Ni-Te'),
 'INFP': ('열정적인 중재자', '자기만의 가치와 상상력이 풍부한 이상주의자', ['공감과 진정성', '창의력', '글쓰기'], ['현실 일에 지치기 쉬움', '상처를 오래 간직함'], '영화 같은 사랑을 꿈꾸고, 마음을 다해 상대를 아껴요.', ['작가', '상담가', '일러스트레이터', '교사', '콘텐츠 기획'], ['ENFJ', 'ENTJ'], 'Fi-Ne-Si-Te'),
 'INTP': ('논리적인 사색가', '원리를 파고드는 호기심 많은 사색가', ['논리와 분석', '독창적 아이디어', '객관성'], ['실행이 늦을 때가 있음', '일상 관리가 약함'], '대화가 잘 통하는 사람에게 끌리고, 생각을 나누는 걸 좋아해요.', ['연구원', '프로그래머', '수학자', '철학자', '게임 기획'], ['ENTJ', 'ESTJ'], 'Ti-Ne-Si-Fe'),
 'ESTP': ('모험을 즐기는 사업가', '지금 바로 움직이는 활동가', ['실행력', '순발력', '협상 능력'], ['참을성이 부족할 때가 있음', '위험을 가볍게 봄'], '함께 새로운 경험을 즐기는 활기찬 연애를 좋아해요.', ['영업', '창업가', '경찰·소방', '스포츠', '트레이더'], ['ISFJ', 'ISTJ'], 'Se-Ti-Fe-Ni'),
 'ESFP': ('자유로운 영혼의 연예인', '어디서든 분위기를 밝히는 사람', ['사교성', '긍정 에너지', '센스'], ['계획·저축이 약함', '지루함을 못 참음'], '표현이 풍부하고 기념일·이벤트를 즐겨요.', ['배우·방송인', '이벤트 기획', '서비스업', '여행 가이드', '마케터'], ['ISTJ', 'ISFJ'], 'Se-Fi-Te-Ni'),
 'ENFP': ('재기발랄한 활동가', '아이디어와 열정이 넘치는 사람', ['열정과 창의력', '사람을 북돋는 힘', '호기심'], ['마무리가 약할 때가 있음', '감정 기복'], '설렘과 대화가 중요하고, 연인을 든든하게 응원해요.', ['광고·마케팅', '기자', '교육', '상담', '창업'], ['INFJ', 'INTJ'], 'Ne-Fi-Te-Si'),
 'ENTP': ('뜨거운 논쟁을 즐기는 변론가', '새로운 가능성을 찾는 아이디어 뱅크', ['발상력', '말솜씨', '빠른 학습'], ['반복 업무를 싫어함', '논쟁이 지나칠 때가 있음'], '지적인 자극을 주고받는 연애를 좋아해요.', ['창업가', '변호사', '기획자', '컨설턴트', '발명가'], ['INFJ', 'INTJ'], 'Ne-Ti-Fe-Si'),
 'ESTJ': ('엄격한 관리자', '질서를 세우고 사람을 이끄는 관리자', ['추진력', '조직력', '책임감'], ['융통성이 부족할 때가 있음', '직설적'], '믿음과 안정을 중요하게 여기고, 계획적으로 챙겨요.', ['관리자', '공무원', '금융', '군 간부', '프로젝트 매니저'], ['ISTP', 'INTP'], 'Te-Si-Ne-Fi'),
 'ESFJ': ('사교적인 외교관', '사람을 챙기고 분위기를 맞추는 사람', ['배려', '협동심', '성실함'], ['남의 평가에 예민함', '거절이 어려움'], '다정하고 헌신적이며 함께하는 일상을 소중히 해요.', ['간호사', '교사', '인사·총무', '서비스 매니저', '승무원'], ['ISFP', 'ISTP'], 'Fe-Si-Ne-Ti'),
 'ENFJ': ('정의로운 사회운동가', '사람들의 가능성을 끌어내는 리더', ['리더십', '공감', '설득력'], ['자기 일을 뒤로 미룸', '기대가 커서 실망도 큼'], '상대의 성장을 돕고 관계에 정성을 쏟아요.', ['교사', '코치', '인사·교육', '정치·시민단체', '홍보'], ['INFP', 'ISFP'], 'Fe-Ni-Se-Ti'),
 'ENTJ': ('대담한 통솔자', '목표를 세우고 밀어붙이는 지휘관', ['결단력', '전략', '효율'], ['성급할 때가 있음', '감정을 가볍게 볼 수 있음'], '함께 목표를 이루는 파트너 같은 연애를 원해요.', ['경영자', '변호사', '컨설턴트', '투자', '정책 기획'], ['INFP', 'INTP'], 'Te-Ni-Se-Fi'),
}
TYJS = json.dumps({k: list(v) for k, v in TY.items()}, ensure_ascii=False)

HTML = r'''<section class="card tool mb" id="tool">
<div id="mbStart" class="mb-start">
<div class="mb-steps"><div><svg viewBox="0 0 48 48" width="44" height="44"><rect x="9" y="6" width="30" height="36" rx="5" fill="#E3E6FB"/><rect x="15" y="14" width="18" height="3" rx="1.5" fill="#7C83E6"/><rect x="15" y="22" width="14" height="3" rx="1.5" fill="#A6ACF5"/><circle cx="33" cy="33" r="8" fill="#5157D6"/><path d="M29.5 33l2.5 2.5 4.5-5" stroke="#fff" stroke-width="2.2" fill="none" stroke-linecap="round"/></svg><small>1단계</small><b>솔직하게 답하기</b><span>평소의 나에 가까운 쪽을 7단계로 골라요</span></div><div><svg viewBox="0 0 48 48" width="44" height="44"><rect x="6" y="28" width="7" height="12" rx="2" fill="#A6ACF5"/><rect x="16" y="20" width="7" height="20" rx="2" fill="#7C83E6"/><rect x="26" y="12" width="7" height="28" rx="2" fill="#5157D6"/><rect x="36" y="22" width="7" height="18" rx="2" fill="#E0877B"/></svg><small>2단계</small><b>지표별 결과 보기</b><span>E·I, S·N, T·F, J·P, A·T를 %로</span></div><div><svg viewBox="0 0 48 48" width="44" height="44"><circle cx="24" cy="18" r="9" fill="#E3E6FB"/><circle cx="24" cy="18" r="5" fill="#5157D6"/><path d="M10 42c2-9 8-13 14-13s12 4 14 13" fill="#A6ACF5"/><path d="M34 8l2 4 4 .6-3 2.9.7 4-3.7-2-3.6 2 .7-4-3-2.9 4-.6z" fill="#F2B84B"/></svg><small>3단계</small><b>16유형 풀이</b><span>강점·연애·직업·잘 맞는 유형까지</span></div></div>
 <div class="mb-mode"><button type="button" data-m="q" class="on"><b>간단 검사</b><small>24문항 · 약 3분</small></button><button type="button" data-m="f"><b>정밀 검사</b><small>60문항 · 약 8분</small></button></div>
 <button type="button" class="btn" id="mbGo">검사 시작</button>
 <p class="note" id="mbResume"></p>
 <div id="mbHist" class="mb-hist"></div>
</div>
<div id="mbQ" class="mb-q" hidden>
 <div class="mb-prog"><i id="mbBar"></i></div><p class="mb-pn" id="mbPn"></p>
 <div id="mbList"></div>
 <div class="mb-nav"><button type="button" class="btn ghost" id="mbPrev">← 이전</button><button type="button" class="btn" id="mbNext">다음 →</button></div>
</div>
<div id="mbR" hidden></div>
<p class="note">MBTI®는 The Myers-Briggs Company의 등록상표예요. 이 검사는 같은 이론(융의 심리유형론)을 바탕으로 홍라이프가 만든 문항이라 공식 검사와 결과가 다를 수 있어요. 답은 이 기기 안에만 저장돼요.</p>
<style>
.mb-steps{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:12px}
.mb-steps div{border:1px solid #E5E8F3;border-radius:14px;padding:12px;background:linear-gradient(180deg,#F7F8FF,#fff);display:flex;flex-direction:column;gap:2px}
.mb-steps small{font-size:11px;color:#5157D6;background:#EEF0FF;border-radius:999px;padding:1px 8px;align-self:flex-start;margin-top:6px}
.mb-steps b{font-size:14.5px;font-weight:500}.mb-steps span{font-size:12.5px;color:#6B7192;line-height:1.45}
.mb-prog{position:sticky;top:64px;z-index:3}
.mb-it{transition:opacity .25s}.mb-it.dim{opacity:.38}.mb-it.cur p{font-size:16.5px;font-weight:500}
.mb-it.done p{color:#6B7192}
@media(max-width:560px){.mb-steps{grid-template-columns:1fr}.mb-steps div{flex-direction:row;align-items:center;flex-wrap:wrap;column-gap:10px}.mb-steps svg{flex:none}.mb-steps small{margin-top:0}.mb-steps span{flex-basis:100%}}
.mb-mode{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.mb-mode button{border:1.5px solid #DCDFF3;background:#fff;border-radius:14px;padding:12px;cursor:pointer;font:inherit;text-align:left}
.mb-mode button b{display:block;font-size:15.5px;font-weight:500}.mb-mode button small{color:#6B7192;font-size:12.5px}
.mb-mode button.on{border-color:#5157D6;background:#F2F3FF}
#mbGo{margin-top:10px}
.mb-hist{margin-top:10px;display:flex;gap:6px;flex-wrap:wrap}
.mb-hist a{font-size:12.5px;padding:4px 10px;border-radius:999px;border:1px solid #E1E4F5;background:#fff;color:#3C45C8;text-decoration:none}
.mb-prog{height:6px;border-radius:4px;background:#E7E9F7;overflow:hidden}.mb-prog i{display:block;height:100%;background:#5157D6;width:0;transition:width .3s}
.mb-pn{font-size:12.5px;color:#6B7192;margin:6px 0 4px}
.mb-it{padding:14px 0;border-bottom:1px solid #EEF0F6}
.mb-it p{margin:0 0 10px;font-size:15.5px;line-height:1.5;text-align:center;color:#191F28}
.mb-sc{display:flex;align-items:center;justify-content:center;gap:clamp(4px,1.6vw,10px)}
.mb-sc small{font-size:11.5px;color:#6B7192;width:40px;text-align:center;line-height:1.2}
.mb-sc button{border-radius:50%;border:2px solid #C9CDF7;background:#fff;cursor:pointer;padding:0;flex:none}
.mb-sc button:nth-child(2){width:40px;height:40px;border-color:#8C92EC}.mb-sc button:nth-child(3){width:34px;height:34px;border-color:#A6ACF5}.mb-sc button:nth-child(4){width:28px;height:28px}
.mb-sc button:nth-child(5){width:24px;height:24px;border-color:#D5D7E6}.mb-sc button:nth-child(6){width:28px;height:28px;border-color:#F3C6C0}.mb-sc button:nth-child(7){width:34px;height:34px;border-color:#ECA79E}.mb-sc button:nth-child(8){width:40px;height:40px;border-color:#E0877B}
.mb-sc button.on{background:#5157D6;border-color:#5157D6}.mb-sc button.on.n{background:#D9705F;border-color:#D9705F}
.mb-it.miss p{color:#C8463D}
.mb-lg{display:none;justify-content:space-between;font-size:11.5px;color:#6B7192;margin:6px 4px 0}
.mb-nav{display:flex;justify-content:space-between;margin-top:14px}
.mb-hero{text-align:center;padding:18px 12px;border-radius:18px;background:linear-gradient(135deg,#EEF0FF,#EAF3FD)}
.mb-hero small{font-size:13px;color:#6B7192}
.mb-hero h3{margin:4px 0;font-size:34px;font-weight:500;letter-spacing:2px;color:#2F33A6}
.mb-hero p{margin:0;font-size:15px;color:#2B3160}
.mb-ax{margin-top:14px;display:grid;gap:10px}
.mb-ax div{font-size:13px;color:#4E5968}
.mb-ax .l{display:flex;justify-content:space-between}.mb-ax .l b{font-weight:500;color:#191F28}
.mb-ax i{display:block;height:10px;border-radius:6px;background:#E7E9F7;position:relative;overflow:hidden;margin-top:4px}
.mb-ax i u{position:absolute;top:0;bottom:0;background:#8C92EC;border-radius:6px}
.mb-card{margin-top:12px;border:1px solid #E5E8F3;border-radius:14px;padding:12px 14px;background:#fff}
.mb-card h4{margin:0 0 6px;font-size:15px;font-weight:500}
.mb-card p,.mb-card li{font-size:14px;line-height:1.65;color:#333}
.mb-card ul{margin:0;padding-left:18px}
.mb-tags{display:flex;gap:6px;flex-wrap:wrap}.mb-tags span,.mb-tags a{font-size:13px;padding:4px 10px;border-radius:999px;background:#F4F5FC;color:#3C45C8;text-decoration:none}
.mb-act{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
.mb-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:8px}
.mb-grid a{display:block;border:1px solid #E5E8F3;border-radius:12px;padding:8px;text-align:center;text-decoration:none;color:#191F28;background:#fff;font-size:12px;line-height:1.35}
.mb-grid a b{display:block;font-size:15px;font-weight:500;color:#3C45C8}.mb-grid a.me{border-color:#5157D6;background:#F2F3FF}
@media(max-width:560px){.mb-grid{grid-template-columns:repeat(2,1fr)}.mb-hero h3{font-size:30px}.mb-sc small{display:none}.mb-lg{display:flex}}
</style>
</section>'''

JS = r'''<script>
(function(){var $=HL.$,$$=HL.$$,esc=HL.esc;
var Q=''' + QJS + r''',TY=''' + TYJS + r''';
var AX={EI:['E','I','외향','내향'],SN:['S','N','감각','직관'],TF:['T','F','사고','감정'],JP:['J','P','판단','인식'],AT:['A','T','자기확신','신중']};
var MODE='q',IDX=[],ANS={},PG=0,PER=6;
function load(){var s=HL.store.get('mb:run',null);return s}
function idx(m){var o=[];Q.forEach(function(q,i){if(m==='f'||q[3])o.push(i)});var r=[],k=0;var by={};o.forEach(function(i){(by[Q[i][0]]=by[Q[i][0]]||[]).push(i)});var ks=Object.keys(by);while(r.length<o.length){ks.forEach(function(a){if(by[a][k]!=null)r.push(by[a][k])});k++}return r}
function start(m,keep){MODE=m;IDX=idx(m);if(!keep){ANS={};PG=0}$('#mbStart').hidden=true;$('#mbR').hidden=true;$('#mbQ').hidden=false;page()}
function focus(){var f=false;$$('.mb-it').forEach(function(x){var a=ANS[+x.dataset.i]!=null;x.classList.toggle('done',a);var c=!a&&!f;if(c)f=true;x.classList.toggle('cur',c);x.classList.toggle('dim',!a&&!c)})}
function page(){var n=Math.ceil(IDX.length/PER),ids=IDX.slice(PG*PER,PG*PER+PER);
 $('#mbPn').textContent=(PG+1)+' / '+n+' 페이지 · '+Object.keys(ANS).length+' / '+IDX.length+'문항';$('#mbBar').style.width=(Object.keys(ANS).length/IDX.length*100)+'%';
 $('#mbList').innerHTML=ids.map(function(i){var v=ANS[i];return '<div class="mb-it" data-i="'+i+'"><p>'+esc(Q[i][2])+'</p><div class="mb-sc"><small>그렇다</small>'+[3,2,1,0,-1,-2,-3].map(function(x){return '<button type="button" data-v="'+x+'" aria-label="'+(x>0?'그렇다 '+x:x<0?'아니다 '+(-x):'중간')+'" class="'+(v===x?'on'+(x<0?' n':''):'')+'"></button>'}).join('')+'<small>아니다</small></div><div class="mb-lg"><span>← 그렇다</span><span>아니다 →</span></div></div>'}).join('');
 focus();$('#mbPrev').style.visibility=PG?'visible':'hidden';$('#mbNext').textContent=PG===n-1?'결과 보기':'다음 →';HL.store.set('mb:run',{m:MODE,a:ANS,p:PG})}
$('#mbList').onclick=function(e){var b=e.target.closest('[data-v]');if(!b)return;var it=b.closest('.mb-it'),i=+it.dataset.i,v=+b.dataset.v;ANS[i]=v;it.classList.remove('miss');
 it.querySelectorAll('button').forEach(function(x){x.className=x===b?'on'+(v<0?' n':''):''});$('#mbBar').style.width=(Object.keys(ANS).length/IDX.length*100)+'%';
 $('#mbPn').textContent=$('#mbPn').textContent.replace(/· \d+ \//,'· '+Object.keys(ANS).length+' /');HL.store.set('mb:run',{m:MODE,a:ANS,p:PG});focus();
 var nx=it.nextElementSibling;if(nx&&ANS[+nx.dataset.i]==null)setTimeout(function(){nx.scrollIntoView({behavior:'smooth',block:'center'})},150)};
$('#mbNext').onclick=function(){var ids=IDX.slice(PG*PER,PG*PER+PER),miss=ids.filter(function(i){return ANS[i]==null});
 if(miss.length){$$('.mb-it').forEach(function(x){if(ANS[+x.dataset.i]==null)x.classList.add('miss')});HL.toast('아직 안 고른 문항이 '+miss.length+'개 있어요');var f=$('.mb-it.miss');if(f)f.scrollIntoView({behavior:'smooth',block:'center'});return}
 if(PG<Math.ceil(IDX.length/PER)-1){PG++;page();$('#tool').scrollIntoView({behavior:'smooth',block:'start'})}else finish()};
$('#mbPrev').onclick=function(){if(PG){PG--;page()}};
function score(){var s={};Object.keys(AX).forEach(function(a){s[a]=[0,0]});IDX.forEach(function(i){var q=Q[i],v=ANS[i]||0;s[q[0]][0]+=v*q[1];s[q[0]][1]+=3});var p={};Object.keys(s).forEach(function(a){p[a]=Math.round(50+s[a][0]/s[a][1]*50)});return p}
function code(p){return (p.EI>=50?'E':'I')+(p.SN>=50?'S':'N')+(p.TF>=50?'T':'F')+(p.JP>=50?'J':'P')}
function finish(){var p=score(),c=code(p),t=c+'-'+(p.AT>=50?'A':'T');var H=HL.store.get('mb:hist',[]);H.unshift({t:t,p:p,d:HL.ymd(HL.today()),m:MODE});HL.store.set('mb:hist',H.slice(0,10));HL.store.set('mb:run',null);
 var q='?r='+t+'&p='+['EI','SN','TF','JP','AT'].map(function(a){return p[a]}).join('.');history.replaceState(null,'',location.pathname+q);show(p,t)}
function show(p,t){var c=t.slice(0,4),T=TY[c];$('#mbStart').hidden=true;$('#mbQ').hidden=true;var R=$('#mbR');R.hidden=false;
 var near=Object.keys(AX).filter(function(a){return a!=='AT'&&Math.abs(p[a]-50)<=6});
 var alt=near.map(function(a){var j='EISNTFJP'.indexOf(AX[a][0])/2;var arr=c.split('');arr[['EI','SN','TF','JP'].indexOf(a)]=(c.indexOf(AX[a][0])>=0?AX[a][1]:AX[a][0]);return arr.join('')});
 R.innerHTML='<div class="mb-hero"><small>나의 성격 유형</small><h3>'+t+'</h3><p><b>'+T[0]+'</b> — '+T[1]+'</p></div>'
 +'<div class="mb-ax">'+Object.keys(AX).map(function(a){var v=p[a],A=AX[a],l=v>=50;return '<div><div class="l"><span>'+A[2]+'('+A[0]+') '+(l?'<b>'+v+'%</b>':v+'%')+'</span><span>'+(l?(100-v)+'%':'<b>'+(100-v)+'%</b>')+' '+A[3]+'('+A[1]+')</span></div><i><u style="'+(l?'left:0;width:'+v+'%':'right:0;width:'+(100-v)+'%')+'"></u></i></div>'}).join('')+'</div>'
 +(alt.length?'<p class="note" style="margin-top:8px">'+near.map(function(a){return AX[a][2]+'·'+AX[a][3]}).join(', ')+' 지표가 50%에 가까워요. <b>'+alt.join(', ')+'</b> 유형 풀이도 함께 읽어 보세요.</p>':'')
 +'<div class="mb-card"><h4>강점</h4><ul>'+T[2].map(function(x){return '<li>'+x+'</li>'}).join('')+'</ul></div>'
 +'<div class="mb-card"><h4>조심할 점</h4><ul>'+T[3].map(function(x){return '<li>'+x+'</li>'}).join('')+'</ul></div>'
 +'<div class="mb-card"><h4>연애 스타일</h4><p>'+T[4]+'</p></div>'
 +'<div class="mb-card"><h4>잘 맞는 직업</h4><div class="mb-tags">'+T[5].map(function(x){return '<span>'+x+'</span>'}).join('')+'</div></div>'
 +'<div class="mb-card"><h4>잘 맞는 유형</h4><div class="mb-tags">'+T[6].map(function(x){return '<a href="/fun/mbti-test.html?r='+x+'-A#mbR">'+x+' '+TY[x][0]+'</a>'}).join('')+'</div><p class="note" style="margin-top:6px">인지기능 순서: '+T[7]+' · 자기확신(A)은 스트레스에 덜 흔들리고, 신중(T)은 더 꼼꼼히 돌아보는 편이에요.</p></div>'
 +'<div class="mb-act"><button type="button" class="btn" id="mbShare">결과 링크 복사</button><button type="button" class="btn ghost" id="mbImg">결과 카드 저장</button><button type="button" class="btn ghost" id="mbAgain">다시 검사</button></div>'
 +'<div class="mb-card"><h4>16가지 유형 한눈에</h4><div class="mb-grid">'+Object.keys(TY).map(function(k){return '<a href="?r='+k+'-A" class="'+(k===c?'me':'')+'"><b>'+k+'</b>'+TY[k][0]+'</a>'}).join('')+'</div></div>';
 $('#mbShare').onclick=function(){var u=location.origin+location.pathname+'?r='+t+'&p='+['EI','SN','TF','JP','AT'].map(function(a){return p[a]}).join('.');(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){HL.toast('링크를 복사했어요')}).catch(function(){prompt('링크',u)})};
 $('#mbAgain').onclick=function(){history.replaceState(null,'',location.pathname);R.hidden=true;$('#mbStart').hidden=false;hist()};
 $('#mbImg').onclick=function(){var cv=document.createElement('canvas'),W=1080,H=1080;cv.width=W;cv.height=H;var x=cv.getContext('2d');var g=x.createLinearGradient(0,0,W,H);g.addColorStop(0,'#EEF0FF');g.addColorStop(1,'#E3EEFD');x.fillStyle=g;x.fillRect(0,0,W,H);
  x.fillStyle='#6B7192';x.font='40px sans-serif';x.textAlign='center';x.fillText('나의 성격 유형',W/2,170);x.fillStyle='#2F33A6';x.font='500 170px sans-serif';x.fillText(t,W/2,360);x.fillStyle='#2B3160';x.font='52px sans-serif';x.fillText(T[0],W/2,450);
  Object.keys(AX).forEach(function(a,i){var v=p[a],A=AX[a],y=560+i*92,l=v>=50;x.fillStyle='#4E5968';x.font='34px sans-serif';x.textAlign='left';x.fillText(A[2]+' '+A[0]+' '+(l?v:100-v)+'%',110,y);x.textAlign='right';x.fillText((l?100-v:v)+'% '+A[1]+' '+A[3],W-110,y);
   x.fillStyle='#DDE0F8';x.fillRect(110,y+16,W-220,22);x.fillStyle='#7C83E6';if(l)x.fillRect(110,y+16,(W-220)*v/100,22);else x.fillRect(110+(W-220)*v/100,y+16,(W-220)*(100-v)/100,22)});
  x.textAlign='center';x.fillStyle='#6B7192';x.font='32px sans-serif';x.fillText('honglife.co.kr · 무료 MBTI 검사',W/2,1020);
  var a=document.createElement('a');a.download='mbti-'+t+'.png';a.href=cv.toDataURL('image/png');a.click()};
 R.scrollIntoView({behavior:'smooth',block:'start'})}
function hist(){var H=HL.store.get('mb:hist',[]);$('#mbHist').innerHTML=H.length?'<span class="note" style="margin-right:4px">지난 결과</span>'+H.slice(0,5).map(function(h){return '<a href="?r='+h.t+'&p='+['EI','SN','TF','JP','AT'].map(function(a){return h.p[a]}).join('.')+'">'+h.d.slice(5)+' '+h.t+'</a>'}).join(''):'';
 var r=load();$('#mbResume').innerHTML=r&&Object.keys(r.a||{}).length?'하던 검사가 있어요 ('+Object.keys(r.a).length+'문항) — <a href="#" id="mbCont">이어서 하기</a>':'';var c=$('#mbCont');if(c)c.onclick=function(e){e.preventDefault();ANS=r.a;PG=r.p||0;start(r.m,true)}}
$$('.mb-mode button').forEach(function(b){b.onclick=function(){MODE=b.dataset.m;$$('.mb-mode button').forEach(function(x){x.classList.toggle('on',x===b)})}});
$('#mbGo').onclick=function(){start(MODE)};
var u=new URLSearchParams(location.search),rr=(u.get('r')||'').toUpperCase();
if(/^[EI][SN][TF][JP]-[AT]$/.test(rr)){var pp=(u.get('p')||'').split('.').map(Number),p={};['EI','SN','TF','JP','AT'].forEach(function(a,i){var d=AX[a],want=rr.replace('-','').indexOf(d[0])>=0;p[a]=pp.length===5&&!isNaN(pp[i])?pp[i]:(want?72:28)});show(p,rr)}else hist();
})();
</script>'''


def T(*rows):
    return ('<div class="scroll"><table class="t"><thead><tr>' + ''.join(f'<th>{c}</th>' for c in rows[0]) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows[1:]) + '</tbody></table></div>')


TYPES_T = T(('유형', '별명', '한 줄', '잘 맞는 유형'), *[(k, v[0], v[1], ', '.join(v[6])) for k, v in TY.items()])
GROUPS = [('분석가형 (NT)', 'INTJ·INTP·ENTJ·ENTP', '논리와 원리를 좋아하고 새로운 아이디어로 문제를 푸는 유형이에요. 토론과 전략, 연구·개발 분야에서 힘을 내요.'),
          ('외교관형 (NF)', 'INFJ·INFP·ENFJ·ENFP', '사람과 가치, 의미를 중요하게 여겨요. 공감 능력이 높아 상담·교육·창작 분야와 잘 맞아요.'),
          ('관리자형 (SJ)', 'ISTJ·ISFJ·ESTJ·ESFJ', '책임감과 질서를 중시하고 약속을 잘 지켜요. 조직을 안정적으로 꾸리는 행정·관리 분야에 강해요.'),
          ('탐험가형 (SP)', 'ISTP·ISFP·ESTP·ESFP', '지금 이 순간을 즐기고 손으로 직접 해 보며 배워요. 순발력과 감각이 필요한 일에서 빛나요.')]

BODY = [
    ('무료 MBTI 검사 하는 법', '<p>검사는 <b>간단 검사(24문항, 약 3분)</b>와 <b>정밀 검사(60문항, 약 8분)</b> 중에서 골라요. 문장마다 나와 얼마나 비슷한지 7단계 원으로 고르면 되고, 왼쪽으로 갈수록 “그렇다”, 오른쪽으로 갈수록 “아니다”예요. 한 페이지에 6문항씩 나오고, 고르면 다음 문항으로 저절로 내려가요. 중간에 창을 닫아도 답이 저장돼서 ‘이어서 하기’로 계속할 수 있어요.</p>'
     '<p>정답은 없어요. “이래야 한다”보다 “평소에 실제로 이렇다”를 고르면 결과가 정확해져요. 중간(가운데 원)은 정말 반반일 때만 고르세요. 가운데를 많이 고르면 지표가 50%에 몰려 유형이 흐려져요.</p>'),
    ('결과 읽는 법 — 지표별 퍼센트', '<p>결과에는 네 글자 유형(예: INFP)과 자기확신(A)·신중(T)을 붙인 다섯 번째 글자(예: INFP-T)가 나와요. 아래 막대는 외향–내향, 감각–직관, 사고–감정, 판단–인식, 자기확신–신중 다섯 지표에서 어느 쪽으로 얼마나 기울었는지를 %로 보여 줘요.</p>'
     '<p>어느 지표가 <b>50%에 가까우면</b>(44~56%) 두 성향을 비슷하게 쓰는 균형형이라 유형이 바뀌어 나올 수 있어요. 이럴 때는 결과 화면에 옆 유형 이름이 함께 나오니 두 유형 풀이를 모두 읽어 보고 더 나와 비슷한 쪽을 고르면 돼요. 같은 사람도 그날의 기분, 일·학교 환경에 따라 결과가 조금씩 달라질 수 있어요.</p>'),
    ('MBTI 4가지 지표', '<ul><li><b>외향(E) – 내향(I)</b>: 에너지를 어디서 얻나요? 사람들과 어울리며 충전하면 E, 혼자만의 시간에 충전하면 I예요.</li>'
     '<li><b>감각(S) – 직관(N)</b>: 정보를 어떻게 받아들이나요? 눈앞의 사실과 경험을 믿으면 S, 가능성과 숨은 의미를 먼저 보면 N이에요.</li>'
     '<li><b>사고(T) – 감정(F)</b>: 결정을 어떻게 하나요? 논리와 원칙을 먼저 보면 T, 사람과 관계, 가치를 먼저 보면 F예요.</li>'
     '<li><b>판단(J) – 인식(P)</b>: 생활을 어떻게 꾸리나요? 계획하고 정해 두는 걸 좋아하면 J, 열어 두고 상황에 맞추는 걸 좋아하면 P예요.</li></ul>'
     '<p>다섯 번째 <b>자기확신(A) – 신중(T)</b>은 MBTI 원래 이론에는 없고, 스트레스와 자기 평가를 얼마나 편하게 받아들이는지를 보는 보조 지표예요. A는 실수에 덜 흔들리고, T는 더 꼼꼼히 돌아보며 발전하려는 편이에요.</p>'),
    ('16가지 MBTI 유형 한눈에', '<p>16유형의 별명과 한 줄 특징, 잘 맞는다고 알려진 유형이에요. 결과 화면 아래 ‘16가지 유형 한눈에’에서 유형을 누르면 그 유형의 풀이를 바로 볼 수 있어요.</p>' + TYPES_T),
    ('16가지 유형별 특징 자세히', ''.join(f'<p><b>{k} · {v[0]}</b> — {v[1]}이에요. 강점: {", ".join(v[2])}. 조심할 점: {", ".join(v[3])}. {v[4]} {", ".join(v[5][:3])} 같은 일과 잘 맞고, {" · ".join(v[6])} 유형과 잘 어울린다고 알려져 있어요.</p>' for k, v in TY.items())),
    ('MBTI는 어디서 나왔나요', '<p>MBTI는 스위스 정신의학자 칼 융이 1921년 『심리유형』에서 말한 외향·내향, 감각·직관, 사고·감정의 개념을 바탕으로, 미국의 캐서린 브릭스와 딸 이사벨 마이어스가 판단·인식 지표를 더해 만든 성격 유형 지표예요. 1940년대부터 개발돼 지금은 전 세계에서 진로 상담, 팀 빌딩, 자기 이해에 쓰이고 있어요. 한국에서는 2020년 무렵부터 자기소개나 대화 주제로 MBTI를 묻는 문화가 크게 퍼졌어요.</p>'),
    ('MBTI 4가지 기질 그룹', ''.join(f'<p><b>{a}</b> — {b}. {c}</p>' for a, b, c in GROUPS)),
    ('INFP·INTJ 등 많이 찾는 유형', '<p><b>INFP</b>(열정적인 중재자)는 자기만의 가치와 상상력이 풍부하고 공감 능력이 높아 작가·상담가·콘텐츠 기획 같은 일에 잘 맞아요. 갈등을 싫어하고 상처를 오래 간직하는 편이라, 마음을 솔직하게 나눌 수 있는 사람과 잘 어울려요. <b>INTJ</b>(용의주도한 전략가)는 큰 그림을 그리고 계획대로 실행하는 힘이 강해 연구·개발·전략 기획에서 빛나요. 감정 표현이 적어 차갑게 보일 수 있지만, 믿는 사람에게는 깊은 신뢰를 줘요.</p>'
     '<p><b>ENFP</b>(재기발랄한 활동가)는 아이디어와 열정이 넘쳐 주변을 북돋고, <b>ISTJ</b>(청렴결백한 관리자)는 약속과 원칙을 지키는 믿음직함이 강점이에요. <b>ESTJ</b>는 조직을 이끄는 추진력, <b>ISFJ</b>는 사람을 조용히 챙기는 세심함으로 알려져 있어요.</p>'),
    ('MBTI 궁합은 어떻게 볼까', '<p>흔히 “잘 맞는 유형”은 인지기능의 주기능과 보조기능이 서로 보완되는 짝을 말해요. 예를 들어 INFP(Fi-Ne)와 ENFJ(Fe-Ni)는 감정을 다루는 방식이 서로를 채워 준다고 봐요. 하지만 같은 유형끼리도 잘 지내고, 보완 유형끼리도 다툴 수 있어요. 궁합표는 대화의 재미로 보고, 서로 다른 점을 이해하는 힌트로 쓰면 좋아요.</p>'),
    ('결과 공유하기', '<p>‘결과 링크 복사’를 누르면 내 유형과 지표 퍼센트가 담긴 링크가 복사돼요. 친구에게 보내면 같은 결과 화면이 열려요. ‘결과 카드 저장’은 유형과 지표 막대가 그려진 정사각형 그림(1080×1080)을 휴대폰에 저장해서 인스타그램·카톡 프로필에 올리기 좋아요. 지난 결과는 이 기기에 최근 10개까지 남아서 시간이 지나 다시 검사했을 때 비교해 볼 수 있어요.</p>'),
    ('MBTI 검사를 볼 때 알아 둘 점', '<ul><li>MBTI는 사람을 좋고 나쁨으로 나누는 검사가 아니라 선호하는 방식을 보는 도구예요.</li><li>무료 온라인 검사는 공식 검사(MBTI Form M·Q)와 문항·채점이 달라 결과가 다를 수 있어요.</li><li>진로·채용처럼 중요한 결정에는 공인된 전문가 검사와 상담을 함께 받아 보세요.</li><li>유형은 고정된 꼬리표가 아니에요. 나이와 환경에 따라 선호가 바뀌기도 해요.</li></ul>'),
    ('간단 검사와 정밀 검사 차이', '<p>간단 검사는 지표마다 4~5문항씩, 정밀 검사는 지표마다 12문항씩 물어봐요. 문항이 많을수록 한두 문항의 답에 결과가 휘둘리지 않아 더 안정적이에요. 처음엔 간단 검사로 유형을 확인하고, 경계 지표가 나오면 정밀 검사로 다시 해 보는 방법을 추천해요. 두 검사 모두 각 지표마다 “그렇다”가 앞 글자 쪽인 문항과 뒤 글자 쪽인 문항을 섞어, 한쪽으로만 답하는 습관이 결과에 덜 들어가게 만들었어요.</p>'),
]

FAQ = [
    ('MBTI 검사는 무료예요?', '네, 회원가입 없이 무료예요. 간단 24문항·정밀 60문항 중 골라서 볼 수 있어요.'),
    ('MBTI 간단 검사는 몇 분 걸려요?', '간단 검사는 24문항으로 약 3분, 정밀 검사는 60문항으로 약 8분 걸려요.'),
    ('공식 MBTI 검사와 같은 결과예요?', '아니요. 같은 이론을 바탕으로 만든 자체 문항이라 공식 검사와 다를 수 있어요.'),
    ('INFP-T처럼 뒤에 붙는 A·T는 뭐예요?', '자기확신(A)과 신중(T)을 보는 보조 지표예요. 스트레스와 자기 평가를 얼마나 편하게 받아들이는지 봐요.'),
    ('결과가 할 때마다 달라요.', '50%에 가까운 지표가 있으면 바뀌어 나올 수 있어요. 결과 화면에 함께 나오는 옆 유형 풀이도 읽어 보세요.'),
    ('중간에 그만두면 처음부터 다시 해야 해요?', '아니요. 답이 이 기기에 저장돼서 ‘이어서 하기’로 계속할 수 있어요.'),
    ('결과를 친구에게 보낼 수 있어요?', '‘결과 링크 복사’로 링크를 보내거나 ‘결과 카드 저장’으로 그림을 저장해 보낼 수 있어요.'),
    ('MBTI 유형은 모두 몇 개예요?', '4가지 지표의 조합으로 16가지 유형이 있어요.'),
    ('MBTI 궁합도 볼 수 있어요?', '결과 화면의 ‘잘 맞는 유형’에서 보완이 잘 되는 유형을 볼 수 있어요.'),
    ('내 답이 다른 곳으로 보내져요?', '아니요. 답과 결과는 이 기기 브라우저에만 저장돼요.'),
    ('아이도 할 수 있어요?', '문항이 어른 생활 기준이라 중학생 이상에게 맞아요.'),
]

P = dict(slug='mbti-test', url='/fun/mbti-test.html', sec=('게임·테스트·운세', '/fun/'), crumb3=' › MBTI 검사', nosafe=True, warn='',
         name='MBTI 검사 무료 — 간단 24문항·정밀 60문항, 16유형 풀이',
         h1='무료 <b>MBTI 검사</b>',
         lead='간단 검사(24문항·3분)나 정밀 검사(60문항·8분)로 내 MBTI 유형을 알아봐요. 지표별 퍼센트, 자기확신(A)·신중(T), 16유형 풀이(강점·연애·직업·잘 맞는 유형)까지 무료로, 결과 링크와 카드 그림으로 공유할 수 있어요.',
         desc='회원가입 없는 무료 MBTI 검사. 간단 24문항·정밀 60문항 7단계 응답, E/I·S/N·T/F·J/P 지표별 퍼센트와 A/T, 16가지 유형 풀이(강점·약점·연애·직업·궁합), 결과 링크·카드 저장, 이어서 하기.',
         tool=(HTML, JS),
         rel=('<section class="card rel"><h2>함께 해 보면 좋은 것</h2><ul>'
              '<li><a href="/saju/star-today.html"><b>별자리 운세</b><span>12별자리 오늘 운세·궁합</span></a></li>'
              '<li><a href="/saju/tti-today.html"><b>띠별 운세</b><span>12띠·년생별 오늘 운세</span></a></li>'
              '<li><a href="/saju/newyear-2027.html"><b>2027 신년운세</b><span>총운·월별 운세·삼재</span></a></li>'
              '<li><a href="/life/color-test.html"><b>색 테스트</b><span>색 구분 능력 테스트</span></a></li></ul></section>'),
         body=BODY, faq=FAQ,
         src='<li>이론: C. G. Jung 『심리유형』, Myers·Briggs 유형 지표의 4가지 선호 지표</li><li>문항: 홍라이프 자체 제작 60문항(지표마다 정·역 문항 반반)</li><li>MBTI®는 The Myers-Briggs Company의 등록상표</li>')

if __name__ == '__main__':
    print('wrote', G.page(P))
