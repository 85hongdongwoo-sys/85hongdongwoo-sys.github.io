큐넷 최종정답(그림 표) → jagyeok_keys.json (2026-12-29, 추가 26종목)
1. qnet-ans.yml 이 최종정답 게시판 파일을 릴리스 qnet-ans-<gId> 에 올리고 data/qnet_ans.json 에 주소를 적음
2. 파일을 받아 그림을 꺼냄(pdfimages, hwp5html bindata) → grid2.py: 회색 문항칸·흰 정답칸을 찾아 글자 조각 추출
3. clus.py: 조각 묶기 → labels.txt(사람이 읽어 붙인 숫자) → decode2.py: 정답 칸 숫자 판독(애매하면 '?', 그 그림은 버림)
4. hdr.py: 표 머리글(교시·과목명) 한글 판독, txtans.py: 글자로 된 PDF 정답표
5. mapkeys.py: 같은 종목·연도(회차)·문항 수로 문제지와 맞춤. A형/B형이 번갈아 있으면 A형(앞쪽), 과목명이 머리글에 있으면 과목명으로 순서 확인
   문항 수가 정확히 맞는 것만 넣음. 복수정답은 0(어느 답이든 정답)으로.
