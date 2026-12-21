// Only the Calculator window verified by the launcher may receive math input.
// Address buttons by AutomationId so a focus change never redirects keystrokes.
namespace Calculator {
wstring button(char key){
 if(key>='0'&&key<='9')return L"num"+to_wstring(key-'0')+L"Button";
 switch(key){
  case 'C':return L"clearButton";
  case '.':return L"decimalSeparatorButton";
  case '+':return L"plusButton";
  case '-':return L"minusButton";
  case '*':return L"multiplyButton";
  case '/':return L"divideButton";
  case '=':return L"equalButton";
 }
 return {};
}
bool control(IUIAutomation* api,HWND hwnd,const wstring& name,IUIAutomationElement** out){
 if(!api||name.empty())return false;
 Com<IUIAutomationElement> root;
 Com<IUIAutomationCondition> cond;
 if(FAILED(api->ElementFromHandle(hwnd,&root.p))||!root.p)return false;
 VARIANT id{};id.vt=VT_BSTR;id.bstrVal=SysAllocString(name.c_str());
 if(!id.bstrVal)return false;
 HRESULT status=api->CreatePropertyCondition(UIA_AutomationIdPropertyId,id,&cond.p);
 SysFreeString(id.bstrVal);
 return SUCCEEDED(status)&&cond.p&&SUCCEEDED(root->FindFirst(TreeScope_Descendants,cond.p,out))&&*out;
}
wstring display(IUIAutomation* api,HWND hwnd){
 Com<IUIAutomationElement> field;
 if(!control(api,hwnd,L"CalculatorResults",&field.p))return {};
 BSTR name=nullptr;
 if(FAILED(field->get_CurrentName(&name))||!name)return {};
 wstring result(name);SysFreeString(name);
 return result;
}
template<class Current>
bool press(IUIAutomation* api,HWND hwnd,char key,Current current){
 Com<IUIAutomationElement> element;
 Com<IUIAutomationInvokePattern> action;
 BOOL enabled=FALSE,hidden=TRUE;
 return control(api,hwnd,button(key),&element.p)&&
     SUCCEEDED(element->get_CurrentIsEnabled(&enabled))&&enabled&&
     SUCCEEDED(element->get_CurrentIsOffscreen(&hidden))&&!hidden&&
     SUCCEEDED(element->GetCurrentPatternAs(UIA_InvokePatternId,IID_IUIAutomationInvokePattern,(void**)&action.p))&&
     action.p&&current()&&SUCCEEDED(action->Invoke());
}
}
