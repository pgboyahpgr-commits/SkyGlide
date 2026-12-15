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
 if(IsZoomed(w))ShowWindow(w,SW_RESTORE);
 int inset=8,top=80;
 int x=op=="center"?ww/8:op=="snap right"?ww/2:0;
 int width=op=="center"?3*ww/4:ww/2;
 return SetWindowPos(w,nullptr,r.left+x+inset,r.top+top,width-2*inset,hh-top-6,SWP_NOZORDER|SWP_NOACTIVATE);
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
bool searchWeb(string query){
 if(query.empty()||query.size()>600)return false;
 string link="https://www.google.com/search?q=";
 for(unsigned char c:query){
 if((c>='0'&&c<='9')||(c>='a'&&c<='z')||(c>='A'&&c<='Z'))link+=c;
 else{char hex[4];snprintf(hex,4,"%%%02X",c);link+=hex;}}
 return (INT_PTR)ShellExecuteW(bar,L"open",wide(link).c_str(),nullptr,nullptr,SW_SHOWNORMAL)>32;
}
LRESULT CALLBACK gridProc(HWND h,UINT m,WPARAM w,LPARAM l){
 if(m==WM_NCHITTEST)return HTTRANSPARENT;
 if(m!=WM_PAINT)return DefWindowProc(h,m,w,l);
 PAINTSTRUCT paint;HDC dc=BeginPaint(h,&paint);
 RECT r;GetClientRect(h,&r);FillRect(dc,&r,(HBRUSH)GetStockObject(BLACK_BRUSH));
 auto brush=CreateSolidBrush(RGB(22,45,80));auto pen=CreatePen(PS_SOLID,1,RGB(132,226,255));
 auto oldP=SelectObject(dc,pen),oldB=SelectObject(dc,brush);
 auto font=CreateFont(17,0,0,0,600,0,0,0,DEFAULT_CHARSET,0,0,CLEARTYPE_QUALITY,0,L"Segoe UI");
 auto oldF=SelectObject(dc,font);SetBkMode(dc,TRANSPARENT);SetTextColor(dc,RGB(255,255,255));
 for(int i=0;i<60;i++){
 int x=(i%10*2+1)*r.right/20,y=(i/10*2+1)*r.bottom/12;
 RoundRect(dc,x-17,y-13,x+17,y+13,13,13);RECT label{x-16,y-12,x+16,y+12};
 DrawText(dc,to_wstring(i+1).c_str(),-1,&label,DT_CENTER|DT_SINGLELINE|DT_VCENTER);
 }
 SelectObject(dc,oldP);SelectObject(dc,oldB);SelectObject(dc,oldF);DeleteObject(brush);DeleteObject(pen);DeleteObject(font);EndPaint(h,&paint);
 return 0;
}
void hideGrid(){ShowWindow(grid,SW_HIDE);KillTimer(bar,4);}
void showGrid(){
 SetWindowPos(grid,HWND_TOPMOST,area.left,area.top,area.right-area.left,area.bottom-area.top,SWP_NOACTIVATE|SWP_SHOWWINDOW);
 InvalidateRect(grid,nullptr,TRUE);SetTimer(bar,4,16000,nullptr);
}
void animateMarker(){
 DWORD age=GetTickCount()-ping;
 int radius=19+int(13*exp(-age/220.)+2*cos(age/190.));
 int size=radius*2;
 HRGN outline=CreateEllipticRgn(0,0,size,size),inside=CreateEllipticRgn(4,4,size-4,size-4);
 CombineRgn(outline,outline,inside,RGN_DIFF);DeleteObject(inside);
 SetWindowRgn(marker,outline,TRUE);
 SetWindowPos(marker,HWND_TOPMOST,markPoint.x-radius,markPoint.y-radius,size,size,SWP_NOACTIVATE|SWP_SHOWWINDOW);
}
