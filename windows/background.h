// A background grant authorizes one named window geometry change only.
// Never activate the window, change stacking order or dispatch app input.
namespace Background {
struct Move {
 HWND window=nullptr,front=nullptr;
 DWORD pid=0;
 string caption;
 RECT before{},after{};
 int token=0;
 ULONGLONG expires=0,started=0;
 bool undo=false,retried=false;
};
Move pending;
vector<Move> history;
bool sameWindow(const Move& m){
 return m.window&&m.pid&&appWindow(m.window)&&valid(m.window)&&!IsZoomed(m.window)&&
   processId(m.window)==m.pid&&title(m.window)==m.caption&&IsWindowEnabled(m.window);
}
bool safe(const Move& m){
 LASTINPUTINFO input{sizeof input};
 return !locked&&m.front==target&&GetForegroundWindow()==m.front&&m.window!=target&&
  sameWindow(m)&&GetLastInputInfo(&input)&&input.dwTime==armedAt;
}
bool prepare(string query,string operation){
 pending={};
 if(!focus()||watch.hwnd||protectedFocus()||sensitiveApp(target))return false;
 Move m;
 if(operation=="undo"){
  if(history.empty()||!query.empty())return false;
  m=history.back();std::swap(m.before,m.after);m.undo=true;
  m.started=0;m.retried=false;
 }else{
  m.window=windowForSwitch(query);
  if(!m.window||!GetWindowRect(m.window,&m.before)||!layoutRect(m.window,operation,m.after))return false;
  m.pid=processId(m.window);m.caption=title(m.window);
 }
 RECT actual{};
 if(m.window==target||!sameWindow(m)||!GetWindowRect(m.window,&actual)||!EqualRect(&m.before,&actual)||
    EqualRect(&m.before,&m.after)||!MonitorFromRect(&m.after,MONITOR_DEFAULTTONULL)||
    m.caption.find("SkyGlide settings")!=string::npos||GetWindowTextLengthW(m.window)>=199)return false;
 for(auto ch:wide(m.caption))if(ch<32||(ch>=0x202a&&ch<=0x202e)||(ch>=0x2066&&ch<=0x2069))return false;
 m.token=++ticket;m.front=target;m.expires=GetTickCount64()+30000;pending=m;
 return true;
}
bool place(const Move& m){
 RECT r=m.after;
 return safe(m)&&SetWindowPos(m.window,nullptr,r.left,r.top,r.right-r.left,r.bottom-r.top,
   SWP_ASYNCWINDOWPOS|SWP_NOZORDER|SWP_NOACTIVATE|SWP_NOOWNERZORDER);
}
string advance(string token,bool begin){
 auto& m=pending;
 RECT current{};
 if(!m.window||ticket!=m.token||token!=to_string(m.token)||watch.hwnd||GetTickCount64()>=m.expires||
    !sameWindow(m)||!GetWindowRect(m.window,&current))return "changed";
 if(begin){
  if(m.started||!armed||!EqualRect(&current,&m.before)||!focus()||protectedFocus()||!place(m))return "changed";
  m.started=GetTickCount64();m.retried=false;
  return "waiting";
 }
 if(!m.started||!safe(m))return "changed";
 if(EqualRect(&current,&m.after)){
  if(m.undo)history.pop_back();
  else{
   if(history.size()==12)history.erase(history.begin());
   history.push_back(m);
  }
  return "verified";
 }
 auto age=GetTickCount64()-m.started;
 if(age>1800)return "changed";
 // Retry only if the app still has exactly the reviewed starting geometry.
 if(age>=450&&!m.retried&&EqualRect(&current,&m.before)){
  m.retried=true;
  if(!place(m))return "changed";
 }
 return "waiting";
}
}
