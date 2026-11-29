; Volt Download Manager - Windows installer (NSIS 3, Unicode, per-user, no admin rights).
;
; Replaces upstream's Inno Setup script (vdm.iss) with NSIS. Same behaviour:
;   - installs vdm.exe, the browser host, the CLI and the MCP server, the extension folder;
;   - optional tasks: browser integration, .torrent/magnet association, start with Windows,
;     desktop shortcut;
;   - closes a running VDM first (vdm.exe /exit, waits on the VoltDownloadManager.Running mutex);
;   - in-app "Update now" runs this setup as:  setup.exe /S /relaunch=1
;     (silent; VDM starts again afterwards with /updated);
;   - leaves Uninstall.exe next to the program (crates/tools/src/update.rs uses it to tell an
;     installed copy from a zip).
;
; Build (from the repository root, after `cargo build --release` and tools/extension/pack.ps1):
;   makensis /DAPP_VERSION=1.0.0 tools\installer\installer.nsi
; or simply: powershell -File tools\installer\build.ps1

Unicode true
SetCompressor /SOLID lzma
SetCompressorDictSize 64
RequestExecutionLevel user
ManifestDPIAware true

!ifndef APP_VERSION
  !define APP_VERSION "1.0.0"
!endif
!ifndef BIN
  !define BIN "..\..\target\release"
!endif
!define ROOT        "..\.."
!define APP_NAME    "Volt Download Manager"
!define APP_KEY     "VoltDownloadManager"
!define APP_EXE     "voltdownloadmanager.exe"
!define HOST_EXE    "voltdownloadmanager-nmhost.exe"
!define CLI_EXE     "voltdownloadmanager-cli.exe"
!define MCP_EXE     "voltdownloadmanager-mcp.exe"
!define PUBLISHER   "Mikail Hossain Imran"
!define REPO_URL    "https://github.com/mikailhossenimran/voltdownloadmanager"
!define UNINST_KEY  "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_KEY}"
!define MUTEX       "VoltDownloadManager.Running"

Name "${APP_NAME}"
!system 'if not exist "${ROOT}\target\dist" mkdir "${ROOT}\target\dist"'
OutFile "${ROOT}\target\dist\VoltDownloadManager-${APP_VERSION}-setup.exe"
InstallDir "$LOCALAPPDATA\Programs\${APP_NAME}"
InstallDirRegKey HKCU "Software\${APP_KEY}" "InstallDir"
BrandingText "${APP_NAME} ${APP_VERSION}"

VIProductVersion "${APP_VERSION}.0"
VIAddVersionKey "ProductName" "${APP_NAME}"
VIAddVersionKey "CompanyName" "${PUBLISHER}"
VIAddVersionKey "FileDescription" "${APP_NAME} setup"
VIAddVersionKey "FileVersion" "${APP_VERSION}"
VIAddVersionKey "ProductVersion" "${APP_VERSION}"
VIAddVersionKey "LegalCopyright" "Copyright (C) 2026 Ahmed Nefzaoui and contributors; modifications (C) 2026 Mikail Hossain Imran. GPL-3.0-or-later."

!include "MUI2.nsh"
!include "FileFunc.nsh"
!include "LogicLib.nsh"
!include "WinVer.nsh"
!include "x64.nsh"

!define MUI_ICON   "${ROOT}\crates\app\assets\icons\app\vdm.ico"
!define MUI_UNICON "${ROOT}\crates\app\assets\icons\app\vdm.ico"
!define MUI_ABORTWARNING
!define MUI_FINISHPAGE_RUN "$INSTDIR\${APP_EXE}"
!define MUI_FINISHPAGE_RUN_TEXT "Start ${APP_NAME}"

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "${ROOT}\LICENSE"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

!insertmacro MUI_LANGUAGE "English"

Var Relaunch
Var RemoveData

; ---------------------------------------------------------------------------------------------
; Helpers

