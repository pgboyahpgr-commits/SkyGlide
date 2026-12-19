// Fixed GPT-Live request/response boundary. No arbitrary URL, model, or tool config.
#pragma once
#include <string>
#include <sstream>
namespace LiveContract {
inline bool media(const std::string& s, bool offer, bool share=false) {
 if(s.size()<18 || s.size()>56000 || s.compare(0,5,"v=0\r\n")!=0) return false;
 for(unsigned char c:s) if((c<32 && c!='\r' && c!='\n') || c>126) return false;
 unsigned audio=0,data=0,video=0;bool h264=false; std::istringstream lines(s);std::string l;
 while(std::getline(lines,l)){
  if(l.empty()||l.back()!='\r')return false;
  l.pop_back();if(l.find('\r')!=l.npos)return false;
  if(l.find("H264/90000")!=l.npos)h264=true;
  if(l.compare(0,2,"m=")!=0)continue;
  if(l.compare(0,8,"m=audio ")==0 && l.compare(8,2,"0 ")!=0)++audio;
  else if(l.compare(0,14,"m=application ")==0 && l.compare(14,2,"0 ")!=0)++data;
  else if(share&&l.compare(0,8,"m=video ")==0&&l.compare(8,2,"0 ")!=0)++video;
  else return false;
 }
 return audio==1 && data==1 && video==unsigned(share) && (!share||h264) && (!offer||s.find("a=sctp-port:")!=s.npos);
}
inline std::string encode(const std::string& s){
 std::string b;for(char c:s){if(c=='\r')b+="\\r";else if(c=='\n')b+="\\n";else {if(c=='"'||c=='\\')b+='\\';b+=c;}}return b;
}
inline std::string request(const std::string& s,bool share=false){
 if(!media(s,true,share))return {};
 std::string scope=share?"You can discuss only the window the user explicitly shares. Do not assume access to any other window.":"You have no visual input.";
 return R"LIVE({"session":{"model":"gpt-live-1.2","store":false,"instructions":"You are a conversational guide. )LIVE"+scope+R"LIVE( Answer briefly in the user's language. You cannot operate the desktop, perform actions or delegate tasks. Never claim to have acted.","delegation":{"type":"client"},"client":{"data_channel":{"allowed_client_events":["session.close"],"allowed_server_events":[{"type":"session.started"},{"type":"session.closed"},{"type":"error"}]}}},"transport":{"type":"webrtc","sdp":")LIVE"+encode(s)+"\"}}";
}
// The published success schema contains a single SDP answer. Return only that value,
// not provider diagnostics or other response fields. Reject unfamiliar encodings.
inline std::string answer(const std::string& json,bool share=false){
 if(json.size()>96000)return {};
 auto p=json.find("\"sdp\"");if(p==json.npos||json.find("\"sdp\"",p+5)!=json.npos)return {};
 auto next=[&](size_t at){return json.find_first_not_of(" \n\r\t",at);};
 p=next(p+5);if(p==json.npos||json[p++]!=':')return {};p=next(p);if(p==json.npos||json[p++]!='"')return {};
 std::string s;for(;p<json.size() && s.size()<=56000;++p){
  char c=json[p];if(c=='"')return media(s,false,share)?s:"";
  if(c=='\\'){if(++p>=json.size())return {};c=json[p];if(c=='n')c='\n';else if(c=='r')c='\r';else if(c!='"'&&c!='\\'&&c!='/')return {};}
  else if(static_cast<unsigned char>(c)<32)return {};
  s+=c;
 }return {};
}
}
