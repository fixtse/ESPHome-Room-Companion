#define ONX_ASSIST_EXTERNAL_TEST
#include "../../firmware/src/onx_assist_external.h"
#include <cassert>
int main() {
  using namespace onx_assist_external;
  assert(valid_entity(""));
  assert(valid_entity("sensor.voice_pe_1a2b3c_assist_display"));
  assert(!valid_entity("sensor."));
  assert(valid_entity("sensor.kitchen_assist_activity"));
  assert(!valid_entity("text_sensor.voice_pe_assist_display"));
  assert(!valid_entity("sensor.Voice_assist_display"));
  assert(device_entity("sensor.voice_pe_1a2b3c_assist_display", "button", "_assist_start") ==
         "button.voice_pe_1a2b3c_assist_start");
  assert(event_from("transcribed") == Event::STT && event_from("speaking") == Event::TTS && event_from("x") == Event::NONE);
  Tracker tracker;
  Parsed p{Event::IDLE, 4, ""};
  assert(tracker.accept(p));
  assert(!tracker.accept(p));  // HA resends the current state on reconnect.
  p.sequence = 5; p.event = Event::LISTEN;
  assert(tracker.accept(p));
  p.event = Event::NONE; p.sequence = 6;
  assert(!tracker.accept(p));
  assert(clean_reply("Sunny, 21 °C \uE200cite\uE202turn0forecast0\uE201.") == "Sunny, 21 °C.");
  assert(clean_reply("A\uE000B 🏠") == "AB 🏠");
  assert(clean_reply("Hola") == "Hola");
  assert(clean_reply("Está **nublado**. \uE200cite\uE202turn0forecast0\uE201") == "Está **nublado**.");
  assert(emphasis("Está **nublado** y a __10 °C__.", 0x62B0FF) == "Está #62B0FF nublado# y a #62B0FF 10 °C#.");
  assert(emphasis("Room #2 is **on**", 0x62B0FF) == "Room #2 is on");
  assert(emphasis("snake_case * item", 0x62B0FF) == "snake_case * item");
  assert(emphasis("a **b** c **d", 0x62B0FF) == "a #62B0FF b# c **d");
  return 0;
}