; Ask a running VDM to save and quit, then wait up to 15 s for its mutex to go.
!macro ExitRunningApp un
Function ${un}ExitRunningApp
  Push $0
  Push $1
  System::Call 'kernel32::OpenMutexW(i 0x00100000, i 0, w "${MUTEX}") p.r0'
  ${If} $0 P<> 0
    System::Call 'kernel32::CloseHandle(p r0)'
    ${If} ${FileExists} "$INSTDIR\${APP_EXE}"
      ExecWait '"$INSTDIR\${APP_EXE}" /exit'
    ${EndIf}
    StrCpy $1 0
    ${Do}
      System::Call 'kernel32::OpenMutexW(i 0x00100000, i 0, w "${MUTEX}") p.r0'
      ${If} $0 P= 0
        ${Break}
      ${EndIf}
      System::Call 'kernel32::CloseHandle(p r0)'
      Sleep 250
      IntOp $1 $1 + 250
    ${LoopUntil} $1 >= 15000
  ${EndIf}
  Pop $1
  Pop $0
FunctionEnd
!macroend
!insertmacro ExitRunningApp ""
!insertmacro ExitRunningApp "un."

Function .onInit
  ${IfNot} ${AtLeastWin10}
    MessageBox MB_ICONSTOP "${APP_NAME} needs Windows 10 or later."
    Abort
  ${EndIf}
  ${IfNot} ${RunningX64}
    MessageBox MB_ICONSTOP "This is the setup for 64-bit Windows."
    Abort
  ${EndIf}
  StrCpy $Relaunch "0"
  ${GetParameters} $R0
  ClearErrors
  ${GetOptions} $R0 "/relaunch=" $R1
  ${IfNot} ${Errors}
    StrCpy $Relaunch $R1
  ${EndIf}
FunctionEnd

; ---------------------------------------------------------------------------------------------
; Sections

Section "${APP_NAME} (required)" SecMain
  SectionIn RO
  Call ExitRunningApp
  SetOutPath "$INSTDIR"
  SetOverwrite on
  File "${BIN}\${APP_EXE}"
  File "${BIN}\${HOST_EXE}"
  File "${BIN}\${CLI_EXE}"
  File "${BIN}\${MCP_EXE}"
  File /oname=LICENSE.txt "${ROOT}\LICENSE"
  File /oname=NOTICE.txt "${ROOT}\NOTICE.md"
  File /oname=ATTRIBUTION.txt "${ROOT}\ATTRIBUTION.md"
  ; The extension, for "Load unpacked" (Chromium) and about:debugging (Firefox) until it is in
  ; the stores.
  SetOutPath "$INSTDIR\extension\chromium"
  File /r "${ROOT}\target\extension\chromium\*"
  SetOutPath "$INSTDIR\extension"
  File "${ROOT}\target\extension\vdm-firefox.xpi"
  SetOutPath "$INSTDIR"

  ; Start menu shortcut
  CreateShortcut "$SMPROGRAMS\${APP_NAME}.lnk" "$INSTDIR\${APP_EXE}"

  ; The language VDM takes on its first start (settings.rs reads InstallLanguage once).
  WriteRegStr HKCU "Software\${APP_KEY}" "InstallLanguage" "lang_en"
  WriteRegStr HKCU "Software\${APP_KEY}" "InstallDir" "$INSTDIR"
  ; Unticked torrents task by default; the Torrents section below sets it to 1.
  WriteRegStr HKCU "Software\${APP_KEY}" "InstallTorrents" "0"

  ; Apps & features entry
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  WriteRegStr HKCU "${UNINST_KEY}" "DisplayName" "${APP_NAME}"
  WriteRegStr HKCU "${UNINST_KEY}" "DisplayVersion" "${APP_VERSION}"
  WriteRegStr HKCU "${UNINST_KEY}" "Publisher" "${PUBLISHER}"
  WriteRegStr HKCU "${UNINST_KEY}" "DisplayIcon" "$INSTDIR\${APP_EXE},0"
  WriteRegStr HKCU "${UNINST_KEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UNINST_KEY}" "URLInfoAbout" "${REPO_URL}"
  WriteRegStr HKCU "${UNINST_KEY}" "HelpLink" "${REPO_URL}/issues"
  WriteRegStr HKCU "${UNINST_KEY}" "URLUpdateInfo" "${REPO_URL}/releases"
  WriteRegStr HKCU "${UNINST_KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegStr HKCU "${UNINST_KEY}" "QuietUninstallString" '"$INSTDIR\Uninstall.exe" /S'
  WriteRegDWORD HKCU "${UNINST_KEY}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINST_KEY}" "NoRepair" 1
  ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
  IntFmt $0 "0x%08X" $0
  WriteRegDWORD HKCU "${UNINST_KEY}" "EstimatedSize" "$0"
