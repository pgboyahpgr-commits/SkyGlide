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
 shared_ptr<IUIAutomationElement> pane;
 int direction=0;
 double position=0,observed=0;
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
 Com<IUIAutomationElement> root;
 Com<IUIAutomationCondition> cond;
 Com<IUIAutomationElementArray> list;
 VARIANT available{};available.vt=VT_BOOL;available.boolVal=VARIANT_TRUE;
 int count=0;
 if(!ua||FAILED(ua->ElementFromHandle(m.window,&root.p))||!root.p||
    FAILED(ua->CreatePropertyCondition(UIA_IsScrollPatternAvailablePropertyId,available,&cond.p))||!cond.p||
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
   if(!m.pane||FAILED(ua->CompareElements(m.pane.get(),item.p,&equal))||!equal)return false;
   if(!m.started&&position!=m.position)return false;
   if(m.started)m.observed=position;
  }
  pattern.p=scroll.p;scroll.p=nullptr;
 }
 return pattern.p!=nullptr;
}
string scrollOnce(Move m,bool begin){
 Com<IUIAutomationScrollPattern> pattern;
 RECT now{};
 auto current=[&]{
  return pending.token==m.token&&ticket==m.token&&GetTickCount64()<m.expires&&
         !watch.hwnd&&safe(m)&&GetWindowRect(m.window,&now)&&EqualRect(&now,&m.before);
 };
 if(begin==bool(m.started)||!safe(m)||protectedFocus()||!paneFor(m,pattern,false)||!current())return "changed";
 if(begin){
  if(!armed)return "changed";
  pending.started=GetTickCount64();
  if(FAILED(pattern->Scroll(ScrollAmount_NoAmount,
      m.direction>0?ScrollAmount_LargeIncrement:ScrollAmount_LargeDecrement))||!current())return "changed";
  return "waiting";
 }
 if((m.observed-m.position)*m.direction>0)return "verified";
 return m.observed==m.position&&GetTickCount64()-m.started<1100?"waiting":"changed";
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
