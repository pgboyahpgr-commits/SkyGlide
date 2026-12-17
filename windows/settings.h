// The loopback companion manages settings only. It has no input or capture routes.
#include "settings_page.h"
struct Prefs{string provider="basic",model="",flags="000000",key="";};
Prefs prefs;
mutex prefsMutex;
const wchar_t* reg=L"Software\\GlideCue";
bool hosted(const string& provider){return provider=="cloud"||provider=="gemini"||provider=="claude";}
// Read a key only for its selected host, under the same lock as the check.
// In particular the OpenAI speech route must never receive a Gemini key.
string providerKey(const string& provider){
 lock_guard<mutex> lock(prefsMutex);
 return prefs.provider==provider?prefs.key:"";
}
string configJSON(){
 lock_guard<mutex> lock(prefsMutex);
 return "{\"provider\":"+quote(prefs.provider)+",\"model\":"+quote(prefs.model)+",\"flags\":"+quote(prefs.flags)+",\"hasKey\":"+(prefs.key.empty()?"false":"true")+"}";
}
bool validPrefs(const Prefs& p){
 if(p.flags.size()!=6||p.flags.find_first_not_of("01")!=string::npos)return false;
 if(p.provider!="basic"&&p.provider!="local"&&p.provider!="studio"&&!hosted(p.provider))return false;
 if(p.provider!="basic"&&(p.model.empty()||p.model.size()>100))return false;
 for(unsigned char c:p.model)if(!isalnum(c)&&string("_.:-/").find(c)==string::npos)return false;
 if(hosted(p.provider)&&(p.model.find('/')!=string::npos||p.model=="."||p.model==".."))return false;
 if(p.provider=="gemini"&&p.model.rfind("gemini-",0)!=0)return false;
 if(p.provider=="claude"&&p.model.rfind("claude-",0)!=0)return false;
 if(p.provider=="cloud"&&(p.model.rfind("gemini",0)==0||p.model.rfind("claude-",0)==0))return false;
 if(!hosted(p.provider)&&!p.key.empty())return false;
 if(p.key.size()>512)return false;
 for(unsigned char c:p.key)if(c<33||c>126)return false;
 return true;
}
void readConfig(){
 BYTE data[4096];DWORD n=sizeof data;
 if(RegGetValueW(HKEY_CURRENT_USER,reg,L"Settings",RRF_RT_REG_BINARY,nullptr,data,&n))return;
 DATA_BLOB in{n,data},out{};
 if(!CryptUnprotectData(&in,nullptr,nullptr,nullptr,nullptr,CRYPTPROTECT_UI_FORBIDDEN,&out))return;
 string raw((char*)out.pbData,out.cbData);SecureZeroMemory(out.pbData,out.cbData);LocalFree(out.pbData);
 istringstream s(raw);Prefs p;
 if(!getline(s,p.provider)||!getline(s,p.model)||!getline(s,p.flags))return;
 getline(s,p.key);
 if(validPrefs(p)){if(hosted(p.provider)&&p.key.empty())p=Prefs{};prefs=p;}
}
bool writeConfig(Prefs p){
 string raw=p.provider+"\n"+p.model+"\n"+p.flags+"\n"+(p.flags[5]=='1'?p.key:"");
 DATA_BLOB in{DWORD(raw.size()),(BYTE*)raw.data()},out{};
 if(!CryptProtectData(&in,L"SkyGlide",nullptr,nullptr,nullptr,CRYPTPROTECT_UI_FORBIDDEN,&out))return false;
 auto ok=RegSetKeyValueW(HKEY_CURRENT_USER,reg,L"Settings",REG_BINARY,out.pbData,out.cbData)==ERROR_SUCCESS;
 LocalFree(out.pbData);
 if(ok){lock_guard<mutex> lock(prefsMutex);prefs=p;}
 return ok;
}
string probe(Prefs p){
 if(p.provider=="basic")return "Offline controls are available. No service is required.";
 bool local=p.provider=="local",gemini=p.provider=="gemini",studio=p.provider=="studio",claude=p.provider=="claude";
 Handle s{WinHttpOpen(L"SkyGlide/0.12",WINHTTP_ACCESS_TYPE_NO_PROXY,nullptr,nullptr,0)};
 if(!s.h)return "Network unavailable.";
 WinHttpSetTimeouts(s.h,3000,3000,5000,7000);
 Handle c{WinHttpConnect(s.h,(local||studio)?L"127.0.0.1":claude?L"api.anthropic.com":gemini?L"generativelanguage.googleapis.com":L"api.openai.com",studio?1234:local?11434:443,0)};
 wstring path=studio?L"/v1/models":local?L"/api/show":(gemini?L"/v1beta/models/":L"/v1/models/")+wide(p.model);
 Handle r{WinHttpOpenRequest(c.h,local?L"POST":L"GET",path.c_str(),nullptr,nullptr,nullptr,local||studio?0:WINHTTP_FLAG_SECURE)};
 DWORD policy=WINHTTP_OPTION_REDIRECT_POLICY_NEVER;
 wstring header=local||studio?L"Content-Type: application/json\r\n":(claude?L"anthropic-version: 2023-06-01\r\nx-api-key: ":gemini?L"x-goog-api-key: ":L"Authorization: Bearer ")+wide(p.key)+L"\r\n";
 string data=local?"{\"model\":"+quote(p.model)+"}":"";
 if(!r.h||!WinHttpSetOption(r.h,WINHTTP_OPTION_REDIRECT_POLICY,&policy,sizeof policy)||
 !WinHttpSendRequest(r.h,header.c_str(),-1,data.empty()?nullptr:data.data(),data.size(),data.size(),0)||!WinHttpReceiveResponse(r.h,0))
 return studio?"Start the LM Studio server on port 1234.":local?"Ollama is not responding on port 11434.":"Could not reach the selected provider.";
 DWORD status=0,len=sizeof status;
 WinHttpQueryHeaders(r.h,WINHTTP_QUERY_STATUS_CODE|WINHTTP_QUERY_FLAG_NUMBER,nullptr,&status,&len,nullptr);
 if(status==200&&studio)return "LM Studio reachable. Check your loaded model ID.";
 if(status==200)return "Model found. Vision support was not tested.";
 if(status==401||status==403)return "Access denied. Check the key and permissions.";
 if(status==404)return "Model not found. Check its name or install it locally.";
 return "Connection check returned HTTP "+to_string(status)+".";
}
// A pull can take minutes. Keep settings and the desktop responsive.
atomic<int> pullState{0};
string localInstall(string body){
 MEMORYSTATUSEX info{sizeof info};GlobalMemoryStatusEx(&info);
 int ram=int((info.ullTotalPhys+(1ULL<<29))>>30);
 string model=ram>=16?"qwen2.5vl:7b":"qwen2.5vl:3b";
 if(body=="install|"+model){
  int state=pullState.load();
  if(state!=1&&pullState.compare_exchange_strong(state,1)){
   thread([model](){
    Handle ses{WinHttpOpen(L"SkyGlide/0.12",WINHTTP_ACCESS_TYPE_NO_PROXY,nullptr,nullptr,0)};
    WinHttpSetTimeouts(ses.h,3000,3000,5000,120000);
    Handle conn{WinHttpConnect(ses.h,L"127.0.0.1",11434,0)};
    Handle req{WinHttpOpenRequest(conn.h,L"POST",L"/api/pull",nullptr,nullptr,nullptr,0)};
    DWORD policy=WINHTTP_OPTION_REDIRECT_POLICY_NEVER,status=0,n=sizeof status;
    string data="{\"model\":"+quote(model)+",\"stream\":true}";
    struct Finish { ~Finish(){if(pullState==1)pullState=-1;} } finish;
    if(!req.h||!WinHttpSetOption(req.h,WINHTTP_OPTION_REDIRECT_POLICY,&policy,sizeof policy)||
       !WinHttpSendRequest(req.h,L"Content-Type: application/json\r\n",-1,data.data(),data.size(),data.size(),0)||
       !WinHttpReceiveResponse(req.h,0)||!WinHttpQueryHeaders(req.h,WINHTTP_QUERY_STATUS_CODE|WINHTTP_QUERY_FLAG_NUMBER,nullptr,&status,&n,nullptr)||status!=200)return;
    string tail;char buffer[4096];auto start=GetTickCount64();
    while(GetTickCount64()-start<3600000&&WinHttpReadData(req.h,buffer,sizeof buffer,&n)){
     if(!n){
      if(tail.find("\"status\":\"success\"")!=string::npos)pullState=2;
      return;
     }
     tail.append(buffer,n);
     if(tail.size()>8192)tail.erase(0,tail.size()-4096);
    }
   }).detach();
  }
 }
 return "{\"ram\":"+to_string(ram)+",\"model\":"+quote(model)+",\"state\":"+to_string(pullState.load())+"}";
}
string settingRequest(string body){
 if(body=="hardware"||body.rfind("install|",0)==0)return localInstall(body);
 if(body=="read")return configJSON();
 if(body=="health"){
 // Only report availability. Never start recording or capture the desktop.
 auto flag=[](bool b)->string{return b?"true":"false";};
 return "{\"audio\":"+flag(waveInGetNumDevs()>0)+",\"voice\":"+flag(voice!=nullptr)+
 ",\"automation\":"+flag(ua!=nullptr)+",\"dock\":"+flag(dock!=nullptr)+
 ",\"keys\":["+flag(hotkeys[0])+","+flag(hotkeys[1])+","+flag(hotkeys[2])+","+flag(hotkeys[3])+"]}";
 }
 if(count(body.begin(),body.end(),'|')!=5)return quote("Invalid settings.");
 auto f=unpack("[\""+body+"\"]");
 if(f[5]!="keep"||(f[0]!="test"&&f[0]!="save"))return quote("Invalid settings.");
 Prefs p{f[1],f[2],f[3],f[4]};
 if(!hosted(p.provider))p.key="";
 else if(p.key.empty()&&f[5]=="keep")p.key=providerKey(p.provider);
 if(p.provider!="cloud"&&p.flags.size()==6)p.flags[3]='0';
 if(!validPrefs(p))return quote("Check the model name and API key.");
 if(hosted(p.provider)&&p.key.empty())return quote(p.provider=="cloud"?"Enter an OpenAI API key.":p.provider=="claude"?"Enter a Claude API key.":"Enter a Gemini API key.");
 if(f[0]=="test")return quote(probe(p));
 if(!writeConfig(p))return quote("Windows could not save these settings.");
 PostMessage(bar,WM_APP+45,0,0);
 return configJSON();
}
atomic<unsigned> pageEpoch{0};
void servePage(SOCKET client,string host,string secret,unsigned id,ULONGLONG end){
 DWORD wait=2200;
 setsockopt(client,SOL_SOCKET,SO_RCVTIMEO,(char*)&wait,sizeof wait);
 setsockopt(client,SOL_SOCKET,SO_SNDTIMEO,(char*)&wait,sizeof wait);
 string req;char buf[4096];ULONGLONG expires=GetTickCount64()+4500;
 auto more=[&](){if(GetTickCount64()>expires||req.size()>16384)return false;int n=recv(client,buf,sizeof buf,0);if(n<=0)return false;req.append(buf,n);return true;};
 while(req.find("\r\n\r\n")==string::npos)if(!more())return;
 auto offset=req.find("\r\n\r\n")+4;istringstream h(req.substr(0,offset));
 string route,line;getline(h,route);
 map<string,string> headers;
 while(getline(h,line)&&line!="\r"){
 auto colon=line.find(':');if(colon==string::npos||line.back()!='\r')return;
 string key=line.substr(0,colon);
 for(char& ch:key)ch=tolower((unsigned char)ch);
 if(headers.count(key))return;
 string value=line.substr(colon+1,line.size()-colon-2);
 value.erase(0,value.find_first_not_of(" \t"));headers[key]=value;
 }
 if(headers["host"]!=host||headers.count("transfer-encoding"))return;
 string type="application/json",response;
 if(route=="GET / HTTP/1.1\r"){type="text/html";response=settingsPage;}
 else if(route=="POST /settings HTTP/1.1\r"){
 auto size=headers["content-length"];
 if(size.empty()||size.size()>4||size.find_first_not_of("0123456789")!=string::npos)return;
 size_t length=atoi(size.c_str());if(length>4096)return;
 while(req.size()<offset+length)if(!more())return;
 if(id!=pageEpoch||GetTickCount64()>=end||req.size()!=offset+length)return;
 // Drain the bounded request first. Closing with unread body bytes can
 // cause a TCP reset instead of a reproducible refusal on Windows.
 if(headers["origin"]!="http://"+host||headers["x-glide"]!=secret){
  constexpr char denied[]="HTTP/1.1 403 Forbidden\r\nCache-Control: no-store\r\nContent-Length: 0\r\nConnection: close\r\n\r\n";
  send(client,denied,sizeof denied-1,0);return;
 }
 response=settingRequest(req.substr(offset,length));
 }else return;
 string out="HTTP/1.1 200 OK\r\nContent-Type: "+type+"; charset=utf-8\r\nX-Content-Type-Options: nosniff\r\nCache-Control: no-store\r\nPermissions-Policy: camera=(), microphone=(), geolocation=(), display-capture=()\r\nReferrer-Policy: no-referrer\r\nConnection: close\r\nContent-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'\r\nContent-Length: "+to_string(response.size())+"\r\n\r\n"+response;
 for(size_t i=0;i<out.size();){int n=send(client,out.data()+i,int(out.size()-i),0);if(n<=0)break;i+=n;}
}
bool launchSettings(){
 static bool started=[](){WSADATA w;return WSAStartup(MAKEWORD(2,2),&w)==0;}();
 if(!started)return false;
 SOCKET server=socket(AF_INET,SOCK_STREAM,IPPROTO_TCP);if(server==INVALID_SOCKET)return false;
 BOOL exclusive=TRUE;setsockopt(server,SOL_SOCKET,SO_EXCLUSIVEADDRUSE,(char*)&exclusive,sizeof exclusive);
 sockaddr_in addr{};addr.sin_family=AF_INET;addr.sin_addr.s_addr=htonl(INADDR_LOOPBACK);int len=sizeof addr;
 if(::bind(server,(sockaddr*)&addr,len)||getsockname(server,(sockaddr*)&addr,&len)||listen(server,6)){closesocket(server);return false;}
 string host="127.0.0.1:"+to_string(ntohs(addr.sin_port));
 GUID nonce{};if(FAILED(CoCreateGuid(&nonce))){closesocket(server);return false;}
 string secret=b64((BYTE*)&nonce,sizeof nonce);
 unsigned id=++pageEpoch;
 thread([server,host,secret,id](){
 auto end=GetTickCount64()+15*60*1000;
 while(id==pageEpoch&&GetTickCount64()<end){
 fd_set set;FD_ZERO(&set);FD_SET(server,&set);timeval timeout{1,0};
 if(select(0,&set,nullptr,nullptr,&timeout)<=0)continue;
 SOCKET s=accept(server,nullptr,nullptr);if(s==INVALID_SOCKET)break;
 if(id==pageEpoch)servePage(s,host,secret,id,end);closesocket(s);
 }
 closesocket(server);
 }).detach();
 wstring url=wide("http://"+host+"/#"+secret);
 bool ok=(INT_PTR)ShellExecuteW(bar,L"open",url.c_str(),nullptr,nullptr,SW_SHOWNORMAL)>32;
 if(!ok)++pageEpoch;
 return ok;
}

