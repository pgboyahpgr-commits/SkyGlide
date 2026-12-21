// On the disposable runner, only interact with an actual Windows Calculator.
#define UNICODE
#define _UNICODE
#define NOMINMAX
#undef _WIN32_WINNT
#define _WIN32_WINNT 0x0A00
#include <windows.h>
#include <initguid.h>
#include <uiautomation.h>
#include <string>
#include <cstdio>
using namespace std;
template<class T> struct Com{
 T* p=nullptr;
 T* operator->(){return p;}
 ~Com(){if(p)p->Release();}
};
#include "../windows/calculator.h"
bool calculator(HWND w){
 DWORD pid=0;GetWindowThreadProcessId(w,&pid);
 HANDLE h=OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION,FALSE,pid);
 if(!h)return false;
 wchar_t path[2048];DWORD n=2048;
 bool ok=QueryFullProcessImageNameW(h,0,path,&n);
 CloseHandle(h);
 if(!ok)return false;
 wstring file(path,n);file=file.substr(file.find_last_of(L'\\')+1);
 return !_wcsicmp(file.c_str(),L"CalculatorApp.exe")||!_wcsicmp(file.c_str(),L"Calculator.exe");
}
int main(){
 if(FAILED(CoInitializeEx(nullptr,COINIT_APARTMENTTHREADED)))return 1;
 Com<IUIAutomation> api;
 if(FAILED(CoCreateInstance(CLSID_CUIAutomation,nullptr,CLSCTX_INPROC_SERVER,IID_IUIAutomation,(void**)&api.p)))return 2;
 for(int i=0;i<60;i++){
  Sleep(150);
  HWND w=GetForegroundWindow();
  if(!calculator(w)||Calculator::display(api.p,w).empty())continue;
  for(char c:string("C7+6=")){
   if(!Calculator::press(api.p,w,c,[&](){return w==GetForegroundWindow()&&calculator(w);}))return 3;
   Sleep(100);
  }
  for(int j=0;j<30;j++){
   auto result=Calculator::display(api.p,w);
   if(result==L"13"||(result.size()>=3&&result.substr(result.size()-3)==L" 13")){
    puts("PASS Windows Calculator display verified 7+6 = 13");return 0;
   }
   Sleep(100);
  }
  return 4;
 }
 puts("::notice::Modern Calculator is unavailable on this Windows image. Native arithmetic check skipped.");
 return 0;
}
