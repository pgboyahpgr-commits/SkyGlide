// Exercise the same native HTTP parser/dispatcher with a POSIX socket pair and a
// no-network provider fixture. Settings remain separate. No real keys or media.
#include <sys/socket.h>
#include <unistd.h>
#include <atomic>
#include <algorithm>
#include <cassert>
#include <cctype>
#include <map>
#include <sstream>
#include <string>
#include <iostream>
using namespace std;
using SOCKET=int;using DWORD=unsigned;using ULONGLONG=unsigned long long;
ULONGLONG now=1;ULONGLONG GetTickCount64(){return now;}
const char* settingsPage="settings only";const char* liveVoicePage="live only";
atomic<unsigned> pageEpoch{4};int exchanges=0;
namespace LiveVoice{
atomic<unsigned> active{4};
struct Result{int status;string body;};
Result exchange(string s,unsigned grant,bool share){assert(s=="sample"&&grant==4);++exchanges;return {200,share?"window answer":"voice answer"};}
}
void revokeLiveVoice(unsigned id){assert(id==4);LiveVoice::active=0;++pageEpoch;}
string settingRequest(string body){return body=="read"?"settings":"invalid";}
#include "../windows/loopback_page.h"
atomic<bool> claimed{false};
string issue(string request,bool live=true){
 int f[2];assert(!socketpair(AF_UNIX,SOCK_STREAM,0,f));send(f[1],request.data(),request.size(),0);shutdown(f[1],SHUT_WR);
 servePage(f[0],"127.0.0.1:12345","fixture",4,99,live,claimed);shutdown(f[0],SHUT_WR);
 string s;char buf[512];int n;while((n=recv(f[1],buf,sizeof buf,0))>0)s.append(buf,n);close(f[0]);close(f[1]);return s;
}
string post(string path,string body="",string secret="fixture",string origin="http://127.0.0.1:12345",string host="127.0.0.1:12345"){
 return "POST /"+path+" HTTP/1.1\r\nHost: "+host+"\r\nOrigin: "+origin+"\r\nX-Glide: "+secret+"\r\nContent-Length: "+to_string(body.size())+"\r\n\r\n"+body;
}
int main(){
 string get="GET / HTTP/1.1\r\nHost: 127.0.0.1:12345\r\n\r\n";
 auto page=issue(get);assert(page.find("camera=(), microphone=(self)")!=page.npos&&page.find("frame-ancestors 'none'")!=page.npos&&page.find("fixture")==page.npos);
 auto settings=issue(get,false);assert(settings.find("microphone=(), geolocation=(), display-capture=()")!=settings.npos);
 assert(issue(post("settings","read")).empty()&&issue(post("offer","sample"),false).empty());
 assert(issue(post("offer","sample","invalid")).find("403 Forbidden")!=string::npos);
 assert(issue(post("offer","sample","fixture","https://example.org")).find("403 Forbidden")!=string::npos);
 assert(issue(post("status","","fixture","http://127.0.0.1:12345","example.org")).empty());
 assert(exchanges==0&&!claimed);assert(issue(post("status")).find("ready")!=string::npos);
 assert(issue(post("offer","sample")).find("voice answer")!=string::npos);
 assert(issue(post("share-offer","sample")).find("409 Denied")!=string::npos&&exchanges==1);
 claimed=false;assert(issue(post("share-offer","sample")).find("window answer")!=string::npos&&exchanges==2);
 assert(issue(post("stop")).find("stopped")!=string::npos&&!LiveVoice::active);
 assert(issue(post("status")).empty());pageEpoch=4;now=100;
 assert(issue(post("offer","sample")).empty()&&exchanges==2);
 cout<<"PASS exact native HTTP handler: loopback host/origin/token, capabilities absent from responses, surface policies, separated endpoints, single claim, revocation and deadline\n";
}
