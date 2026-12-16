// All navigation commands are closed sets. User text is never a process or shell command.
HWND grid;
DWORD ping;
POINT markPoint;
vector<HWND> minimized;
bool appWindow(HWND w){
 DWORD pid=0,cloaked=0;GetWindowThreadProcessId(w,&pid);
 if(!pid||pid==GetCurrentProcessId()||!IsWindowVisible(w)||w==GetShellWindow()||w==GetDesktopWindow()||
   (GetWindowLongPtr(w,GWL_EXSTYLE)&WS_EX_TOOLWINDOW)||title(w).empty())return false;
 DwmGetWindowAttribute(w,DWMWA_CLOAKED,&cloaked,sizeof cloaked);
 wchar_t name[100]={};GetClassName(w,name,100);
 return !cloaked&&wcscmp(name,L"Shell_TrayWnd")&&wcscmp(name,L"Progman")&&wcscmp(name,L"WorkerW");
}
vector<HWND> windows(){
 vector<HWND> out;
 EnumWindows([](HWND w,LPARAM p)->BOOL{
  if(appWindow(w))reinterpret_cast<vector<HWND>*>(p)->push_back(w);return TRUE;
 },(LPARAM)&out);
 return out;
}
string windowList(){
 string list="[";
 for(HWND w:windows()){if(list.size()>1)list+=",";list+=quote(title(w));}
 return list+"]";
}
bool activateWindow(string query){
 if(query.empty())return false;
 vector<HWND> candidates;int best=0;
 auto lower=[](wstring s){CharLowerBuffW(s.data(),s.size());return s;};
 auto q=lower(wide(query));
 for(auto w:windows()){
  auto t=lower(wide(title(w)));wchar_t cls[100]={};GetClassName(w,cls,100);
  int rank=t==q?3:t.find(q)!=wstring::npos?2:0;
  if((q==L"explorer"||q==L"file explorer")&&!wcscmp(cls,L"CabinetWClass"))rank=max(rank,1);
  if(q==L"browser"&&!wcscmp(cls,L"Chrome_WidgetWin_1"))rank=max(rank,1);
  if(rank>best){best=rank;candidates.clear();}
  if(rank&&rank==best)candidates.push_back(w);
 }
 if(candidates.size()!=1)return false;
 HWND w=candidates[0];if(IsIconic(w))ShowWindow(w,SW_RESTORE);
 // Activation across input queues is asynchronous. A successful request
 // may return before the destination thread has processed it.
 SetForegroundWindow(w);
 for(int i=0;i<35&&GetForegroundWindow()!=w;i++)Sleep(16);
 return GetForegroundWindow()==w;
}
bool shortcut(initializer_list<WORD> keys){
 vector<INPUT> inputs;
 auto add=[&](WORD key,bool up){
 INPUT e{};e.type=INPUT_KEYBOARD;e.ki.wVk=key;
 e.ki.dwFlags=(up?KEYEVENTF_KEYUP:0)|((key==VK_LWIN||key==VK_RIGHT||key==VK_LEFT||key>=VK_VOLUME_MUTE&&key<=VK_MEDIA_PLAY_PAUSE)?KEYEVENTF_EXTENDEDKEY:0);
 inputs.push_back(e);};
 for(auto key:keys)add(key,false);
 for(auto i=keys.end();i!=keys.begin();)add(*--i,true);
 return SendInput(inputs.size(),inputs.data(),sizeof(INPUT))==inputs.size();
}
bool media(string action){
 if(action=="volume up")return shortcut({VK_VOLUME_UP});
 if(action=="volume down")return shortcut({VK_VOLUME_DOWN});
 if(action=="toggle mute")return shortcut({VK_VOLUME_MUTE});
 if(action=="play pause")return shortcut({VK_MEDIA_PLAY_PAUSE});
 if(action=="next track")return shortcut({VK_MEDIA_NEXT_TRACK});
 if(action=="previous track")return shortcut({VK_MEDIA_PREV_TRACK});
 return false;
}
bool globalMove(string op){
 if(op=="task view")return shortcut({VK_LWIN,VK_TAB});
 if(op=="show desktop"){
 vector<HWND> visible;
 for(auto w:windows())if(!IsIconic(w)&&(GetWindowLongPtr(w,GWL_STYLE)&WS_MINIMIZEBOX))visible.push_back(w);
 if(visible.empty())return false;
 minimized=visible;
 for(auto w:minimized)ShowWindowAsync(w,SW_MINIMIZE);
 return true;
 }
 if(op=="restore windows"){
 bool ok=false;
 for(auto i=minimized.rbegin();i!=minimized.rend();i++)if(appWindow(*i)&&IsIconic(*i)){ShowWindowAsync(*i,SW_RESTORE);ok=true;}
 minimized.clear();return ok;
 }
 return false;
}
bool arrange(HWND w,string op){
 if(!appWindow(w))return false;
 if(op=="minimize")return ShowWindowAsync(w,SW_MINIMIZE);
 if(op=="maximize")return ShowWindowAsync(w,SW_MAXIMIZE);
 if(op=="restore")return ShowWindowAsync(w,SW_RESTORE);
 if(op!="snap left"&&op!="snap right"&&op!="center")return false;
 MONITORINFO m{sizeof m};if(!GetMonitorInfo(MonitorFromWindow(w,MONITOR_DEFAULTTONEAREST),&m))return false;
 RECT r=m.rcWork;int ww=r.right-r.left,hh=r.bottom-r.top;
 // A freshly opened Explorer can take seconds to process a synchronous
 // window message. Queue both requests on its thread so Stop remains usable.
 if(IsZoomed(w)&&!ShowWindowAsync(w,SW_RESTORE))return false;
 int inset=8,top=80;
 int x=op=="center"?ww/8:op=="snap right"?ww/2:0;
 int width=op=="center"?3*ww/4:ww/2;
 return SetWindowPos(w,nullptr,r.left+x+inset,r.top+top,width-2*inset,hh-top-6,SWP_NOZORDER|SWP_NOACTIVATE|SWP_ASYNCWINDOWPOS);
}
bool openFolder(string name){
 const KNOWNFOLDERID *folder=nullptr;
 if(name=="downloads")folder=&FOLDERID_Downloads;
 if(name=="pictures")folder=&FOLDERID_Pictures;
 if(name=="documents")folder=&FOLDERID_Documents;
 if(name=="music")folder=&FOLDERID_Music;
 if(name=="videos")folder=&FOLDERID_Videos;
 if(!folder)return false;
 PWSTR path=nullptr;
 if(FAILED(SHGetKnownFolderPath(*folder,KF_FLAG_DEFAULT,nullptr,&path)))return false;
 bool ok=(INT_PTR)ShellExecuteW(bar,L"open",path,nullptr,nullptr,SW_SHOWNORMAL)>32;
 CoTaskMemFree(path);return ok;
}
#include "workflows.h"
bool searchWeb(string query,bool chrome){
 if(query.empty()||query.size()>600)return false;
 string link="https://www.google.com/search?q=";
 for(unsigned char c:query){
 if((c>='0'&&c<='9')||(c>='a'&&c<='z')||(c>='A'&&c<='Z'))link+=c;
 else{char hex[4];snprintf(hex,4,"%%%02X",c);link+=hex;}}
 if(chrome)return openTool("chrome",wide(link));
 return (INT_PTR)ShellExecuteW(bar,L"open",wide(link).c_str(),nullptr,nullptr,SW_SHOWNORMAL)>32;
}
bool showingButtons=false;
LRESULT CALLBACK gridProc(HWND h,UINT m,WPARAM w,LPARAM l){
 if(m==WM_NCHITTEST)return HTTRANSPARENT;
 if(m!=WM_PAINT)return DefWindowProc(h,m,w,l);
 PAINTSTRUCT paint;HDC dc=BeginPaint(h,&paint);
 RECT r;GetClientRect(h,&r);FillRect(dc,&r,(HBRUSH)GetStockObject(BLACK_BRUSH));
 auto brush=CreateSolidBrush(showingButtons?RGB(103,240,204):RGB(22,45,80));auto pen=CreatePen(PS_SOLID,1,RGB(132,226,255));
 auto oldP=SelectObject(dc,pen),oldB=SelectObject(dc,brush);
 auto font=CreateFont(17,0,0,0,600,0,0,0,DEFAULT_CHARSET,0,0,CLEARTYPE_QUALITY,0,L"Segoe UI");
 auto oldF=SelectObject(dc,font);SetBkMode(dc,TRANSPARENT);SetTextColor(dc,showingButtons?RGB(10,38,52):RGB(255,255,255));
 int count=showingButtons?int(badges.size()):60;
 for(int i=0;i<count;i++){
 int x=(i%10*2+1)*r.right/20,y=(i/10*2+1)*r.bottom/12;
 if(showingButtons){x=badges[i].x;y=badges[i].y;}
 RoundRect(dc,x-17,y-13,x+17,y+13,13,13);RECT label{x-16,y-12,x+16,y+12};
 DrawText(dc,to_wstring(i+1).c_str(),-1,&label,DT_CENTER|DT_SINGLELINE|DT_VCENTER);
 }
 SelectObject(dc,oldP);SelectObject(dc,oldB);SelectObject(dc,oldF);DeleteObject(brush);DeleteObject(pen);DeleteObject(font);EndPaint(h,&paint);
 return 0;
}
void hideGrid(){ShowWindow(grid,SW_HIDE);KillTimer(bar,4);}
void showGrid(bool buttons=false){
 showingButtons=buttons;
 SetWindowPos(grid,HWND_TOPMOST,area.left,area.top,area.right-area.left,area.bottom-area.top,SWP_NOACTIVATE|SWP_SHOWWINDOW);
 InvalidateRect(grid,nullptr,TRUE);SetTimer(bar,4,16000,nullptr);
}
// Paint into a fixed, color-keyed pane. A changing window region can be
// lost when the desktop compositor coalesces multiple animation frames.
LRESULT CALLBACK pointerProc(HWND h,UINT m,WPARAM w,LPARAM l){
 if(m==WM_NCHITTEST)return HTTRANSPARENT;
 if(m!=WM_PAINT)return DefWindowProc(h,m,w,l);
 PAINTSTRUCT ps;HDC dest=BeginPaint(h,&ps);
 HDC dc=CreateCompatibleDC(dest);
 HBITMAP bitmap=CreateCompatibleBitmap(dest,88,88);
 auto oldBitmap=SelectObject(dc,bitmap);
 RECT bounds{0,0,88,88};FillRect(dc,&bounds,(HBRUSH)GetStockObject(BLACK_BRUSH));
 auto oldBrush=SelectObject(dc,GetStockObject(NULL_BRUSH));
 double age=GetTickCount()-ping;
 auto ring=[&](int r,int size,COLORREF color){
   HPEN p=CreatePen(PS_SOLID,size,color);
   auto old=SelectObject(dc,p);Ellipse(dc,44-r,44-r,45+r,45+r);
   SelectObject(dc,old);DeleteObject(p);
 };
 int r=20+int(10*exp(-age/190.)+2*cos(age/160.));
 ring(r,9,RGB(22,47,115));
 ring(r,6,RGB(248,255,255));
 ring(r,4,RGB(30,125,255));
 ring(3,3,RGB(255,255,255));ring(2,2,RGB(30,125,255));
 BitBlt(dest,0,0,88,88,dc,0,0,SRCCOPY);
 SelectObject(dc,oldBrush);SelectObject(dc,oldBitmap);DeleteObject(bitmap);DeleteDC(dc);
 EndPaint(h,&ps);return 0;
}
void animateMarker(){
 InvalidateRect(marker,nullptr,FALSE);UpdateWindow(marker);
}
