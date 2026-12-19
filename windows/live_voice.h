// Included by settings.h after providerKey(). Runs only on its dedicated loopback worker.
#include "live_contract.h"
#include "live_page.h"
namespace LiveVoice {
std::atomic<unsigned> active{0};
struct Result{int status;std::string body;};
Result exchange(const string& offer,unsigned grant,bool share){
 auto body=LiveContract::request(offer,share); if(body.empty())return {400,"The media offer does not match your choice. Shared windows need H.264."};
 auto key=providerKey("cloud");if(key.empty())return {403,"Select OpenAI and save a project key in SkyGlide Settings."};
 Handle session{WinHttpOpen(L"SkyGlide Live voice",WINHTTP_ACCESS_TYPE_AUTOMATIC_PROXY,nullptr,nullptr,0)};
 if(!session.h)return {503,"Windows could not open a secure connection."};
 WinHttpSetTimeouts(session.h,3000,5000,5000,12000);
 Handle conn{WinHttpConnect(session.h,L"api.openai.com",443,0)};
 Handle req{conn.h?WinHttpOpenRequest(conn.h,L"POST",L"/v1/live/sessions",nullptr,nullptr,nullptr,WINHTTP_FLAG_SECURE):nullptr};
 DWORD policy=WINHTTP_OPTION_REDIRECT_POLICY_NEVER;
 if(!req.h||!WinHttpSetOption(req.h,WINHTTP_OPTION_REDIRECT_POLICY,&policy,sizeof policy))return {503,"Could not prepare the Live connection."};
 wstring auth=L"Content-Type: application/json\r\nAuthorization: Bearer "+wide(key)+L"\r\n";
 SecureZeroMemory(key.data(),key.size());
 bool sent=active==grant&&WinHttpSendRequest(req.h,auth.c_str(),static_cast<DWORD>(auth.size()),body.data(),DWORD(body.size()),DWORD(body.size()),0);
 SecureZeroMemory(auth.data(),auth.size()*sizeof(wchar_t));
 if(!sent||!WinHttpReceiveResponse(req.h,nullptr)||active!=grant)return {503,"Connection interrupted. No automatic retry."};
 DWORD status=0,len=sizeof status;
 if(!WinHttpQueryHeaders(req.h,WINHTTP_QUERY_STATUS_CODE|WINHTTP_QUERY_FLAG_NUMBER,nullptr,&status,&len,nullptr)||status!=201){
  if(status==401||status==403||status==404)return {403,"Check that your OpenAI project key has GPT-Live access."};
  if(status==429)return {429,"Check your OpenAI project quota or rate limit."};
  return {502,"OpenAI did not start the Live session."};
 }
 char buf[4096];DWORD n=0;string result;auto until=GetTickCount64()+12000;
 do{if(active!=grant||GetTickCount64()>=until||!WinHttpReadData(req.h,buf,sizeof buf,&n)||result.size()+n>96000)return {502,"The connection could not be confirmed."};result.append(buf,n);}while(n);
 auto sdp=LiveContract::answer(result,share);return sdp.empty()?Result{502,"OpenAI did not return a supported audio answer."}:Result{200,sdp};
}
}
