#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>

namespace VoiceCapture {
// Interleaved little-endian Windows mix formats. Preserve fractional time
// across packet boundaries, including 44.1 kHz and odd USB packet sizes.
struct NativePcm {
 unsigned rate=0,output=0,channels=0,width=0;
 bool floating=false;
 unsigned phase=0;
 double sum=0;
 bool configure(unsigned hz,unsigned target,unsigned count,unsigned bytes,bool fp){
  if(hz<8000||hz>192000||(target!=16000&&target!=24000)||!count||count>32||
     (fp?bytes!=4:(bytes<2||bytes>4)))return false;
  rate=hz;output=target;channels=count;width=bytes;floating=fp;reset();
  return true;
 }
 void reset(){phase=0;sum=0;}
 double read(const unsigned char* p)const{
  if(floating){
   float f;std::memcpy(&f,p,4);
   return std::isfinite(f)?std::clamp(double(f),-1.,1.)*32768:0.;
  }
  std::uint32_t v=0;
  for(unsigned i=0;i<width;i++)v|=std::uint32_t(p[i])<<(8*(4-width+i));
  return std::int32_t(v)/65536.;
 }
 template<class Emit>
 void packet(const unsigned char* bytes,unsigned frames,Emit emit){
  for(unsigned i=0;i<frames;i++){
   double mono=0,dominant=0;
   if(bytes){
    for(unsigned c=0;c<channels;c++,bytes+=width){
     const double v=read(bytes);
     mono+=v;
     if(std::abs(v)>std::abs(dominant))dominant=v;
    }
    mono/=channels;
    // Some headsets expose a blank or polarity-inverted second channel.
    if(std::abs(mono)*2<=std::abs(dominant))mono=dominant;
   }
   unsigned left=output;
   while(left){
    unsigned span=std::min(left,rate-phase);
    sum+=mono*span;
    phase+=span;left-=span;
    if(phase==rate){
     emit(short(std::clamp(std::round(sum/rate),-32768.,32767.)));
     reset();
    }
   }
  }
 }
};
// Digital silence after a successful utterance can be a hardware noise gate.
// Only diagnose sustained silence at startup, and clear it on actual signal.
struct StartupSignal {
 unsigned quiet=0;
 bool heard=false,warned=false;
 enum Event {none,missing,restored};
 Event frame(int peak){
  if(heard)return none;
  if(peak>8){heard=true;return warned?restored:none;}
  if(!warned&&++quiet>=800){warned=true;return missing;}
  return none;
 }
};
}
