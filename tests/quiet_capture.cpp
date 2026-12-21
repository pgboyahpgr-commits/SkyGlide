// Test helper only. Replay signed mono 16 kHz PCM through the capture front
// end and return the first complete utterance for the packaged Whisper DLL.
#include "../windows/voice/audio_frames.h"
#include <vector>
#include <cstdio>
#ifdef _WIN32
#include <io.h>
#include <fcntl.h>
#endif
int main(){
#ifdef _WIN32
 _setmode(_fileno(stdin),_O_BINARY);
 _setmode(_fileno(stdout),_O_BINARY);
#endif
 using D=VoiceCapture::Detector;
 D gate;
 VoiceCapture::Conditioner filter;
 short raw[160]{},clean[160]{};
 std::vector<short> pcm;
 while(fread(raw,sizeof(short),160,stdin)==160){
  filter.process(raw,clean);
  auto event=gate.feed(clean);
  pcm.insert(pcm.end(),clean,clean+160);
  if(event==D::idle&&pcm.size()>D::preRollBytes/2)pcm.erase(pcm.begin(),pcm.begin()+160);
  if(event==D::reject)pcm.clear();
  if(event==D::complete){
   // The speculative decode starts at 180 ms of quiet.
   pcm.resize(pcm.size()-(gate.endpoint-18)*160);
   return fwrite(pcm.data(),sizeof(short),pcm.size(),stdout)==pcm.size()?0:2;
  }
 }
 return 1;
}
