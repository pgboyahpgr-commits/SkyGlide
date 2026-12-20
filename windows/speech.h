// Optional local servers. Audio never touches disk and redirects are forbidden.
#include "voice/capture_watch.h"
namespace Speech {
string request(bool decode,string body,int generation){
 Handle session{WinHttpOpen(L"SkyGlide/0.12",WINHTTP_ACCESS_TYPE_NO_PROXY,nullptr,nullptr,0)};
 if(!session.h)return {};
 WinHttpSetTimeouts(session.h,1500,1500,4000,20000);
 Handle conn{WinHttpConnect(session.h,L"127.0.0.1",decode?8080:5000,0)};
 Handle req{WinHttpOpenRequest(conn.h,L"POST",decode?L"/inference":L"/synthesize",nullptr,nullptr,nullptr,0)};
 DWORD policy=WINHTTP_OPTION_REDIRECT_POLICY_NEVER,status=0,n=sizeof status;
 auto valid=[&]{return generation==(decode?micEpoch.load():epoch.load());};
 auto type=decode?L"Content-Type: multipart/form-data; boundary=SkyGlideAudioBoundary\r\n":L"Content-Type: application/json\r\n";
 if(!req.h||!WinHttpSetOption(req.h,WINHTTP_OPTION_REDIRECT_POLICY,&policy,sizeof policy)||!valid()||
    !WinHttpSendRequest(req.h,type,-1,body.data(),body.size(),body.size(),0)||!WinHttpReceiveResponse(req.h,0)||
    !WinHttpQueryHeaders(req.h,WINHTTP_QUERY_STATUS_CODE|WINHTTP_QUERY_FLAG_NUMBER,nullptr,&status,&n,nullptr)||status!=200)return {};
 string result;char chunk[8192];auto start=GetTickCount64();
 while(valid()&&GetTickCount64()-start<30000&&WinHttpReadData(req.h,chunk,sizeof chunk,&n)){
  if(!n)return result;
  if(result.size()+n>(decode?65536u:12000000u))break;
  result.append(chunk,n);
 }
 return {};
}
bool play(const string& wave,int gen){
 if(wave.size()<44||wave.compare(0,4,"RIFF")||wave.compare(8,4,"WAVE"))return false;
 auto read32=[&](size_t pos){DWORD n;memcpy(&n,wave.data()+pos,4);return n;};
 if(read32(4)!=wave.size()-8)return false;
 bool fmt=false,data=false;
 for(size_t pos=12;pos<wave.size();){
  if(pos+8>wave.size())return false;
  size_t bytes=read32(pos+4);
  if(bytes>wave.size()-pos-8)return false;
  if(!wave.compare(pos,4,"fmt "))fmt=bytes>=16&&(read32(pos+8)&65535)==1;
  if(!wave.compare(pos,4,"data"))data=bytes>0;
  pos+=8+bytes+(bytes&1);
 }
 return fmt&&data&&gen==epoch&&PlaySoundA(wave.data(),nullptr,SND_MEMORY|SND_SYNC|SND_NODEFAULT);
}
string multipart(const string& pcm,const string& language){
 string wav="RIFF";
 auto word=[&](DWORD value,int count=4){wav.append((const char*)&value,count);};
 word(36+pcm.size());wav+="WAVEfmt ";word(16);word(1,2);word(1,2);
 word(16000);word(32000);word(2,2);word(16,2);wav+="data";word(pcm.size());wav+=pcm;
 string part="--SkyGlideAudioBoundary\r\nContent-Disposition: form-data; name=\"";
 return part+"language\"\r\n\r\n"+language+"\r\n"+part+"response_format\"\r\n\r\njson\r\n"+
   part+"file\"; filename=\"voice.wav\"\r\nContent-Type: audio/wav\r\n\r\n"+wav+"\r\n--SkyGlideAudioBoundary--\r\n";
}
// Track the idle noise floor only between utterances. A lower release
// threshold keeps quieter syllables in the same utterance.
struct VoiceGate {
 float floor=105.f;
 int onset() const {return clamp(int(floor*3.2f),135,1000);}
 bool start(int volume){
  if(volume>onset())return true;
  floor+=.035f*(min(volume,400)-floor);
  return false;
 }
 bool voiced(int volume) const {return volume>onset()*2/3;}
};
// Enumerate active capture endpoints only. IDs stay inside the local panel.
string inputs(){
 Com<IMMDeviceEnumerator> api;
 Com<IMMDeviceCollection> list;
 UINT count=0;
 if(FAILED(CoCreateInstance(CLSID_MMDeviceEnumerator,nullptr,CLSCTX_INPROC_SERVER,
     IID_IMMDeviceEnumerator,(void**)&api.p))||
    FAILED(api->EnumAudioEndpoints(eCapture,DEVICE_STATE_ACTIVE,&list.p))||
    FAILED(list->GetCount(&count)))return "[]";
 string out="[";
 for(UINT i=0;i<min(count,64u);i++){
  Com<IMMDevice> mic;
  Com<IPropertyStore> properties;
  LPWSTR id=nullptr;
  if(FAILED(list->Item(i,&mic.p))||FAILED(mic->OpenPropertyStore(STGM_READ,&properties.p))||
     FAILED(mic->GetId(&id))||!id)continue;
  PROPVARIANT value{};
  if(SUCCEEDED(properties->GetValue(PKEY_Device_FriendlyName,&value))&&
     value.vt==VT_LPWSTR&&value.pwszVal){
   if(out.size()>1)out+=",";
   out+="["+quote(utf(id))+","+quote(utf(value.pwszVal))+"]";
  }
  PropVariantClear(&value);
  CoTaskMemFree(id);
 }
 return out+"]";
}
// Request the driver's communications processing graph. Available effects
// depend on the endpoint. Never switch devices halfway through an utterance.
const char* captureFailure(const VoiceCapture::Watch& health){
 return health.ready()?
  "The microphone stopped sending audio. Reconnect it or check Windows Sound > Input, then start again.":
  "The microphone opened, but Windows sent no audio. Test that input in Windows Sound > Input, then start again.";
}
constexpr char micAccess[]="Windows denied microphone access. In Windows microphone privacy settings, allow microphone access for desktop apps, then retry.";
template<class Consume,class Invalidate>
VoiceCapture::Start communications(int id,WAVEFORMATEX fmt,HANDLE signal,Consume consume,Invalidate invalidate,const string& choice,bool diagnostic,bool playback=false){
 using VoiceCapture::Start;
 Com<IMMDeviceEnumerator> devices;
 Com<IMMDevice> device;
 Com<IAudioClient2> client;
 Com<IAudioCaptureClient> capture;
 AudioClientProperties props{};
 props.cbSize=sizeof props;props.eCategory=AudioCategory_Communications;
 const DWORD flags=(playback?AUDCLNT_STREAMFLAGS_LOOPBACK:0)|AUDCLNT_STREAMFLAGS_EVENTCALLBACK|AUDCLNT_STREAMFLAGS_AUTOCONVERTPCM|
                   AUDCLNT_STREAMFLAGS_SRC_DEFAULT_QUALITY;
 HRESULT hr;
 auto failed=[&](){return hr==E_ACCESSDENIED?Start::denied:Start::unavailable;};
 if(FAILED(hr=CoCreateInstance(CLSID_MMDeviceEnumerator,nullptr,CLSCTX_INPROC_SERVER,
         IID_IMMDeviceEnumerator,(void**)&devices.p))||
    FAILED(hr=choice.empty()?devices->GetDefaultAudioEndpoint(playback?eRender:eCapture,eConsole,&device.p):
      devices->GetDevice(wide(choice).c_str(),&device.p)))return failed();
 Com<IMMEndpoint> endpoint;
 EDataFlow flow=eRender;
 if(FAILED(hr=device->QueryInterface(IID_IMMEndpoint,(void**)&endpoint.p))||
    FAILED(hr=endpoint->GetDataFlow(&flow))||flow!=(playback?eRender:eCapture))return failed();
 if(id!=micEpoch)return Start::handled;
 auto begin=[&](bool processing,const VoiceCapture::Watch* startup=nullptr)->HRESULT{
  auto active=[&](){return id==micEpoch&&(!startup||!startup->expired(GetTickCount64()));};
  if(!active())return HRESULT_FROM_WIN32(ERROR_CANCELLED);
  if(capture.p){capture->Release();capture.p=nullptr;}
  if(client.p){client->Release();client.p=nullptr;}
  if(FAILED(hr=device->Activate(IID_IAudioClient2,CLSCTX_INPROC_SERVER,nullptr,(void**)&client.p))||
     (processing&&FAILED(hr=client->SetClientProperties(&props)))||
     FAILED(hr=client->Initialize(AUDCLNT_SHAREMODE_SHARED,flags,0,0,&fmt,nullptr))||
     FAILED(hr=client->SetEventHandle(signal))||
     FAILED(hr=client->GetService(IID_IAudioCaptureClient,(void**)&capture.p)))return hr;
  // A slow driver activation must not start a replacement capture after
  // the deadline or after Stop invalidates this generation.
  return active()?client->Start():HRESULT_FROM_WIN32(ERROR_CANCELLED);
 };
 bool processing=!playback;
 hr=begin(processing);
 // Communications effects aren't supported by every USB/headset driver.
 // Retry the same endpoint's ordinary shared stream once. A denied or
 // cancelled session never tries another mode, and nothing switches inputs.
 if(FAILED(hr)&&hr!=E_ACCESSDENIED&&id==micEpoch){
  processing=false;
  hr=begin(processing);
 }
 if(id!=micEpoch){if(SUCCEEDED(hr))client->Stop();return Start::handled;}
 if(FAILED(hr))return failed();
 VoiceCapture::Watch health(GetTickCount64(),diagnostic);
 short frame[160]{};unsigned used=0;
 bool ok=true,running=true;
 const UINT original=preferredInput();
 auto lastCheck=GetTickCount64();
 bool changed=false;
 while(id==micEpoch&&ok&&!health.finished(GetTickCount64())){
  if(!playback&&choice.empty()&&GetTickCount64()-lastCheck>=1000){
   lastCheck=GetTickCount64();
   if(preferredInput()!=original){changed=true;break;}
  }
  DWORD ready=WaitForSingleObject(signal,40);
  if(ready!=WAIT_OBJECT_0&&ready!=WAIT_TIMEOUT){ok=false;break;}
  // Some shared-mode drivers queue PCM but miss the event notification.
  // On the bounded wait timeout, poll the same endpoint. GetBuffer returns
  // AUDCLNT_S_BUFFER_EMPTY immediately if there is no packet to drain.
  while(id==micEpoch&&!health.finished(GetTickCount64())){
   BYTE* bytes=nullptr;UINT32 frames=0;DWORD status=0;
   hr=capture->GetBuffer(&bytes,&frames,&status,nullptr,nullptr);
   if(hr==AUDCLNT_S_BUFFER_EMPTY)break;
   if(FAILED(hr)){ok=false;break;}
   const auto now=GetTickCount64();
   if(!frames||id!=micEpoch||health.finished(now)){
    if(FAILED(hr=capture->ReleaseBuffer(frames)))ok=false;
    break;
   }
   if(status&AUDCLNT_BUFFERFLAGS_DATA_DISCONTINUITY)used=0;
   const bool silent=status&AUDCLNT_BUFFERFLAGS_SILENT;
   if(!silent&&!bytes){
    capture->ReleaseBuffer(frames);ok=false;break;
   }
   if(health.packet(now,frames))post("micReady",processing?"communications":"shared",id);
   for(UINT32 i=0;i<frames&&id==micEpoch;i++){
    frame[used++]=silent?0:reinterpret_cast<short*>(bytes)[i];
    if(used==160){consume(frame,sizeof frame);used=0;}
   }
   if(FAILED(hr=capture->ReleaseBuffer(frames))){ok=false;break;}
  }
  // Some drivers return success from Start() but never produce PCM with
  // communications effects. Wait for packets first, then retry once on the
  // same opened IMMDevice without renewing the original startup deadline.
  if(ok&&health.retryPlain(GetTickCount64(),processing,id==micEpoch)){
   if(FAILED(hr=client->Stop())){ok=false;break;}
   running=false;
   processing=false;
   if(FAILED(hr=begin(processing,&health))){ok=false;break;}
   running=true;
  }
 }
 invalidate();
 if(running)client->Stop();
 SecureZeroMemory(frame,sizeof frame);
 if(id==micEpoch&&changed)post("routeChanged","",id);
 else if(id==micEpoch&&ok&&health.timeUp(GetTickCount64()))post("timeout","",id);
 else if(id==micEpoch){
  const char* error=playback?"Play sound on the default output and retry the system audio test.":hr==E_ACCESSDENIED?micAccess:
    !ok&&running?"The microphone disconnected. Check the same input and start again.":captureFailure(health);
  post("micError",error,id);
 }
 return Start::handled;
}
// Thirty-two 10 ms buffers leave room for scheduling jitter. Allow one
// transcription at a time. Drop overlapping audio instead of queuing commands.
void listen(int id,string language,bool embedded,bool diagnostic,string choice,bool small,UINT pinned=WAVE_MAPPER,bool meterOnly=false,bool playback=false){
 shared_ptr<LocalVoice::Decoder> engine;
 if(embedded){
  engine=make_shared<LocalVoice::Decoder>(id,small);
  if(id!=micEpoch)return;
  if(!engine->ctx){
   post("micError",small?
    "Whisper Small could not be loaded. Check the model file, use the matching installer, or select Base. No microphone was opened.":
    "Speech pack missing or damaged. Download it again in Settings.",id);
   return;
  }
 }
 if(language!="te"&&language!="hi"&&language!="en")language="auto";
 WAVEFORMATEX fmt{WAVE_FORMAT_PCM,1,16000,32000,2,16,0};
 HWAVEIN input=nullptr;
 HANDLE signal=CreateEventW(nullptr,FALSE,FALSE,nullptr);
 auto decoding=make_shared<atomic<bool>>(false);
 VoiceGate gate;VoiceAnchor anchor{};
 auto invalidate=[&](){if(engine)++engine->revision;};
 string pre,clip;int silence=0,voiced=0;unsigned index=0;bool previewed=false;
 auto consume=[&](const short* samples,DWORD length){
  int volume=0;
  for(DWORD j=0;j<length/2;j++)volume+=abs(int(samples[j]));
  index++;
  volume/=160;
  if(index%2==0||(clip.empty()&&volume>gate.onset()))post("level",to_string(min(100,volume/15)),id);
  if(meterOnly)return;
  if(!*decoding){
   bool onset=clip.empty()&&gate.start(volume);
   if(clip.empty()){
    if(onset){
     if(engine)anchor={GetForegroundWindow(),voiceFocusEpoch.load(),epoch.load()};
     clip.swap(pre);previewed=false;post("soundStart","",id);
    }
    else{pre.append((const char*)samples,length);if(pre.size()>6400)pre.erase(0,pre.size()-6400);}
   }
   if(!clip.empty()||onset){
    clip.append((const char*)samples,length);
    if(gate.voiced(volume)){silence=0;voiced++;}else ++silence;
    if(engine&&!previewed&&voiced>=70&&!silence){
     previewed=true;
     LocalVoice::dispatchClip(engine,clip,language,true);
    }
    if(silence>=(engine?36:27)||clip.size()>=480000){
     if(engine){
      if(voiced>=12){
       post("soundEnd","",id);
       if(clip.size()>=480000){
        ++engine->revision;post("unclear","",id);
       }else LocalVoice::dispatchClip(engine,std::move(clip),language,false,anchor);
      }
     }else if(voiced>=14){
      *decoding=true;
      thread([pcm=std::move(clip),id,language,decoding](){
       string result=request(true,multipart(pcm,language),id);
       if(result.empty())post("micError","Start whisper-server on 127.0.0.1:8080 with a multilingual model.",id);
       else post("whisper",result,id);
       *decoding=false;
      }).detach();
     }
     clip.clear();pre.clear();voiced=silence=0;
    }
   }
  }
 };
 if(pinned==WAVE_MAPPER&&signal&&SUCCEEDED(CoInitializeEx(nullptr,COINIT_MULTITHREADED))){
  auto result=communications(id,fmt,signal,consume,invalidate,choice,diagnostic,playback);
  CoUninitialize();
  if(result!=VoiceCapture::Start::unavailable){
   CloseHandle(signal);
   if(result==VoiceCapture::Start::denied)post("micError",micAccess,id);
   return;
  }
 }
 if(id!=micEpoch){if(signal)CloseHandle(signal);return;}
 if(playback){if(signal)CloseHandle(signal);post("micError","System audio unavailable. Play sound on your default output and retry.",id);return;}
 // An explicitly chosen mic is a privacy boundary. Do not try another one.
 if(!choice.empty()){
  if(signal)CloseHandle(signal);
  post("micError","Selected mic unavailable. Reconnect it or choose an input in Tools.",id);
  return;
 }
 MMRESULT open=signal?waveInOpen(&input,pinned,&fmt,(DWORD_PTR)signal,0,CALLBACK_EVENT):MMSYSERR_ERROR;
 if(open){
  if(signal)CloseHandle(signal);
  const char* error=open==MMSYSERR_ALLOCATED?"The Windows input is busy. Close other recording apps, then retry.":
    open==WAVERR_BADFORMAT?"This mic could not provide 16 kHz audio. Select an input in Settings and retry.":
    "Could not open the Windows input. Test it in Windows Sound > Input and check microphone privacy settings.";
  post("micError",error,id);return;
 }
 constexpr int count=32;
 short raw[count][160]{};WAVEHDR buffers[count]{};
 int prepared=0;
 for(int i=0;i<count;i++){
  auto& b=buffers[i];b.lpData=(char*)raw[i];b.dwBufferLength=sizeof raw[i];
  if(waveInPrepareHeader(input,&b,sizeof b))break;
  prepared++;
  if(waveInAddBuffer(input,&b,sizeof b)){prepared--;waveInUnprepareHeader(input,&b,sizeof b);break;}
 }
 bool running=id==micEpoch&&prepared==count&&!waveInStart(input);
 VoiceCapture::Watch health(GetTickCount64(),diagnostic);
 int slot=0;
 short frame[160]{};unsigned used=0;
 while(running&&id==micEpoch&&!health.finished(GetTickCount64())){
  DWORD ready=WaitForSingleObject(signal,40);
  if(ready!=WAIT_OBJECT_0&&ready!=WAIT_TIMEOUT){running=false;break;}
  // Wakeups may coalesce. Drain ready buffers instead of adding 40 ms of
  // latency per queued 10 ms frame while the worker is catching up.
  for(int drained=0;drained<count&&running&&id==micEpoch&&!health.finished(GetTickCount64());drained++){
   auto& b=buffers[slot];
   if(!(b.dwFlags&WHDR_DONE))break;
   DWORD samples=min(b.dwBytesRecorded,DWORD(sizeof raw[slot]))/sizeof(short);
   if(health.packet(GetTickCount64(),samples))post("micReady","compatibility",id);
   for(DWORD j=0;j<samples;j++){
    frame[used++]=raw[slot][j];
    if(used==160){consume(frame,sizeof frame);used=0;}
   }
   b.dwBytesRecorded=0;
   if(waveInAddBuffer(input,&b,sizeof b))running=false;
   slot=(slot+1)%count;
  }
 }
 invalidate();
 waveInReset(input);
 for(int i=0;i<prepared;i++)waveInUnprepareHeader(input,&buffers[i],sizeof(WAVEHDR));
 waveInClose(input);CloseHandle(signal);
 SecureZeroMemory(raw,sizeof raw);
 SecureZeroMemory(frame,sizeof frame);
 if(id==micEpoch&&running&&health.timeUp(GetTickCount64()))post("timeout","",id);
 else if(id==micEpoch)post("micError",running?captureFailure(health):
  "Could not start or continue recording from this microphone. Test it in Windows Sound > Input, then retry.",id);
}
}
