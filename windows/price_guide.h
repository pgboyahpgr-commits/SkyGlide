// A one-shot, read-only comparison of static text in one visible browser document.
// No OCR, browser debugging, screenshot, provider, pointer movement or page input.
#include "price_labels.h"
namespace PriceGuide {
struct Row {Prices::Amount amount; RECT box; size_t identity; DWORD pid;};
struct Scan {
 HWND window; DWORD pid; RECT frame; int generation,stamp; DWORD lastInput; ULONGLONG deadline;
 string caption,sequence,error="I couldn't verify this browser's visible price labels."; std::vector<Row> rows;
};
bool busy=false;
bool browser(HWND h){
 auto path=executable(h);auto name=path.substr(path.find_last_of(L"\\/")+1);
 WCHAR cls[100]{};GetClassNameW(h,cls,100);
 return ((!_wcsicmp(name.c_str(),L"chrome.exe")||!_wcsicmp(name.c_str(),L"msedge.exe"))&&!wcscmp(cls,L"Chrome_WidgetWin_1"))||
        (!_wcsicmp(name.c_str(),L"firefox.exe")&&!wcscmp(cls,L"MozillaWindowClass"));
}
bool unchanged(const Scan& s){
 LASTINPUTINFO i{sizeof i};RECT box{};
 return epoch==s.generation&&GetTickCount64()<s.deadline&&GetForegroundWindow()==s.window&&
    GetLastInputInfo(&i)&&i.dwTime==s.lastInput&&processId(s.window)==s.pid&&
    region(s.window,box)&&EqualRect(&box,&s.frame)&&title(s.window)==s.caption;
}
bool condition(IUIAutomation* api,CONTROLTYPEID type,Com<IUIAutomationCondition>& both){
 VARIANT v{};Com<IUIAutomationCondition> control,visible;
 v.vt=VT_I4;v.lVal=type;
 if(FAILED(api->CreatePropertyCondition(UIA_ControlTypePropertyId,v,&control.p)))return false;
 v.vt=VT_BOOL;v.boolVal=VARIANT_FALSE;
 return SUCCEEDED(api->CreatePropertyCondition(UIA_IsOffscreenPropertyId,v,&visible.p))&&
        SUCCEEDED(api->CreateAndCondition(control.p,visible.p,&both.p));
}
bool fits(const RECT& r,const RECT& outer){return !IsRectEmpty(&r)&&r.left>=outer.left&&r.top>=outer.top&&r.right<=outer.right&&r.bottom<=outer.bottom;}
POINT center(const RECT& b){return {b.left+(b.right-b.left)/2,b.top+(b.bottom-b.top)/2};}
enum class Decoration{plain,struck,unknown};
Decoration decoration(IUIAutomationElement* element){
 // Public Windows UIA constants omitted by the MinGW headers in Zig 0.13:
 // UIA_StrikethroughStyleAttributeId and TextDecorationLineStyle_None.
 constexpr TEXTATTRIBUTEID strikeStyle=40026;
 constexpr LONG noLineStyle=0;
 Com<IUIAutomationTextPattern> text;Com<IUIAutomationTextRange> range;
 // Query only this price leaf, not the document's text. Missing or mixed
 // formatting never proves that a price is current.
 if(FAILED(element->GetCurrentPatternAs(UIA_TextPatternId,IID_IUIAutomationTextPattern,(void**)&text.p))||
    !text.p||FAILED(text->get_DocumentRange(&range.p))||!range.p)return Decoration::unknown;
 VARIANT style{};
 auto status=range->GetAttributeValue(strikeStyle,&style);
 Decoration result=Decoration::unknown;
 if(SUCCEEDED(status)&&style.vt==VT_I4){
  result=style.lVal==noLineStyle?Decoration::plain:Decoration::struck;
 }
 VariantClear(&style);return result;
}
// Hit verification does not move the pointer. Recheck the exact label and bounds,
// rather than matching repeating prices on a different card.
bool verify(IUIAutomation* api,const Row& row){
 RECT r{};BOOL off=TRUE,secret=TRUE;CONTROLTYPEID type{};int pid=0;BSTR label=nullptr;
 Com<IUIAutomationElement> hit;
 if(FAILED(api->ElementFromPoint(center(row.box),&hit.p))||!hit.p||
    FAILED(hit->get_CurrentProcessId(&pid))||DWORD(pid)!=row.pid||FAILED(hit->get_CurrentControlType(&type))||type!=UIA_TextControlTypeId||
    FAILED(hit->get_CurrentIsPassword(&secret))||secret||FAILED(hit->get_CurrentIsOffscreen(&off))||off||
    FAILED(hit->get_CurrentBoundingRectangle(&r))||!EqualRect(&r,&row.box)||
    FAILED(hit->get_CurrentName(&label))||!label)return false;
 bool ok=SysStringLen(label)<=120&&hash<wstring>{}(wstring(label,SysStringLen(label)))==row.identity;
 SysFreeString(label);return ok&&decoration(hit.p)==Decoration::plain;
}
void collect(Scan& s){
 Com<IUIAutomation> api;Com<IUIAutomationElement> root,doc;Com<IUIAutomationCondition> docType,textType;
 Com<IUIAutomationElementArray> docs,lines;Com<IUIAutomationCacheRequest> cache;
 if(!unchanged(s)||FAILED(CoCreateInstance(CLSID_CUIAutomation,0,CLSCTX_INPROC_SERVER,IID_IUIAutomation,(void**)&api.p)))return;
 Com<IUIAutomation2> bounded;
 if(SUCCEEDED(api->QueryInterface(IID_IUIAutomation2,(void**)&bounded.p))){
  bounded->put_ConnectionTimeout(750);bounded->put_TransactionTimeout(750);
 }
 if(FAILED(api->ElementFromHandle(s.window,&root.p))||!root.p||!condition(api.p,UIA_DocumentControlTypeId,docType)||
    FAILED(root->FindAll(TreeScope_Descendants,docType.p,&docs.p))||!docs.p)return;
 // Never inspect the labels beside password fields, even when another control has focus.
 Com<IUIAutomationCondition> pw,shown,pwShown;Com<IUIAutomationElement> field;
 VARIANT v{};v.vt=VT_BOOL;v.boolVal=VARIANT_TRUE;
 if(FAILED(api->CreatePropertyCondition(UIA_IsPasswordPropertyId,v,&pw.p)))return;
 v.boolVal=VARIANT_FALSE;
 if(FAILED(api->CreatePropertyCondition(UIA_IsOffscreenPropertyId,v,&shown.p))||
    FAILED(api->CreateAndCondition(pw.p,shown.p,&pwShown.p))||
    FAILED(root->FindFirst(TreeScope_Descendants,pwShown.p,&field.p))||field.p)return;
 int n=0;RECT page{},visible{};
 if(FAILED(docs->get_Length(&n))||n!=1||FAILED(docs->GetElement(0,&doc.p))||!doc.p||
    FAILED(doc->get_CurrentBoundingRectangle(&page))||!IntersectRect(&visible,&page,&s.frame))return;
 if(!condition(api.p,UIA_TextControlTypeId,textType)||FAILED(api->CreateCacheRequest(&cache.p)))return;
 // Do not cache Names: geometry and privacy must pass before reading any label.
 for(auto p:{UIA_IsPasswordPropertyId,UIA_BoundingRectanglePropertyId})if(FAILED(cache->AddProperty(p)))return;
 if(FAILED(doc->FindAllBuildCache(TreeScope_Descendants,textType.p,cache.p,&lines.p))||!lines.p||
    FAILED(lines->get_Length(&n))||n>400)return; // never rank a truncated tree
 for(int i=0;i<n;i++){
  if(!unchanged(s))return;
  Com<IUIAutomationElement> el;BOOL secret=TRUE;RECT r{};BSTR label=nullptr;
  if(FAILED(lines->GetElement(i,&el.p))||!el.p||FAILED(el->get_CachedIsPassword(&secret))||
     FAILED(el->get_CachedBoundingRectangle(&r)))return;
  if(secret||!fits(r,visible)||GetAncestor(WindowFromPoint(center(r)),GA_ROOT)!=s.window)continue;
  if(FAILED(el->get_CurrentName(&label)))return;
  if(!label)continue;
  UINT len=SysStringLen(label);
  // Longer prose isn't retained. Keeping the prefix lets malformed price lines fail closed.
  wstring text(label,min(len,128u));SysFreeString(label);
  Prices::Amount amount{};auto parsed=Prices::parse(text,amount);
  if(parsed==Prices::Kind::irrelevant)continue;
  auto style=decoration(el.p);
  if(style==Decoration::struck)continue;
  if(style!=Decoration::plain){
   s.error="The browser did not expose which labeled prices are crossed out. Nothing marked.";return;
  }
  if(len>120||parsed==Prices::Kind::unclear){
   s.error="A labeled price uses an unclear currency, format or unit. Nothing marked.";return;
  }
  int pid=0;
  if(s.rows.size()>=24||FAILED(el->get_CurrentProcessId(&pid))||pid<=0)return;
  Row row{amount,r,hash<wstring>{}(text),DWORD(pid)};
  if(!verify(api.p,row))return;
  s.rows.push_back(std::move(row));
 }
 // Revalidate every price while still off the main UI thread; cancellation stays responsive.
 for(const auto& row:s.rows)if(!unchanged(s)||!verify(api.p,row))return;
 if(unchanged(s))s.error.clear();
}
void start(const char* id){
 auto refuse=[&](const char* message){reply(web,id,1,quote(message).c_str());};
 if(busy)return refuse("A price check is already running.");
 if(locked||dockTalk||watch.hwnd||!browser(target)||!focus()||protectedFocus()||sensitiveApp(target))
    return refuse("Focus one visible shopping page in Chrome, Edge or Firefox first.");
 RECT frame{};LASTINPUTINFO input{sizeof input};
 if(!region(target,frame)||!GetLastInputInfo(&input))return refuse("I couldn't verify the active browser.");
 // Invalidate any preceding input ticket. This operation never arms one.
 unmark();armed=false;visionTicket=-1;liveTicket=0;bound=nullptr;ticket++;
 auto s=new Scan{target,processId(target),frame,int(epoch),ticket,input.dwTime,GetTickCount64()+4000,title(target),id};
 busy=true;
 thread([s](){
  if(SUCCEEDED(CoInitializeEx(nullptr,COINIT_MULTITHREADED))){collect(*s);CoUninitialize();}
  dispatch(web,[](View,void* data){
   unique_ptr<Scan> s((Scan*)data);busy=false;
   auto fail=[&](const char* text){reply(web,s->sequence.c_str(),1,quote(text).c_str());};
   if(!unchanged(*s)||locked||ticket!=s->stamp||target!=s->window||protectedFocus())
    return fail("The page changed or the check timed out. Ask again when the page is still.");
   if(!s->error.empty())return fail(s->error.c_str());
   vector<Prices::Amount> amounts;for(const auto& row:s->rows)amounts.push_back(row.amount);
   size_t ix=0;
   switch(Prices::lowest(amounts,ix)){
    case Prices::Result::insufficient:return fail("I need at least two visible price labels, such as “Price: ₹499”. Unlabeled amounts aren't ranked.");
    case Prices::Result::mixed:return fail("The labeled prices use different currencies. Nothing marked.");
    case Prices::Result::tie:return fail("More than one visible label has the lowest price. Nothing marked.");
    default:break;
   }
   auto& row=s->rows[ix];POINT p=center(row.box);
   if(!unchanged(*s)||GetAncestor(WindowFromPoint(p),GA_ROOT)!=s->window||!verify(ua,row)||protectedFocus())
    return fail("The price label changed or became covered. Nothing marked.");
   bound=target;boundPid=s->pid;boundTitle=s->caption;area=s->frame;
   int x=MulDiv(p.x-area.left,1000,area.right-area.left),y=MulDiv(p.y-area.top,1000,area.bottom-area.top);
   if(!PtInRect(&row.box,xy(x,y))||x<0||y<0||x>=1000||y>=1000)return fail("Move the price label away from the edge and try again.");
   vector<string> args(12);args[3]="160";
   args[4]=to_string(x)+","+to_string(y)+",@underline,Lowest labeled: "+utf(row.amount.display);
   RECT anchored{};
   if(!Ink::start(args,row.pid)||Ink::items.size()!=1||Ink::items[0].identity!=row.identity||
      !Ink::anchorRect(Ink::items[0],anchored,false)||!EqualRect(&row.box,&anchored)||!unchanged(*s)){
    Ink::clear();return fail("I couldn't anchor a mark to that price. Nothing was changed.");
   }
   Ink::items[0].freezeAt=row.box;Ink::items[0].inputAt=s->lastInput;Ink::items[0].fixedPrice=true;
   reply(web,s->sequence.c_str(),0,to_string(amounts.size()).c_str());
  },s);
 }).detach();
}
}
