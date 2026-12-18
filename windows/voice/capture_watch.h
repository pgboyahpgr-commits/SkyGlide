#pragma once
#include <cstdint>

namespace VoiceCapture {
// A driver can accept Start() yet never deliver a packet. This clock checks
// transport, not speech: a packet with quiet/silent samples is still live.
class Watch {
 std::uint64_t last;
 bool seen=false;
public:
 explicit Watch(std::uint64_t start):last(start){}
 bool ready() const{return seen;}
 bool expired(std::uint64_t now) const{return now-last>=(seen?2500u:4000u);}
 bool packet(std::uint64_t now,unsigned samples){
  if(!samples||expired(now))return false;
  last=now;
  if(seen)return false;
  return seen=true;
 }
};
enum class Start{handled,unavailable,denied};
}
