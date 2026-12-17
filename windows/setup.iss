[Setup]
AppId=SkyGlide.Desktop
AppName=SkyGlide
#ifdef SkyGlideProduction
AppVersion=0.12.0
VersionInfoProductTextVersion=0.12.0
#else
AppVersion=0.12.0-rc.2
VersionInfoProductTextVersion=0.12.0-rc.2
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
Compression=lzma2
SolidCompression=yes
MinVersion=10.0
LicenseFile=..\LICENSE

[Files]
Source: "..\dist\Windows\SkyVoice.dll"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Windows\ggml-base-q5_1.bin"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Windows\Whisper-LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Windows\whisper.cpp-LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "update.ps1"; DestDir: "{app}"
Source: "verify.ps1"; DestDir: "{app}"
Source: "..\dist\Windows\SkyGlide.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Windows\webview.dll"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Windows\WebviewPy-License.txt"; DestDir: "{app}"
Source: "..\dist\Windows\LICENSE"; DestDir: "{app}"
Source: "..\dist\Windows\NOTICE.txt"; DestDir: "{app}"
Source: "..\dist\Windows\README.md"; DestDir: "{app}"
Source: "..\dist\Windows\PRIVACY.md"; DestDir: "{app}"
Source: "..\dist\Windows\ROADMAP.md"; DestDir: "{app}"

[Icons]
Name: "{group}\SkyGlide"; Filename: "{app}\SkyGlide.exe"
Name: "{group}\Privacy"; Filename: "{app}\PRIVACY.md"
