#define ONX_ASSIST_EXTERNAL_TEST
#include "../../firmware/src/onx_assist_external.h"
#include <cassert>
int main() {
  using namespace onx_assist_external;
  assert(valid_entity(""));
  assert(valid_entity("sensor.voice_pe_1a2b3c_assist_display"));
  assert(!valid_entity("sensor._assist_display"));
  assert(!valid_entity("sensor.voice_pe_voice_timer"));
  assert(!valid_entity("text_sensor.voice_pe_assist_display"));
  assert(!valid_entity("sensor.Voice_assist_display"));
  assert(device_entity("sensor.voice_pe_1a2b3c_assist_display", "button", "_assist_start") ==
         "button.voice_pe_1a2b3c_assist_start");
  assert(event_from("stt") == Event::STT && event_from("tts") == Event::TTS && event_from("x") == Event::NONE);
  Tracker tracker;
  Parsed p{Event::IDLE, 4, ""};
  assert(tracker.accept(p));
  assert(!tracker.accept(p));  // HA resends the current state on reconnect.
  p.sequence = 5; p.event = Event::LISTEN;
  assert(tracker.accept(p));
  p.event = Event::NONE; p.sequence = 6;
  assert(!tracker.accept(p));
  return 0;
}
