// Shared native loopback HTTP handler. Live and Settings use different grants and route sets.
void servePage(SOCKET client,string host,string secret,unsigned id,ULONGLONG end,bool liveVoice,atomic<bool>& claimed){
 DWORD wait=2200;
 setsockopt(client,SOL_SOCKET,SO_RCVTIMEO,(char*)&wait,sizeof wait);
 setsockopt(client,SOL_SOCKET,SO_SNDTIMEO,(char*)&wait,sizeof wait);
 string req;char buf[4096];ULONGLONG expires=GetTickCount64()+4500;
 auto more=[&](){if(GetTickCount64()>expires||req.size()>(liveVoice?65536u:16384u))return false;int n=recv(client,buf,sizeof buf,0);if(n<=0)return false;req.append(buf,n);return true;};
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
 string type=liveVoice?"text/plain":"application/json",response;int code=200;
 if(route=="GET / HTTP/1.1\r"){type="text/html";response=liveVoice?liveVoicePage:settingsPage;}
 else if((!liveVoice&&route=="POST /settings HTTP/1.1\r")||(liveVoice&&(route=="POST /status HTTP/1.1\r"||route=="POST /offer HTTP/1.1\r"||route=="POST /share-offer HTTP/1.1\r"||route=="POST /stop HTTP/1.1\r"))){
 auto size=headers["content-length"];
 if(size.empty()||size.size()>(liveVoice?5u:4u)||size.find_first_not_of("0123456789")!=string::npos)return;
 size_t length=atoi(size.c_str());if(length>(liveVoice?56000u:4096u))return;
 while(req.size()<offset+length)if(!more())return;
 if(id!=pageEpoch||GetTickCount64()>=end||req.size()!=offset+length)return;
 // Drain the bounded request first. Closing with unread body bytes can
 // cause a TCP reset instead of a reproducible refusal on Windows.
 if(headers["origin"]!="http://"+host||headers["x-glide"]!=secret){
  constexpr char denied[]="HTTP/1.1 403 Forbidden\r\nCache-Control: no-store\r\nContent-Length: 0\r\nConnection: close\r\n\r\n";
  send(client,denied,sizeof denied-1,0);return;
 }
 if(!liveVoice)response=settingRequest(req.substr(offset,length));
 else if(LiveVoice::active!=id){code=410;response="This invitation is no longer active.";}
 else if(route=="POST /status HTTP/1.1\r"&&length==0){response="ready";}
 else if(route=="POST /stop HTTP/1.1\r"&&length==0){revokeLiveVoice(id);response="stopped";}
 else if((route=="POST /offer HTTP/1.1\r"||route=="POST /share-offer HTTP/1.1\r")&&!claimed.exchange(true)){
  auto result=LiveVoice::exchange(req.substr(offset,length),id,route=="POST /share-offer HTTP/1.1\r");code=result.status;response=result.body;
 }else{code=409;response="Reopen Live voice from Tools for another session.";}
 }else return;
 string out="HTTP/1.1 "+to_string(code)+(code==200?" OK":" Denied")+"\r\nContent-Type: "+type+"; charset=utf-8\r\nX-Content-Type-Options: nosniff\r\nCache-Control: no-store\r\nPermissions-Policy: camera=(), microphone="+(liveVoice?"(self)":"()")+", geolocation=(), display-capture="+(liveVoice?"(self)":"()")+"\r\nReferrer-Policy: no-referrer\r\nConnection: close\r\nContent-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; "+(liveVoice?"media-src blob:; ":"")+"frame-ancestors 'none'; base-uri 'none'; form-action 'none'\r\nContent-Length: "+to_string(response.size())+"\r\n\r\n"+response;
 for(size_t i=0;i<out.size();){int n=send(client,out.data()+i,int(out.size()-i),0);if(n<=0)break;i+=n;}
}
