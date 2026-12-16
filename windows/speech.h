// Optional local servers. Audio never touches disk and redirects are forbidden.
namespace Speech {
string request(bool decode,string body,int generation){
 Handle session{WinHttpOpen(L"SkyGlide/0.8",WINHTTP_ACCESS_TYPE_NO_PROXY,nullptr,nullptr,0)};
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
// Thirty-two 10 ms buffers leave room for scheduling jitter. Allow one
// transcription at a time. Drop overlapping audio instead of queuing commands.
void listen(int id,string language){
 if(language!="te"&&language!="hi"&&language!="en")language="auto";
 WAVEFORMATEX fmt{WAVE_FORMAT_PCM,1,16000,32000,2,16,0};
 HWAVEIN input=nullptr;
 HANDLE signal=CreateEventW(nullptr,FALSE,FALSE,nullptr);
 if(!signal||waveInOpen(&input,WAVE_MAPPER,&fmt,(DWORD_PTR)signal,0,CALLBACK_EVENT)){
  if(signal)CloseHandle(signal);
  post("micError","Allow microphone access and select a 16 kHz compatible input.",id);return;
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
 bool running=prepared==count&&!waveInStart(input);
 if(running)post("micReady","",id);
 auto decoding=make_shared<atomic<bool>>(false);
 VoiceGate gate;
 string pre,clip;int silence=0,voiced=0,index=0;
 while(running&&id==micEpoch){
  WaitForSingleObject(signal,40);
  auto& b=buffers[index];
  if(!(b.dwFlags&WHDR_DONE))continue;
  int volume=0;
  for(DWORD j=0;j<b.dwBytesRecorded/2;j++)volume+=abs(int(raw[index][j]));
  volume/=160;
  if(index%2==0||(clip.empty()&&volume>gate.onset()))post("level",to_string(min(100,volume/15)),id);
  if(!*decoding){
   bool onset=clip.empty()&&gate.start(volume);
   if(clip.empty()){
    if(onset){clip.swap(pre);post("soundStart","",id);}
    else{pre.append(b.lpData,b.dwBytesRecorded);if(pre.size()>6400)pre.erase(0,pre.size()-6400);}
   }
   if(!clip.empty()||onset){
    clip.append(b.lpData,b.dwBytesRecorded);
    if(gate.voiced(volume)){silence=0;voiced++;}else ++silence;
    if(silence>=27||clip.size()>=480000){
     if(voiced>=14){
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
  if(waveInAddBuffer(input,&b,sizeof b))running=false;
  index=(index+1)%count;
 }
 waveInReset(input);
 for(int i=0;i<prepared;i++)waveInUnprepareHeader(input,&buffers[i],sizeof(WAVEHDR));
 waveInClose(input);CloseHandle(signal);
 SecureZeroMemory(raw,sizeof raw);
 if(!running)post("micError","Could not start the selected microphone.",id);
}
}