SectionEnd

Section "Browser integration (Chrome, Edge, Brave, Firefox)" SecBrowser
  ExecWait '"$INSTDIR\${HOST_EXE}" --register'
SectionEnd

Section "Open .torrent files and magnet links" SecTorrents
  WriteRegStr HKCU "Software\${APP_KEY}" "InstallTorrents" "1"
  ; .torrent
  WriteRegStr HKCU "Software\Classes\${APP_KEY}.torrent" "" "Torrent file"
  WriteRegStr HKCU "Software\Classes\${APP_KEY}.torrent\DefaultIcon" "" "$INSTDIR\${APP_EXE},0"
  WriteRegStr HKCU "Software\Classes\${APP_KEY}.torrent\shell\open\command" "" '"$INSTDIR\${APP_EXE}" "%1"'
  WriteRegStr HKCU "Software\Classes\.torrent" "" "${APP_KEY}.torrent"
  WriteRegStr HKCU "Software\Classes\.torrent\OpenWithProgids" "${APP_KEY}.torrent" ""
  ; magnet:
  WriteRegStr HKCU "Software\Classes\magnet" "" "URL:Magnet link"
  WriteRegStr HKCU "Software\Classes\magnet" "URL Protocol" ""
  WriteRegStr HKCU "Software\Classes\magnet\DefaultIcon" "" "$INSTDIR\${APP_EXE},0"
  WriteRegStr HKCU "Software\Classes\magnet\shell\open\command" "" '"$INSTDIR\${APP_EXE}" "%1"'
  ; Windows' Default apps (same keys as win32.rs set_torrent_handlers)
  WriteRegStr HKCU "Software\Classes\${APP_KEY}.Magnet" "" "URL:Magnet link"
  WriteRegStr HKCU "Software\Classes\${APP_KEY}.Magnet" "URL Protocol" ""
  WriteRegStr HKCU "Software\Classes\${APP_KEY}.Magnet\DefaultIcon" "" '"$INSTDIR\${APP_EXE}",0'
  WriteRegStr HKCU "Software\Classes\${APP_KEY}.Magnet\shell\open\command" "" '"$INSTDIR\${APP_EXE}" "%1"'
  WriteRegStr HKCU "Software\${APP_KEY}\Capabilities" "ApplicationName" "${APP_NAME}"
  WriteRegStr HKCU "Software\${APP_KEY}\Capabilities" "ApplicationDescription" "Downloads files, videos and torrents"
  WriteRegStr HKCU "Software\${APP_KEY}\Capabilities" "ApplicationIcon" '"$INSTDIR\${APP_EXE}",0'
  WriteRegStr HKCU "Software\${APP_KEY}\Capabilities\FileAssociations" ".torrent" "${APP_KEY}.Torrent"
  WriteRegStr HKCU "Software\${APP_KEY}\Capabilities\UrlAssociations" "magnet" "${APP_KEY}.Magnet"
  WriteRegStr HKCU "Software\RegisteredApplications" "${APP_NAME}" "Software\${APP_KEY}\Capabilities"
  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, p 0, p 0)'
SectionEnd

Section "Start ${APP_NAME} when Windows starts" SecStartup
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "${APP_KEY}" '"$INSTDIR\${APP_EXE}" /startup'
SectionEnd

Section /o "Desktop shortcut" SecDesktop
  CreateShortcut "$DESKTOP\${APP_NAME}.lnk" "$INSTDIR\${APP_EXE}"
SectionEnd

