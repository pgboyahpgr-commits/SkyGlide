[Setup]
AppId=SkyGlide.Desktop
AppName=SkyGlide
#ifdef SkyGlideProduction
AppVersion=0.12.0
VersionInfoProductTextVersion=0.12.0
#else
AppVersion=0.12.0-rc.11
VersionInfoProductTextVersion=0.12.0-rc.11
#endif
VersionInfoVersion=0.12.0.0
AppPublisher=SkyGlide contributors
AppSupportURL=https://github.com/sivasaiboggu/SkyGlide
DefaultDirName={localappdata}\Programs\SkyGlide
DefaultGroupName=SkyGlide
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist
OutputBaseFilename=SkyGlide-Setup-x64
UninstallDisplayIcon={app}\SkyGlide.exe
SetupIconFile=skyglide.ico
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes
MinVersion=10.0
LicenseFile=..\LICENSE

[Files]
Source: "..\dist\Windows\SkyVoice.dll"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Windows\ggml-base-q5_1.bin"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Windows\Whisper-LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Windows\whisper.cpp-LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Windows\SkyPlan.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Windows\qwen2.5-0.5b-instruct-q4_k_m.gguf"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Windows\Qwen2.5-LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Windows\llama.cpp-LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "update.ps1"; DestDir: "{app}"
Source: "verify.ps1"; DestDir: "{app}"
Source: "..\dist\Windows\SkyGlide.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Windows\SkyAccount.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Windows\Go-LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Windows\webview.dll"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Windows\WebviewPy-License.txt"; DestDir: "{app}"
Source: "..\dist\Windows\LICENSE"; DestDir: "{app}"
Source: "..\dist\Windows\NOTICE.txt"; DestDir: "{app}"
Source: "..\dist\Windows\README.md"; DestDir: "{app}"
Source: "..\dist\Windows\PRIVACY.md"; DestDir: "{app}"
Source: "..\dist\Windows\ROADMAP.md"; DestDir: "{app}"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked
Name: "signin"; Description: "Open SkyGlide when I sign in to Windows"; Flags: unchecked

[InstallDelete]
Type: files; Name: "{userstartup}\SkyGlide.lnk"; Tasks: not signin

[Icons]
Name: "{userdesktop}\SkyGlide"; Filename: "{app}\SkyGlide.exe"; IconFilename: "{app}\SkyGlide.exe"; Tasks: desktopicon
Name: "{userstartup}\SkyGlide"; Filename: "{app}\SkyGlide.exe"; IconFilename: "{app}\SkyGlide.exe"; Tasks: signin
Name: "{group}\SkyGlide"; Filename: "{app}\SkyGlide.exe"; IconFilename: "{app}\SkyGlide.exe"
Name: "{group}\Privacy"; Filename: "{app}\PRIVACY.md"

[Run]
; Finish-page launch is separate from the optional Windows sign-in task.
Filename: "{app}\SkyGlide.exe"; Description: "Open SkyGlide"; WorkingDir: "{app}"; Flags: postinstall nowait skipifsilent runasoriginaluser
