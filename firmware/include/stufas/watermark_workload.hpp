// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "stufas/scheduled_mock.hpp"
#ifdef __AVR__
#include <avr/pgmspace.h>
#define WM_FLASH PROGMEM
#else
#define WM_FLASH
#endif
namespace stufas {
namespace diagnostic {
// Synthetic maximum-size request; all three actuators ON for 600000 ms.
static const uint8_t maximal[] WM_FLASH = {
 0x85,0xce,0xff,0xff,0x00,0x01,0xce,0xff,0xff,0x08,0x01,
 0xce,0xff,0xff,0x20,0x01,0x82,0xce,0xff,0xff,0xf0,0x01,0xc3,0xce,0xff,0xff,0xf0,0x02,0xce,0,9,0x27,0xc0,
 0xce,0xff,0xff,0x20,0x02,0x82,0xce,0xff,0xff,0xf0,0x01,0xc3,0xce,0xff,0xff,0xf0,0x02,0xce,0,9,0x27,0xc0,
 0xce,0xff,0xff,0x20,0x03,0x82,0xce,0xff,0xff,0xf0,0x01,0xc3,0xce,0xff,0xff,0xf0,0x02,0xce,0,9,0x27,0xc0,
 0xce,0xff,0xff,0x00,0x13,0xc3};
static_assert(sizeof(maximal)==83,"max SET payload");
inline uint8_t sample_byte(uint8_t i) {
#ifdef __AVR__
 return pgm_read_byte(maximal+i);
#else
 return maximal[i];
#endif
}
inline void request(ScheduledMock& s,uint32_t t,bool invalid) {
 s.feed(0x53,t);s.feed(0x34,t);s.feed(0,t);s.feed(sizeof(maximal),t);
 for(uint8_t i=0;i<sizeof(maximal);++i) s.feed(invalid && i==sizeof(maximal)-1?0xc2:sample_byte(i),t);
}
inline bool drain(ScheduledMock& s,uint32_t t,bool success) {
 uint16_t count=0; uint8_t b=0; uint8_t last=0;
 for(uint16_t i=0;i<1024 && s.busy();++i) {
  s.tick(t); if(s.next_byte(b)) {++count;last=b;}
 }
 return !s.busy() && last=='\n' && (success?count>300:count<100);
}
inline bool state(ScheduledMock& s,bool expected) {
 for(uint8_t i=0;i<MAX_TARGETS;++i) {ActuatorSnapshot v{};if(!s.snapshot(FIRST_ACTUATOR+i,v)||v.on!=expected)return false;}
 return true;
}
// No wall-clock/deadline inference from synthetic timestamps.
inline bool cycle(ScheduledMock& s,uint32_t t) {
 request(s,t,false);if(!s.busy()||!state(s,true))return false;
 s.tick(t+600000UL);if(!s.busy()||!state(s,false)||!drain(s,t+600000UL,true))return false;
 request(s,t+600001UL,true);if(!state(s,false)||!drain(s,t+600001UL,false))return false;
 s.feed(0x53,t+600002UL);s.tick(t+600502UL);if(!drain(s,t+600502UL,false))return false;
 s.abort(t+600503UL);if(!drain(s,t+600503UL,false))return false;
 s.tick(t+601003UL);return state(s,false);
}
}
}
#undef WM_FLASH
