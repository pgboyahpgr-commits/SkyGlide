// Watch permissions apply to exactly one foreground window for a bounded session.
// No bitmap or UIA text is retained in the observation history.
struct Observation {
 HWND hwnd=nullptr;
 DWORD pid=0;
 wstring path;
 ULONGLONG expires=0;
 unsigned version=0;
 string provider;
 string pinnedTitle;
 int remaining=0;
 ULONGLONG nextScan=0;
};
Observation watch;
bool reading=false;
unsigned liveTicket=0;
void endWatch(){
 KillTimer(bar,7);
 watch={nullptr,0,{},0,watch.version+1};
}
bool approved(const Observation& w){
 HWND active=GetForegroundWindow();
 return !locked&&w.hwnd&&valid(w.hwnd)&&target==w.hwnd&&
   (active==bar||active==w.hwnd)&&GetTickCount64()<w.expires&&
   (w.pinnedTitle.empty()||title(w.hwnd)==w.pinnedTitle)&&processId(w.hwnd)==w.pid&&executable(w.hwnd)==w.path;
}
// Bound cross-process work to one in-flight query. Only the UI thread can
// publish results, after confirming the grant still applies.
struct Summary {
 unsigned version;
 bool ok=false,error=false;
 RECT area{};
 POINT hint{};
 unsigned count=0;
 size_t cells[9]{};
};
void observe(){
 if(!approved(watch)){
  endWatch();event("watchEnd");return;
 }
 if(reading)return;
 reading=true;
 thread([w=watch](){
  auto sample=new Summary{w.version};
  if(SUCCEEDED(CoInitializeEx(nullptr,COINIT_MULTITHREADED))){
   [&](){
    Com<IUIAutomation> api;
    Com<IUIAutomationElement> root,field;
    Com<IUIAutomationCacheRequest> cache;
    Com<IUIAutomationCondition> visible;
    Com<IUIAutomationElementArray> list;
    RECT box;BOOL secret=TRUE;
    if(!region(w.hwnd,box)||FAILED(CoCreateInstance(CLSID_CUIAutomation,0,CLSCTX_INPROC_SERVER,IID_IUIAutomation,(void**)&api.p))||
       FAILED(api->GetFocusedElement(&field.p))||!field.p||FAILED(field->get_CurrentIsPassword(&secret))||secret||
       FAILED(api->ElementFromHandle(w.hwnd,&root.p))||!root.p||FAILED(api->CreateCacheRequest(&cache.p)))return;
    for(auto prop:{UIA_NamePropertyId,UIA_ControlTypePropertyId,UIA_IsPasswordPropertyId,UIA_BoundingRectanglePropertyId})
     if(FAILED(cache->AddProperty(prop)))return;
    VARIANT v{};v.vt=VT_BOOL;v.boolVal=VARIANT_FALSE;
    if(FAILED(api->CreatePropertyCondition(UIA_IsOffscreenPropertyId,v,&visible.p))||
       FAILED(root->FindAllBuildCache(TreeScope_Descendants,visible.p,cache.p,&list.p))||!list.p)return;
    sample->area=box;
    int n=0;if(FAILED(list->get_Length(&n))||n>1500)return;
    for(int i=0;i<n;i++){
     Com<IUIAutomationElement> el;
     CONTROLTYPEID type{};RECT r{},clip{};BSTR label=nullptr;
     if(FAILED(list->GetElement(i,&el.p))||!el.p||FAILED(el->get_CachedIsPassword(&secret))||secret||
        FAILED(el->get_CachedControlType(&type))||type==UIA_EditControlTypeId||
        FAILED(el->get_CachedBoundingRectangle(&r))||!IntersectRect(&clip,&r,&box))continue;
     if(FAILED(el->get_CachedName(&label))||!label)continue;
     wstring name(label,min(256u,SysStringLen(label)));SysFreeString(label);
     if(name.empty())continue;
     CharLowerBuffW(name.data(),name.size());
     if(!sample->error&&(name.find(L"error")!=wstring::npos||name.find(L"failed")!=wstring::npos||
                   name.find(L"exception")!=wstring::npos)){
      sample->error=true;
      sample->hint={(clip.left+clip.right)/2,(clip.top+clip.bottom)/2};
     }
     int x=((clip.left+clip.right)/2-box.left)*3/(box.right-box.left);
     int y=((clip.top+clip.bottom)/2-box.top)*3/(box.bottom-box.top);
     auto& cell=sample->cells[3*y+x];
     cell=cell*31+hash<wstring>{}(name)+type+31*r.left+r.top;
     sample->count++;
    }
    sample->ok=true;
   }();
   CoUninitialize();
  }
  dispatch(web,[](View,void* data){
   unique_ptr<Summary> result((Summary*)data);
   reading=false;
   if(result->version!=watch.version)return;
   if(!result->ok||!approved(watch)){endWatch();event("watchEnd");return;}
   static Summary previous{};
   int changed=0;
   for(int i=0;i<9;i++)if(result->cells[i]!=previous.cells[i])changed|=1<<i;
   bool first=previous.version!=result->version;
   if(first||changed||result->error!=previous.error){
    event("observation",to_string(result->count)+"|"+to_string(first?0:changed)+"|"+(result->error?"1":"0"));
    // Only a local visual hint. Never turn accessibility text into a command.
    RECT current{};
    if(!watch.provider.empty()&&result->error&&(first||!previous.error)&&
       GetForegroundWindow()==watch.hwnd&&region(watch.hwnd,current)&&EqualRect(&current,&result->area)&&
       GetAncestor(WindowFromPoint(result->hint),GA_ROOT)==watch.hwnd&&!Ink::active()&&!IsWindowVisible(marker)){
     mark(result->hint,"arrow","Possible error",220,false);
    }
    previous=*result;
   }
  },sample);
 }).detach();
}
// Redact UIA password bounds before encoding. Refuse an incomplete privacy
// scan and any overlapping foreign top-level windows, including pop-ups.
bool masksFor(HWND h,RECT frame,vector<RECT>& masks){
 if(!ua)return false;
 Com<IUIAutomationElement> root;Com<IUIAutomationCondition> cond;Com<IUIAutomationElementArray> fields;
 VARIANT v{};v.vt=VT_BOOL;v.boolVal=VARIANT_TRUE;
 if(FAILED(ua->ElementFromHandle(h,&root.p))||!root.p||
    FAILED(ua->CreatePropertyCondition(UIA_IsPasswordPropertyId,v,&cond.p))||
    FAILED(root->FindAll(TreeScope_Descendants,cond.p,&fields.p))||!fields.p)return false;
 int n=0;if(FAILED(fields->get_Length(&n))||n>128)return false;
 for(int i=0;i<n;i++){
  Com<IUIAutomationElement> field;BOOL hidden=FALSE;RECT r{};
  if(FAILED(fields->GetElement(i,&field.p))||!field.p||FAILED(field->get_CurrentIsOffscreen(&hidden)))return false;
  if(hidden)continue;
  if(FAILED(field->get_CurrentBoundingRectangle(&r))||IsRectEmpty(&r))return false;
  InflateRect(&r,8,8);masks.push_back(r);
 }
 for(HWND other=GetWindow(h,GW_HWNDPREV);other;other=GetWindow(other,GW_HWNDPREV)){
  if(!IsWindowVisible(other)||IsIconic(other)||processId(other)==GetCurrentProcessId())continue;
  DWORD hidden=0;RECT covered{},overlap{};
  if(SUCCEEDED(DwmGetWindowAttribute(other,DWMWA_CLOAKED,&hidden,sizeof hidden))&&hidden)continue;
  if(!GetWindowRect(other,&covered))return false;
  if(IntersectRect(&overlap,&frame,&covered))masks.push_back(overlap);
 }
 return true;
}
