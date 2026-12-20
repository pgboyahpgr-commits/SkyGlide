// Use the named accessible control at the reviewed point. Labels inside a
// button often hit its Text child. Never guess coordinates or retry an input.
IUIAutomationElement* invokeTarget=nullptr;
bool invokeSelection=false;
void forgetInvoke(){
 if(invokeTarget)invokeTarget->Release();
 invokeTarget=nullptr;invokeSelection=false;
}
struct AccessibleAction {
 Com<IUIAutomationInvokePattern> invoke;
 Com<IUIAutomationSelectionItemPattern> select;
 HRESULT run(){return invoke.p?invoke->Invoke():select.p?select->Select():E_FAIL;}
};
bool buttonPattern(POINT p,const string& label,bool review,AccessibleAction& pattern){
 Com<IUIAutomationElement> el;
 Com<IUIAutomationTreeWalker> parents;
 if(!ua||label.empty()||FAILED(ua->ElementFromPoint(p,&el.p))||!el.p)return false;
 for(int depth=0;depth<4&&el.p;++depth){
  BOOL hidden=TRUE,secret=TRUE,enabled=FALSE;
  int pid=0;CONTROLTYPEID type{};RECT rect{};BSTR name=nullptr;
  if(FAILED(el->get_CurrentControlType(&type))||
     FAILED(el->get_CurrentProcessId(&pid))||DWORD(pid)!=boundPid||
     FAILED(el->get_CurrentIsPassword(&secret))||secret||
     FAILED(el->get_CurrentIsEnabled(&enabled))||!enabled||
     FAILED(el->get_CurrentIsOffscreen(&hidden))||hidden||
     FAILED(el->get_CurrentBoundingRectangle(&rect))||!PtInRect(&rect,p))return false;
  if(type!=UIA_TextControlTypeId&&type!=UIA_ImageControlTypeId&&type!=UIA_GroupControlTypeId){
   if(FAILED(el->get_CurrentName(&name))||!name)return false;
   bool exact=label==utf(wstring(name,SysStringLen(name)));SysFreeString(name);
   if(!exact)return false;
   const bool selection=type==UIA_TabItemControlTypeId||type==UIA_ListItemControlTypeId;
   if(selection){
    if(FAILED(el->GetCurrentPatternAs(UIA_SelectionItemPatternId,IID_IUIAutomationSelectionItemPattern,
       (void**)&pattern.select.p))||!pattern.select.p)return false;
   }else{
    if(type!=UIA_ButtonControlTypeId&&type!=UIA_HyperlinkControlTypeId&&type!=UIA_MenuItemControlTypeId)return false;
    if(FAILED(el->GetCurrentPatternAs(UIA_InvokePatternId,IID_IUIAutomationInvokePattern,
       (void**)&pattern.invoke.p))||!pattern.invoke.p)return false;
   }
   if(review){invokeTarget=el.p;el.p=nullptr;invokeSelection=selection;return true;}
   BOOL equal=FALSE;
   return invokeTarget&&selection==invokeSelection&&SUCCEEDED(ua->CompareElements(el.p,invokeTarget,&equal))&&equal;
  }
  if(!parents.p&&(FAILED(ua->get_ControlViewWalker(&parents.p))||!parents.p))return false;
  IUIAutomationElement* parent=nullptr;
  if(FAILED(parents->GetParentElement(el.p,&parent)))return false;
  el->Release();el.p=parent;
 }
 return false;
}
