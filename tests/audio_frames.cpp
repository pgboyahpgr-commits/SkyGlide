#include "../windows/voice/audio_frames.h"
#include <cassert>
#include <iostream>
using D=VoiceCapture::Detector;
int main(){
 static_assert(D::preRollBytes==12800);
 short frame[160]{};
 D vad;
 auto feed=[&](int value){std::fill_n(frame,160,short(value));return vad.feed(frame);};
 for(int i=0;i<20000;i++)assert(feed(i%90)==D::idle);
 assert(feed(1500)==D::idle);
 assert(feed(0)==D::idle);
 for(int ms:{600,650,800}){
  vad=D(ms);
  for(int i=0;i<100;i++){
   assert(feed(900)==D::idle);
   assert(feed(900)==D::start);
   for(int j=0;j<40;j++)assert(feed(800)==D::more);
   for(int j=0;j<44;j++){assert(feed(20)==D::more);assert(vad.candidate()==(j==21));}
   assert(feed(800)==D::more);assert(!vad.candidate());
   for(int j=1;j<ms/10;j++)assert(feed(0)==D::more);
   assert(feed(0)==D::complete);
  }
 }
 vad=D();
 for(int j=0;j<40;j++)feed(-32768);
 for(int j=1;j<65;j++)feed(0);
 assert(feed(0)==D::reject);
 for(int i=0;i<1450;i++)feed(1000);
 assert(feed(1000)==D::reject);
 // Accelerated frame count equivalent to two hours. This checks detector
 // state only. It cannot test the Windows audio driver or wall-clock uptime.
 vad=D();
 int complete=0,starts=0;
 for(int i=0;i<720000;i++){
  const int pos=i%600;
  auto event=feed(pos>=200&&pos<260?900:i%64);
  starts+=event==D::start;
  complete+=event==D::complete;
  assert(event!=D::reject);
 }
 assert(starts==1200&&complete==1200&&!vad.active);
 std::cout<<"PASS 720000 frames and 1200 endpoints in accelerated playback\n";
 std::cout<<"PASS PCM silence, impulses, pauses, clipping, bounds and 300 utterances\n";
}
