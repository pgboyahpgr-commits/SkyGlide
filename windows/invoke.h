// Activate a named button through its own accessibility provider. Unsupported
// patterns fail closed. Never substitute a mouse click after a failed Invoke.
IUIAutomationElement* invokeTarget=nullptr;
void forgetInvoke(){
 if(invokeTarget)invokeTarget->Release();
 invokeTarget=nullptr;
}
bool buttonPattern(POINT p,const string& label,bool review,Com<IUIAutomationInvokePattern>& pattern){
 Com<IUIAutomationElement> el;
 BOOL hidden=TRUE,secret=TRUE,enabled=FALSE;
 int pid=0;CONTROLTYPEID type{};RECT rect{};BSTR name=nullptr;
 if(!ua||label.empty()||FAILED(ua->ElementFromPoint(p,&el.p))||!el.p||
    FAILED(el->get_CurrentControlType(&type))||type!=UIA_ButtonControlTypeId||
    FAILED(el->get_CurrentProcessId(&pid))||DWORD(pid)!=boundPid||
    FAILED(el->get_CurrentIsPassword(&secret))||secret||
    FAILED(el->get_CurrentIsEnabled(&enabled))||!enabled||
    FAILED(el->get_CurrentIsOffscreen(&hidden))||hidden||
    FAILED(el->get_CurrentBoundingRectangle(&rect))||!PtInRect(&rect,p)||
    FAILED(el->get_CurrentName(&name))||!name)return false;
 bool exact=label==utf(wstring(name,SysStringLen(name)));SysFreeString(name);
 if(!exact||FAILED(el->GetCurrentPatternAs(UIA_InvokePatternId,IID_IUIAutomationInvokePattern,
                                            reinterpret_cast<void**>(&pattern.p)))||!pattern.p)return false;
 if(review){invokeTarget=el.p;el.p=nullptr;return true;}
 BOOL equal=FALSE;
 return invokeTarget&&SUCCEEDED(ua->CompareElements(el.p,invokeTarget,&equal))&&equal;
}