; In-app update (/relaunch=1): start VDM again as the user once installed.
Section "-Relaunch"
  ${If} $Relaunch == "1"
    Exec '"$INSTDIR\${APP_EXE}" /updated'
  ${EndIf}
SectionEnd

!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
  !insertmacro MUI_DESCRIPTION_TEXT ${SecMain} "The program files."
  !insertmacro MUI_DESCRIPTION_TEXT ${SecBrowser} "Lets the browser extension hand downloads and videos to ${APP_NAME}."
  !insertmacro MUI_DESCRIPTION_TEXT ${SecTorrents} "Opens .torrent files and magnet links with ${APP_NAME}."
  !insertmacro MUI_DESCRIPTION_TEXT ${SecStartup} "Starts ${APP_NAME} in the notification area when you sign in."
  !insertmacro MUI_DESCRIPTION_TEXT ${SecDesktop} "Puts a shortcut on the desktop."
!insertmacro MUI_FUNCTION_DESCRIPTION_END

; ---------------------------------------------------------------------------------------------
; Uninstaller

Function un.onInit
  StrCpy $RemoveData "0"
FunctionEnd

Section "Uninstall"
  Call un.ExitRunningApp
  ExecWait '"$INSTDIR\${HOST_EXE}" --unregister'

  ; Ask before the files go (a silent uninstall keeps the list and settings).
  ${IfNot} ${Silent}
  ${AndIf} ${FileExists} "$APPDATA\voltdownloadmanager\*.*"
    MessageBox MB_YESNO|MB_ICONQUESTION|MB_DEFBUTTON2 \
      "Also delete your download list and settings?$\n$\nYour downloaded files are not touched either way." \
      IDNO +2
    StrCpy $RemoveData "1"
  ${EndIf}
  ${If} $RemoveData == "1"
    ; VDM's own sign-ins in Windows Credential Manager
    ExecWait '"$INSTDIR\${APP_EXE}" --forget-sign-ins'
  ${EndIf}

  ; magnet: only while it still points at us
  ReadRegStr $0 HKCU "Software\Classes\magnet\shell\open\command" ""
  ${If} $0 == '"$INSTDIR\${APP_EXE}" "%1"'
    DeleteRegKey HKCU "Software\Classes\magnet"
  ${EndIf}
  ReadRegStr $0 HKCU "Software\Classes\.torrent" ""
  ${If} $0 == "${APP_KEY}.torrent"
    DeleteRegValue HKCU "Software\Classes\.torrent" ""
  ${EndIf}
  DeleteRegValue HKCU "Software\Classes\.torrent\OpenWithProgids" "${APP_KEY}.torrent"
  DeleteRegKey /ifempty HKCU "Software\Classes\.torrent\OpenWithProgids"
  DeleteRegKey /ifempty HKCU "Software\Classes\.torrent"
  DeleteRegKey HKCU "Software\Classes\${APP_KEY}.torrent"
  DeleteRegKey HKCU "Software\Classes\${APP_KEY}.Magnet"
  DeleteRegValue HKCU "Software\RegisteredApplications" "${APP_NAME}"
  DeleteRegValue HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "${APP_KEY}"
  DeleteRegKey HKCU "Software\${APP_KEY}"
  DeleteRegKey HKCU "${UNINST_KEY}"
  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, p 0, p 0)'

  Delete "$SMPROGRAMS\${APP_NAME}.lnk"
  Delete "$DESKTOP\${APP_NAME}.lnk"

  Delete "$INSTDIR\${APP_EXE}"
  Delete "$INSTDIR\${HOST_EXE}"
  Delete "$INSTDIR\${CLI_EXE}"
  Delete "$INSTDIR\${MCP_EXE}"
  Delete "$INSTDIR\LICENSE.txt"
  Delete "$INSTDIR\NOTICE.txt"
  Delete "$INSTDIR\ATTRIBUTION.txt"
  Delete "$INSTDIR\com.voltdownloadmanager.host*.json"
  RMDir /r "$INSTDIR\extension"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"

  ${If} $RemoveData == "1"
    RMDir /r "$APPDATA\voltdownloadmanager"
  ${EndIf}
SectionEnd
