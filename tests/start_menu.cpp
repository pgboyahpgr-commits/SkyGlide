// Run on a disposable Windows runner. Exercise the same COM enumeration and
// display-name readback used by the installed app, without printing app names.
#define UNICODE
#define _UNICODE
#undef _WIN32_WINNT
#define _WIN32_WINNT 0x0A00
#include <windows.h>
#include <initguid.h>
#include <shlobj.h>
#include <shlguid.h>
#include <shellapi.h>
#include <map>
#include <string>
#include <cstdio>
using namespace std;
HWND bar=nullptr;
template<class T> struct Com {
 T* p=nullptr;
 T* operator->(){return p;}
 ~Com(){if(p)p->Release();}
};
string utf(wstring value){
 string result(value.size()*4,0);
 int n=WideCharToMultiByte(CP_UTF8,0,value.data(),int(value.size()),result.data(),int(result.size()),nullptr,nullptr);
 result.resize(n);return result;
}
wstring wide(string value){
 wstring result(value.size(),0);
 int n=MultiByteToWideChar(CP_UTF8,0,value.data(),int(value.size()),result.data(),int(result.size()));
 result.resize(n);return result;
}
string quote(string value){return "\""+value+"\"";}
#include "../windows/installed_apps.h"
int main(){
 if(FAILED(CoInitializeEx(nullptr,COINIT_APARTMENTTHREADED)))return 1;
 const auto names=appNames();
 int resolved=0;
 for(auto& entry:appIndex.entries){
  if(!entry.second)continue;
  auto title=appIndex.titles.at(entry.first);
  PWSTR actual=nullptr;
  if(SUCCEEDED(entry.second->GetDisplayName(SIGDN_NORMALDISPLAY,&actual))&&actual){
   if(wide(title)==actual)++resolved;
   CoTaskMemFree(actual);
  }
 }
 printf("Windows AppsFolder readable launch targets: %d\n",resolved);
 bool ok=resolved>0&&names.size()>2&&!installedApp("bad/path");
 appIndex.clear();
 CoUninitialize();
 return ok?0:2;
}
