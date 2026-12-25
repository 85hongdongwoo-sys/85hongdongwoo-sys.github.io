# 딱붙메모 (윈도우용 바탕화면 포스트잇 메모)

홍라이프 도구의 무료 데스크톱 앱 소스예요. Electron으로 만들었어요.

- 다운로드 페이지: /life/sticky-memo.html (생성: build/newpages/sticky_memo.py)
- 설치 파일: overlay/download/ddakbut-memo-setup-<버전>.exe
- 새 버전 알림: overlay/download/ddakbut-memo.json 의 version 을 올리면 앱이 알려 줘요

## 빌드 (리눅스에서도 가능, wine 필요 없음)
```
npm i -D electron@33 electron-builder@25 resedit@2
npm run dist        # dist/win-unpacked → NSIS(makensis)로 dist/ddakbut-memo-setup-<버전>.exe
```
- exe 아이콘·버전 정보는 afterpack.js(resedit)로 넣어요.
- 설치 파일은 installer.nsi (관리자 권한 없이 %LOCALAPPDATA%\Programs\DdakbutMemo 에 설치).
- 메모 데이터: %APPDATA%\딱붙메모\data.json (+ .bak). 지우기 전 휴지통 30일.

## 시험 실행
`DDAKBUT_DATA=/tmp/x npx electron .` (데이터 폴더 따로), `DDAKBUT_SITE=http://localhost:8765` 로 업데이트 확인 주소 바꾸기.

## 다른 PC 프로그램 (2026-12-13)
build/apps/<kaltoe|dday|clip|focus|capture>/ — 공통 코드는 build/apps/shared (core.js·preload.js·common.js·base.css·installer.nsi·build.js·afterpack.js·icons.js).
빌드: 앱 폴더에서 `node ../shared/build.js` (shared 파일을 복사하고 package.json 생성 → dist/<slug>-setup-<버전>.exe). 다운로드 페이지: build/newpages/pc_apps.py
