; 홍라이프 PC 프로그램 설치 파일 (NSIS) — 관리자 권한 없이 내 사용자 폴더에 설치
; makensis -DVER= -DAPP= -DEXE= -DKEY= -DPAGE= -DOUT= -DDESC=
Unicode true
SetCompressor /SOLID lzma
Name "${APP}"
Caption "${APP} ${VER} 설치"
OutFile "${OUT}"
InstallDir "$LOCALAPPDATA\Programs\${KEY}"
InstallDirRegKey HKCU "Software\${KEY}" "InstallDir"
RequestExecutionLevel user
BrandingText "홍라이프 도구 · honglife.co.kr"
!include "MUI2.nsh"
!define MUI_ICON "build/icon.ico"
!define MUI_UNICON "build/icon.ico"
!define MUI_ABORTWARNING
!define MUI_WELCOMEPAGE_TITLE "${APP} 설치를 시작해요"
!define MUI_WELCOMEPAGE_TEXT "${DESC}$\r$\n$\r$\n• 관리자 권한 없이 설치돼요$\r$\n• 저장한 내용은 이 PC 안에만 남아요$\r$\n• 무료$\r$\n$\r$\n[다음]을 눌러 계속하세요."
!define MUI_FINISHPAGE_RUN "$INSTDIR\${EXE}"
!define MUI_FINISHPAGE_RUN_TEXT "지금 ${APP} 실행하기"
!define MUI_FINISHPAGE_LINK "홍라이프 도구에서 사용법 보기"
!define MUI_FINISHPAGE_LINK_LOCATION "https://honglife.co.kr${PAGE}"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Korean"
VIProductVersion "${VER}.0"
VIAddVersionKey /LANG=${LANG_KOREAN} "ProductName" "${APP}"
VIAddVersionKey /LANG=${LANG_KOREAN} "CompanyName" "홍라이프 도구"
VIAddVersionKey /LANG=${LANG_KOREAN} "FileDescription" "${APP} 설치"
VIAddVersionKey /LANG=${LANG_KOREAN} "FileVersion" "${VER}"
VIAddVersionKey /LANG=${LANG_KOREAN} "ProductVersion" "${VER}"
VIAddVersionKey /LANG=${LANG_KOREAN} "LegalCopyright" "© 홍라이프 도구"
!define UK "Software\Microsoft\Windows\CurrentVersion\Uninstall\${KEY}"

Section "Install"
  ; 저장은 바로바로 되므로 실행 중이면 바로 끝내도 안전해요
  nsExec::Exec 'taskkill /F /IM ${EXE}'
  Sleep 800
  SetOutPath "$INSTDIR"
  File /r "dist/win-unpacked/*.*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateShortcut "$DESKTOP\${APP}.lnk" "$INSTDIR\${EXE}" "" "$INSTDIR\${EXE}" 0
  CreateShortcut "$SMPROGRAMS\${APP}.lnk" "$INSTDIR\${EXE}" "" "$INSTDIR\${EXE}" 0
  WriteRegStr HKCU "Software\${KEY}" "InstallDir" "$INSTDIR"
  WriteRegStr HKCU "${UK}" "DisplayName" "${APP}"
  WriteRegStr HKCU "${UK}" "DisplayVersion" "${VER}"
  WriteRegStr HKCU "${UK}" "Publisher" "홍라이프 도구"
  WriteRegStr HKCU "${UK}" "URLInfoAbout" "https://honglife.co.kr${PAGE}"
  WriteRegStr HKCU "${UK}" "DisplayIcon" "$INSTDIR\${EXE}"
  WriteRegStr HKCU "${UK}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UK}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "${UK}" "NoModify" 1
  WriteRegDWORD HKCU "${UK}" "NoRepair" 1
  WriteRegDWORD HKCU "${UK}" "EstimatedSize" 280000
SectionEnd

Section "Uninstall"
  nsExec::Exec 'taskkill /F /IM ${EXE}'
  Sleep 800
  Delete "$DESKTOP\${APP}.lnk"
  Delete "$SMPROGRAMS\${APP}.lnk"
  DeleteRegValue HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "${APPID}"
  DeleteRegValue HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "${APP}"
  DeleteRegValue HKCU "Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run" "${APPID}"
  ; 설치한 파일만 골라 지워요 (다른 폴더에 설치했어도 남의 파일은 건드리지 않게)
  Delete "$INSTDIR\${EXE}"
  Delete "$INSTDIR\Uninstall.exe"
  Delete "$INSTDIR\*.dll"
  Delete "$INSTDIR\*.pak"
  Delete "$INSTDIR\*.bin"
  Delete "$INSTDIR\*.dat"
  Delete "$INSTDIR\vk_swiftshader_icd.json"
  Delete "$INSTDIR\LICENSE.electron.txt"
  Delete "$INSTDIR\LICENSES.chromium.html"
  RMDir /r "$INSTDIR\locales"
  RMDir /r "$INSTDIR\resources"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "${UK}"
  DeleteRegKey HKCU "Software\${KEY}"
  ; 저장한 내용(%APPDATA%\${APP})은 지우지 않아요. 다시 설치하면 그대로 돌아와요.
SectionEnd
