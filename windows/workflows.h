// Local launches never interpret a transcript as a path, URL or command line.
DWORD processId(HWND h){
 DWORD pid=0;
 GetWindowThreadProcessId(h,&pid);
 return pid;
}
wstring executable(HWND h){
 HANDLE proc=OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION,FALSE,processId(h));
 if(!proc)return {};
 wchar_t buf[32768];DWORD length=32768;
 bool ok=QueryFullProcessImageNameW(proc,0,buf,&length);
 CloseHandle(proc);
 return ok?wstring(buf,length):wstring{};
}
bool appMatches(HWND h,const string& app){
 static const map<string,wstring> names={
  {"vs code",L"Code.exe"},{"chrome",L"chrome.exe"},{"terminal",L"WindowsTerminal.exe"},
  {"notepad",L"notepad.exe"},{"paint",L"mspaint.exe"},{"explorer",L"explorer.exe"},
  {"calculator",L"CalculatorApp.exe"},{"settings",L"SystemSettings.exe"}
 };
 auto it=names.find(app);
 if(it==names.end())return false;
 auto path=executable(h);
 return !path.empty()&&!_wcsicmp(path.substr(path.find_last_of(L'\\')+1).c_str(),it->second.c_str());
}
bool openTool(const string& name,const wstring& parameters=L""){
 for(auto directory:{&FOLDERID_ProgramFiles,&FOLDERID_ProgramFilesX86,&FOLDERID_LocalAppData}){
  PWSTR base=nullptr;
  if(FAILED(SHGetKnownFolderPath(*directory,0,nullptr,&base)))continue;
  wstring path(base);CoTaskMemFree(base);
  if(name=="chrome")path+=L"\\Google\\Chrome\\Application\\chrome.exe";
  else if(name=="vs code")path+=directory==&FOLDERID_LocalAppData?
    L"\\Programs\\Microsoft VS Code\\Code.exe":L"\\Microsoft VS Code\\Code.exe";
  else if(name=="terminal"&&directory==&FOLDERID_LocalAppData)path+=L"\\Microsoft\\WindowsApps\\wt.exe";
  else continue;
  if(GetFileAttributesW(path.c_str())==INVALID_FILE_ATTRIBUTES)continue;
  return (INT_PTR)ShellExecuteW(bar,L"open",path.c_str(),parameters.empty()?nullptr:parameters.c_str(),nullptr,SW_SHOWNORMAL)>32;
 }
 return false;
}
struct LayoutRecord{
 HWND hwnd=nullptr;
 DWORD pid=0;
 WINDOWPLACEMENT before{sizeof(WINDOWPLACEMENT)};
};
vector<LayoutRecord> layouts;
bool applyLayout(HWND h,const string& op){
 if(op=="undo layout"){
  if(layouts.empty()||layouts.back().hwnd!=h||layouts.back().pid!=processId(h))return false;
  auto previous=layouts.back().before;
  previous.flags|=WPF_ASYNCWINDOWPLACEMENT;
  if(!SetWindowPlacement(h,&previous))return false;
  layouts.pop_back();
  return true;
 }
 LayoutRecord old;
 old.hwnd=h;old.pid=processId(h);
 if(!GetWindowPlacement(h,&old.before)||!arrange(h,op))return false;
 if(layouts.size()==16)layouts.erase(layouts.begin());
 layouts.push_back(old);
 return true;
}
