# 새 도구 백로그 (검은망고 웹서비스 분석 → 우리 사이트에 없는 것, 2026-12-10)
하루 1개씩(제대로) 위에서부터 만든다. 만들면 [x] 표시하고 날짜·주소를 적는다.
규칙: 우리 디자인(남색 #14286A·블루 #3182F6·바이올렛 #4F46E5/#7C3AED), 브라우저 안에서만 동작(서버 없음),
도구 + 검색어별 설명 섹션 + 롱테일 FAQ + 구조화 데이터, 유입 많은 기존 페이지에서 내부 링크,
patch_site.py MOVED 등록(목록·검색·사이트맵), PC·휴대폰 잘림 검사, 배포 확인, 서치 콘솔 색인 요청.
템플릿: build/newpages/money_apps.py (온라인 메모장 머리·바닥 재사용)

## 1일차
- [x] 칼퇴 타이머 — 출근 시각·근무시간 → 퇴근까지 남은 시간 초 단위, 점심 제외, 야근 수당 미리보기 (/life/leave-timer.html) — 2026-12-11 완료 "칼퇴시계" https://honglife.co.kr/life/leave-timer.html
<!-- 2026-12-12 사용자 승인: 해외 사이트가 못 하는 '한국 전용' 도구를 먼저 (10곳 분석 실행 목록 7번, Kitshelf 참고). 이름은 '~계산기' 대신 실제 검색 표현으로. -->
- [x] 이름 궁합 (획수) — 두 사람 이름 한글 획수로 궁합 점수, 재미용 표시, 결과 카드 저장 (/test/name-match.html) — 2026-12-12 완료 "콩닥궁합" https://honglife.co.kr/test/name-match.html
- [x] 띠 궁합 — 두 사람 출생 연도 → 띠·삼합·원진 설명표, 재미용 표시 (/calendar/tti-match.html) — 2026-12-13 완료 "띠짝꿍" https://honglife.co.kr/calendar/tti-match.html
- [x] 예비군 몇 년차 확인 — 전역 연도 → 올해 예비군 년차·훈련 종류·민방위 전환 해 (/calendar/reserve-year.html) — 2026-12-14 완료 "예비군콕" https://honglife.co.kr/calendar/reserve-year.html
- [ ] 전세 등기부 위험 확인 — 집값·근저당·보증금 넣으면 깡통전세 위험 비율, 등기부 볼 곳 체크리스트 (법률 자문 아님) (/life/jeonse-risk.html)
- [ ] 사자성어 뜻 찾기·퀴즈 — 많이 쓰는 사자성어 300개 뜻·예문 검색 + 10문제 퀴즈 (/study/idiom.html)
- [ ] 속담 뜻 찾기 — 많이 쓰는 속담 300개 뜻·비슷한 말 검색 + 빈칸 퀴즈 (/study/proverb.html)
- [ ] 이상형 월드컵 만들기 — 사진·글자 16/32강 직접 만들기, 링크로 공유(해시), 결과 카드 저장 (/life/worldcup-maker.html)
- [ ] 커미션 가격표 만들기 — 그림·영상 외주 단가표 이미지 + 플랫폼 수수료·원천세 3.3% 실수령 계산 (/design/commission-price.html)
- [x] 공정 추첨기 — 2026-12-25 완료 "콕추첨" https://honglife.co.kr/text/fair-draw.html (검은망고 HMAC Picker 분석: 댓글 붙여넣기·거르기·결과 이미지·검증 탭·라이브 연출)
- [ ] 취미 찾기 테스트 — 12문항 → 나에게 맞는 취미 5개 + 시작 비용·준비물 (/test/hobby-finder.html)
## 2일차
- [ ] 바른 자세 알림 — 카메라로 기준 자세 저장, 고개가 내려가면 알림(기기 안에서만) (/life/posture-alert.html)
- [ ] 운동 모임 코트 대기열 — 배드민턴·탁구·풋살 순서·코트 배정·차례 알림 (/life/court-queue.html)
- [ ] 가게 홍보 이미지 만들기 — 메뉴·가격·영업시간 → 인스타 정사각 홍보 이미지 + 게시글 문구 (/shop/promo-card.html)
- [ ] CSV·엑셀 차트 만들기 — 붙여넣기 → 막대·선·원·도넛·영역 등 차트 PNG·SVG (/convert/csv-chart.html)
- [ ] 카드 해외결제 실제 금액 계산 — 환율 + 브랜드 수수료 + 해외서비스 수수료 + DCC 비교 (/life/card-overseas-fee.html)
## 3일차
- [ ] 월세 수납 장부 — 호실별 이번 달 납부·미납 표시, 연체 일수, 엑셀 저장 (/sheet/rent-ledger.html)
- [ ] 인스타 피드 미리보기 — 사진 9~12장 올려 그리드 배치 미리보기·순서 바꾸기 (/image/feed-preview.html)
- [ ] 내 링크 모음 페이지 만들기 — 링크트리처럼 링크 버튼 페이지 HTML 파일 생성 (/design/link-page.html)
- [ ] 유튜브 썸네일 미리보기 — 내 썸네일·제목이 홈 화면·검색에서 어떻게 보이는지 (/image/thumbnail-preview.html)
- [ ] 퀴즈 만들기 (방 코드 없이 링크 공유) — 객관식 퀴즈를 만들고 링크로 풀게 하기 (/study/quiz-maker.html)

## 사용자 요청
- [x] 바탕화면 포스트잇 메모 프로그램(윈도우 설치 파일, 1.1.0: 비밀번호 잠금·체크 줄·자동 정렬·어두운 테마) — 2026-12-13 완료 "딱붙메모" https://honglife.co.kr/life/sticky-memo.html (앱 소스 build/apps/ddakbut-memo, 설치 파일 overlay/download)

- [x] PC 프로그램 5종(사용자 요청) — 2026-12-13 칼퇴시계 PC /life/leave-widget.html · 디데이판 /calendar/dday-widget.html · 복사함 /text/clipboard-history.html · 집중시계 /calendar/focus-timer.html · 착캡처 /image/screen-capture.html, 홈에 "⬇ PC 프로그램" 칸
