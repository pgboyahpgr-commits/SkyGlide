// A background grant authorizes one placement or one vertical page scroll.
// Never activate the window, change stacking order or send mouse or keyboard input.
namespace Background {
struct Move {
 HWND window=nullptr,front=nullptr;
 DWORD pid=0;
 string caption;
 RECT before{},after{};
 int token=0;
 ULONGLONG expires=0,started=0;
 shared_ptr<IUIAutomation2> client;
 shared_ptr<IUIAutomationElement> pane;
 shared_ptr<IUIAutomationScrollPattern> provider;
 int direction=0;
 double position=0;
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
// A single visible, non-password vertical scroll provider in this process.
// Re-resolve on approval and compare UIA identity, geometry and starting position.
// Ambiguous panes, virtualized replacements and unsupported controls fail closed.
bool paneFor(Move& m,Com<IUIAutomationScrollPattern>& pattern,bool review){
 // UIA normally focuses a control before changing it. Use a dedicated
 // no-focus client for both discovery and dispatch, never the shared
 // client used for foreground controls. Refuse if this setting is absent.
 if(review){
  Com<IUIAutomation2> client;
  if(FAILED(CoCreateInstance(CLSID_CUIAutomation8,nullptr,CLSCTX_INPROC_SERVER,
      IID_IUIAutomation2,(void**)&client.p))||!client.p||FAILED(client->put_AutoSetFocus(FALSE)))return false;
  m.client.reset(client.p,[](IUIAutomation2* p){p->Release();});client.p=nullptr;
 }
 BOOL autoFocus=TRUE;
 if(!m.client||FAILED(m.client->get_AutoSetFocus(&autoFocus))||autoFocus)return false;
 Com<IUIAutomationElement> root;
 Com<IUIAutomationCondition> cond;
 Com<IUIAutomationElementArray> list;
 VARIANT available{};available.vt=VT_BOOL;available.boolVal=VARIANT_TRUE;
 int count=0;
 if(FAILED(m.client->ElementFromHandle(m.window,&root.p))||!root.p||
    FAILED(m.client->CreatePropertyCondition(UIA_IsScrollPatternAvailablePropertyId,available,&cond.p))||!cond.p||
    FAILED(root->FindAll(TreeScope_Subtree,cond.p,&list.p))||!list.p||
    FAILED(list->get_Length(&count))||count>32)return false;
 for(int i=0;i<count;i++){
  Com<IUIAutomationElement> item;
  Com<IUIAutomationScrollPattern> scroll;
  BOOL hidden=TRUE,vertical=FALSE,secret=TRUE,enabled=FALSE;
  int pid=0;double position=-1;
  if(FAILED(list->GetElement(i,&item.p))||!item.p||FAILED(item->get_CurrentIsOffscreen(&hidden)))return false;
  if(hidden)continue;
  if(FAILED(item->GetCurrentPatternAs(UIA_ScrollPatternId,IID_IUIAutomationScrollPattern,(void**)&scroll.p))||
     !scroll.p||FAILED(scroll->get_CurrentVerticallyScrollable(&vertical)))return false;
  if(!vertical)continue;
  if(pattern.p||FAILED(item->get_CurrentProcessId(&pid))||DWORD(pid)!=m.pid||
     FAILED(item->get_CurrentIsPassword(&secret))||secret||
     FAILED(item->get_CurrentIsEnabled(&enabled))||!enabled||
     FAILED(scroll->get_CurrentVerticalScrollPercent(&position))||!(position>=0&&position<=100))return false;
  if(review){
   if(m.direction>0?position>=100:position<=0)return false;
   m.position=position;
   m.pane.reset(item.p,[](IUIAutomationElement* p){p->Release();});item.p=nullptr;
  }else{
   BOOL equal=FALSE;
   if(!m.pane||FAILED(m.client->CompareElements(m.pane.get(),item.p,&equal))||!equal)return false;
   if(position!=m.position)return false;
  }
  pattern.p=scroll.p;scroll.p=nullptr;
 }
 return pattern.p!=nullptr;
}
string scrollOnce(Move m,bool begin){
 RECT now{};
 auto current=[&]{
  return pending.token==m.token&&ticket==m.token&&GetTickCount64()<m.expires&&
         !watch.hwnd&&safe(m)&&GetWindowRect(m.window,&now)&&EqualRect(&now,&m.before);
 };
 if(begin==bool(m.started))return "expired";
 if(begin&&(!armed||!focus()))return "review expired";
 if(!current()||protectedFocus())return "focus or input changed";
 if(begin){
  Com<IUIAutomationScrollPattern> pattern;
  if(!paneFor(m,pattern,false))return "pane changed";
  double view=0;
  if(FAILED(pattern->get_CurrentVerticalViewSize(&view))||!(view>0&&view<100))return "unknown page size";
  // View size is a percentage of the whole document. Scroll percent is
  // measured over just the remaining travel (document minus viewport).
  double destination=clamp(m.position+m.direction*100.*view/(100.-view),0.,100.);
  if(!armed||!current()||destination==m.position)return "window changed";
  pending.started=GetTickCount64();
  pending.provider.reset(pattern.p,[](IUIAutomationScrollPattern* p){p->Release();});
  pattern.p=nullptr;
  auto provider=pending.provider;
  // -1 leaves the horizontal position untouched. Never dispatch a second
  // operation if the provider refuses or verification times out.
  if(FAILED(provider->SetScrollPercent(-1.,destination)))return "unsupported scroll";
  if(GetForegroundWindow()!=m.front)return "app took focus";
  return current()?"waiting":"input or window changed";
 }
 // Probe the exact object that received the request. A fresh subtree walk
 // can encounter recycled children while the app is rendering a new page.
 double observed=-1;
 if(!m.provider||FAILED(m.provider->get_CurrentVerticalScrollPercent(&observed))||
     !(observed>=0&&observed<=100)||!current())return "pane unavailable";
 if((observed-m.position)*m.direction>0)return "verified";
 return observed==m.position&&GetTickCount64()-m.started<1100?"waiting":"position unchanged";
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
  if(!m.window||!GetWindowRect(m.window,&m.before))return false;
  if(operation=="scroll down"||operation=="scroll up"){
   m.direction=operation=="scroll down"?1:-1;
   m.after=m.before;
  }else if(!layoutRect(m.window,operation,m.after))return false;
  m.pid=processId(m.window);m.caption=title(m.window);
 }
 RECT actual{};
 if(m.window==target||!sameWindow(m)||!GetWindowRect(m.window,&actual)||!EqualRect(&m.before,&actual)||
    (!m.direction&&EqualRect(&m.before,&m.after))||!MonitorFromRect(&m.after,MONITOR_DEFAULTTONULL)||
    m.caption.find("SkyGlide settings")!=string::npos||GetWindowTextLengthW(m.window)>=199)return false;
 for(auto ch:wide(m.caption))if(ch<32||(ch>=0x202a&&ch<=0x202e)||(ch>=0x2066&&ch<=0x2069))return false;
 if(m.direction){
  Com<IUIAutomationScrollPattern> pattern;
  if(!paneFor(m,pattern,true)||!sameWindow(m)||GetForegroundWindow()!=target)return false;
 }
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
 if(m.direction)return scrollOnce(m,begin);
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
