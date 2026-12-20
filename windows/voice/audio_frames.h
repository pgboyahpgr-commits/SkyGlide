#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>

namespace VoiceCapture {
// One 10 ms signed PCM frame at 16 kHz. Keep the original quiet consonants
// in the prefix even while adapting to steady background noise.
struct Detector {
 static constexpr int preRollBytes=160*2*40;
 int quiet=0,voiced=0,hot=0,clipped=0,frames=0,level=0,endpoint;
 bool active=false;
 float floor=65.f;
 explicit Detector(int ms=650):endpoint(std::clamp(ms,600,800)/10){}
 enum Event { idle,start,more,complete,reject };
 bool candidate()const{return active&&quiet==22&&voiced>=12&&clipped*5<=voiced;}
 Event feed(const short *samples){
  int sum=0,rails=0;
  for(int i=0;i<160;i++){
   int a=std::abs(int(samples[i]));
   sum+=a;rails+=a>=32760;
  }
  level=sum/160;
  int onset=std::clamp(int(floor*2.8f),105,2400);
  bool began=false;
  if(!active){
   if(level>onset)hot++;
   else{hot=0;floor+=.025f*(std::min(level,900)-floor);}
   if(hot<2)return idle;
   active=began=true;
  }
  ++frames;
  if(rails>=8)++clipped;
  // The release threshold must exceed quiet-room ripple even at the minimum floor.
  if(level>=std::max(80,onset*3/4)){++voiced;quiet=0;}else ++quiet;
  if(frames>=1450||quiet>=endpoint){
   bool bad=frames>=1450||voiced<12||clipped*5>voiced;
   active=false;quiet=voiced=frames=clipped=hot=0;
   return bad?reject:complete;
  }
  return began?start:more;
 }
};
}