// Separate from connection secrets. The browser settings server never exposes
// this value. The embedded client validates each saved step again on load.
bool savePersonal(string value){
 if(value.size()>16384)return false;
 if(value.empty()){
  auto result=RegDeleteKeyValueW(HKEY_CURRENT_USER,reg,L"Personal");
  return result==ERROR_SUCCESS||result==ERROR_FILE_NOT_FOUND;
 }
 DATA_BLOB in{DWORD(value.size()),(BYTE*)value.data()},out{};
 if(!CryptProtectData(&in,L"SkyGlide routines",nullptr,nullptr,nullptr,CRYPTPROTECT_UI_FORBIDDEN,&out))return false;
 auto result=RegSetKeyValueW(HKEY_CURRENT_USER,reg,L"Personal",REG_BINARY,out.pbData,out.cbData);
 LocalFree(out.pbData);return result==ERROR_SUCCESS;
}
string personal(){
 BYTE bytes[20000];DWORD size=sizeof bytes;
 if(RegGetValueW(HKEY_CURRENT_USER,reg,L"Personal",RRF_RT_REG_BINARY,nullptr,bytes,&size))return "";
 DATA_BLOB in{size,bytes},out{};
 if(!CryptUnprotectData(&in,nullptr,nullptr,nullptr,nullptr,CRYPTPROTECT_UI_FORBIDDEN,&out))return "";
 string data((char*)out.pbData,out.cbData);
 SecureZeroMemory(out.pbData,out.cbData);LocalFree(out.pbData);
 return data;
}
