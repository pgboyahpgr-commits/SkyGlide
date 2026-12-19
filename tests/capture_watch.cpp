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
 for(unsigned tick=20;tick<35000;tick+=10){
  assert(!silence.packet(tick,160)); // packet size, not volume
  assert(!silence.finished(tick));
 }
 // The 30s diagnostic budget is separate from startup and transport health.
 Watch diagnostic(100,true);
 assert(!diagnostic.timeUp(3900));
 assert(diagnostic.packet(3900,160));
 for(unsigned tick=4000;tick<33900;tick+=100){
  assert(!diagnostic.packet(tick,160));
  assert(!diagnostic.finished(tick));
 }
 assert(diagnostic.timeUp(33900)&&diagnostic.finished(33900));
 assert(!diagnostic.expired(33900)); // still receiving, but capture must close
 assert(!diagnostic.packet(33900,160));
 Watch stall(0,true);
 assert(stall.packet(1,160));
 assert(stall.finished(2501)&&!stall.timeUp(2501)); // real stall before timeout
}
