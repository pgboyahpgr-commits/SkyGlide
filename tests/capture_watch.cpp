#include "../windows/voice/capture_watch.h"
#include <cassert>

int main(){
 using VoiceCapture::Watch;
 Watch noPackets(100);
 assert(!noPackets.ready());
 assert(!noPackets.packet(200,0));
 assert(!noPackets.expired(4099));
 assert(noPackets.expired(4100));
 assert(!noPackets.packet(4100,160));
 assert(!noPackets.ready());

 Watch stream(10);
 assert(stream.packet(200,160)); // readiness is announced exactly once
 assert(stream.ready());
 assert(!stream.packet(1250,160));
 assert(!stream.packet(2000,0)); // empty wakeups do not renew the clock
 assert(!stream.expired(3749));
 assert(stream.expired(3750));

 Watch silence(0);
 assert(silence.packet(10,160));
 for(unsigned tick=20;tick<30000;tick+=10){
  assert(!silence.packet(tick,160)); // packet size, not volume
  assert(!silence.expired(tick));
 }
}
