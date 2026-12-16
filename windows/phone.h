// Receive one user-offered draft from a bonded phone. There is no Windows
// listener, access to settings or remote approval capability on this channel.
#include <ws2bth.h>
#include <bluetoothapis.h>
map<string,string> bonded(){
 map<string,string> devices;
 static HMODULE module=LoadLibraryExW(L"bthprops.cpl",nullptr,LOAD_LIBRARY_SEARCH_SYSTEM32);
 if(!module)return devices;
 auto first=(decltype(&BluetoothFindFirstDevice))GetProcAddress(module,"BluetoothFindFirstDevice");
 auto next=(decltype(&BluetoothFindNextDevice))GetProcAddress(module,"BluetoothFindNextDevice");
 auto close=(decltype(&BluetoothFindDeviceClose))GetProcAddress(module,"BluetoothFindDeviceClose");
 if(!first||!next||!close)return devices;
 BLUETOOTH_DEVICE_SEARCH_PARAMS filter{sizeof filter,TRUE};
 BLUETOOTH_DEVICE_INFO device{sizeof device};
 auto handle=first(&filter,&device);
 if(!handle)return devices;
 do{
  if(device.fAuthenticated){
   char addr[13];snprintf(addr,sizeof addr,"%012llX",(unsigned long long)device.Address.ullLong);
   devices[addr]=utf(device.szName)+" · "+string(addr+8);
  }
 }while(devices.size()<64&&next(handle,&device));
 close(handle);
 return devices;
}
string exchangePhone(string address,int generation,const string& request,bool handoff){
 bool review=!request.empty();
 static bool ready=[](){WSADATA data;return WSAStartup(MAKEWORD(2,2),&data)==0;}();
 if(!ready||!bonded().count(address)||epoch!=generation)return "";
 SOCKET s=socket(AF_BTH,SOCK_STREAM,BTHPROTO_RFCOMM);
 if(s==INVALID_SOCKET)return "";
 struct SocketGuard{SOCKET value;~SocketGuard(){closesocket(value);}} guard{s};
 ULONG yes=TRUE;DWORD timeout=review?24500:4000;
 if(setsockopt(s,SOL_RFCOMM,SO_BTH_AUTHENTICATE,(char*)&yes,sizeof yes)||
    setsockopt(s,SOL_RFCOMM,SO_BTH_ENCRYPT,(char*)&yes,sizeof yes)||
    setsockopt(s,SOL_SOCKET,SO_RCVTIMEO,(char*)&timeout,sizeof timeout))return "";
 SOCKADDR_BTH peer{};
 peer.addressFamily=AF_BTH;peer.btAddr=strtoull(address.c_str(),nullptr,16);
 peer.serviceClassId={0xfd398a77,0xb984,0x4edd,{0x8e,0x81,0x31,0x83,0x61,0xda,0x59,0x03}};
 if(review)peer.serviceClassId.Data1=handoff?0xfd398a79:0xfd398a78;
 if(connect(s,(sockaddr*)&peer,sizeof peer)||epoch!=generation)return "";
 if(review){
  uint16_t length=htons((uint16_t)request.size());
  string frame=string((char*)&length,2)+request;
  if(epoch!=generation||send(s,frame.data(),int(frame.size()),0)!=int(frame.size()))return "";
 }
 auto readBytes=[&](char* p,int size){
  while(size>0&&epoch==generation){
   int n=recv(s,p,size,0);if(n<=0)return false;
   size-=n;p+=n;
  }
  return !size;
 };
 uint16_t length=0;
 if(!readBytes((char*)&length,2))return "";
 int size=ntohs(length);
 if(!size||size>2400)return "";
 string draft(size,0);
 if(!readBytes(draft.data(),size)||epoch!=generation||
    !MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,draft.data(),size,nullptr,0)||
    any_of(draft.begin(),draft.end(),[](unsigned char c){return c<32||c==127;}))return "";
 return draft;
}
