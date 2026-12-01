// SPDX-License-Identifier: Apache-2.0
#include "stufas/scheduled_mock.hpp"
#ifdef __AVR__
#include <avr/pgmspace.h>
#define TEXT(s) PSTR(s)
static uint8_t read_text(const char* p) { return pgm_read_byte(p); }
#else
#define TEXT(s) s
static uint8_t read_text(const char* p) { return static_cast<uint8_t>(*p); }
#endif
namespace stufas {
void ScheduledMock::begin(Error e) {
 error_=e; segment_=0; offset_=0; active_=true;
 if(e==Error::ok) for(uint8_t i=0;i<MAX_TARGETS;++i) {
  ActuatorSnapshot s{}; (void)appliance_.snapshot(FIRST_ACTUATOR+i,s);
  duration_[i]=s.duration_ms; on_[i]=s.on;
 }
}
void ScheduledMock::tick(uint32_t now) {
 appliance_.tick(now);
 if(phase_ && static_cast<uint32_t>(now-last_)>=500UL) {
  if(phase_!=5 && !active_) begin(Error::timeout);
  reset();
 }
}
void ScheduledMock::feed(uint8_t b,uint32_t now) {
 tick(now);
 // One outstanding request. Never apply a request received during transmission.
 if(active_) { discard(now); return; }
 last_=now;
 switch(phase_) {
 case 0: if(b==0x53) phase_=1; break;
 case 1: if(b==0x34) phase_=2; else phase_=b==0x53?1:0; break;
 case 2: length_=static_cast<uint16_t>(b)<<8; phase_=3; break;
 case 3: length_|=b; used_=0; if(!length_ || length_>MAX_REQUEST) { begin(Error::length); discard(now); } else phase_=4; break;
 case 4: bytes_[used_++]=b; if(used_==length_) { begin(appliance_.ingest(bytes_,length_,now)); reset(); } break;
 case 5: break;
 default: reset(); break;
 }
}
void ScheduledMock::abort(uint32_t now) {
 tick(now);
 if(!active_) begin(Error::grammar);
 discard(now);
}
void ScheduledMock::format(uint32_t n) {
 uint8_t used=0;
 do { digits_[used++]=static_cast<char>('0'+n%10); n/=10; } while(n);
 digits_[used]=0;
 for(uint8_t i=0;i<used/2;++i) { const char c=digits_[i]; digits_[i]=digits_[used-1-i]; digits_[used-1-i]=c; }
}
const char* ScheduledMock::literal() const {
 if(error_!=Error::ok) {
  if(segment_==0) return TEXT("{\"profile\":\"mock-serial-v0\",\"ok\":false,\"error\":");
  return TEXT("}\n");
 }
 switch(segment_) {
 case 0: return TEXT("{\"profile\":\"mock-serial-v0\",\"ok\":true,\"durable\":false,\"sensors\":[{\"id\":4294905857,\"temperature_centi_c\":2550,\"humidity_centi_pct\":7750},{\"id\":4294905858,\"temperature_centi_c\":-1050,\"humidity_centi_pct\":10000},{\"id\":4294905861,\"temperature_centi_c\":2410,\"humidity_centi_pct\":8010},{\"id\":4294905862,\"temperature_centi_c\":2490,\"humidity_centi_pct\":7900}],\"actuators\":[");
 case 1: return TEXT("{\"id\":4294909953,\"on\":");
 case 6: return TEXT(",{\"id\":4294909954,\"on\":");
 case 11:return TEXT(",{\"id\":4294909955,\"on\":");
 case 2: case 7: case 12: return on_[(segment_-2)/5]?TEXT("true"):TEXT("false");
 case 3: case 8: case 13: return TEXT(",\"duration_ms\":");
 case 5: case 10: case 15: return TEXT("}");
 case 16: return TEXT("]}\n");
 default: return TEXT("");
 }
}
bool ScheduledMock::next_byte(uint8_t& out) {
 if(!active_) return false;
 const bool numeric=error_!=Error::ok?segment_==1:segment_==4 || segment_==9 || segment_==14;
 uint8_t b;
 if(numeric) {
  if(offset_==0) format(error_!=Error::ok?static_cast<uint8_t>(error_):duration_[(segment_-4)/5]);
  b=static_cast<uint8_t>(digits_[offset_]);
 } else b=read_text(literal()+offset_);
 if(!b) { ++segment_; offset_=0; return false; }
 ++offset_; out=b;
 if(b=='\n') active_=false;
 return true;
}
}
