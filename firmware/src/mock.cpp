// SPDX-License-Identifier: Apache-2.0
#include "stufas/mock.hpp"
#ifdef __AVR__
#include <avr/pgmspace.h>
#define TEXT(s) PSTR(s)
static void text(stufas::WriteByte w, const char* s) { uint8_t b; while ((b=pgm_read_byte(s++))!=0) w(b); }
#else
#define TEXT(s) s
static void text(stufas::WriteByte w, const char* s) { while (*s) w(static_cast<uint8_t>(*s++)); }
#endif
namespace stufas {
namespace {
void number(WriteByte w, uint32_t n) {
 char digits[10]; uint8_t used=0;
 do { digits[used++]=static_cast<char>('0'+n%10); n/=10; } while(n);
 while(used) w(static_cast<uint8_t>(digits[--used]));
}
void signed_number(WriteByte w, int16_t n) { if(n<0) { w('-'); number(w,static_cast<uint32_t>(-static_cast<int32_t>(n))); } else number(w,static_cast<uint32_t>(n)); }
void sample(WriteByte w, uint32_t id, int16_t temp, uint16_t humidity) {
 text(w,TEXT("{\"id\":")); number(w,id); text(w,TEXT(",\"temperature_centi_c\":")); signed_number(w,temp);
 text(w,TEXT(",\"humidity_centi_pct\":")); number(w,humidity); w('}');
}
}
void MockAppliance::error(Error e, WriteByte w) const {
 text(w,TEXT("{\"profile\":\"mock-serial-v0\",\"ok\":false,\"error\":")); number(w,static_cast<uint8_t>(e)); text(w,TEXT("}\n"));
}
void MockAppliance::tick(uint32_t now) {
 for (uint8_t i=0;i<MAX_TARGETS;++i) { State& s=actuators_[i]; if(s.on && static_cast<uint32_t>(now-s.started)>=s.duration) s.on=false; }
}
void MockAppliance::request(const uint8_t* b,size_t n,uint32_t now,WriteByte w) {
 Intent intent; Error e=decode(b,n,intent);
 if(e!=Error::ok) { error(e,w); return; }
 // Only private simulated state is modified, after complete validation.
 for(uint8_t i=0;i<intent.count();++i) {
   Operation op{}; if (!intent.operation(i,op) || op.slot>=MAX_TARGETS) { error(Error::device,w); return; }
 }
 for(uint8_t i=0;i<intent.count();++i) {
   Operation op{}; (void)intent.operation(i,op);
   State& s=actuators_[op.slot]; s.on=op.on; s.started=now; s.duration=op.duration_ms;
 }
 response(w);
}
void MockAppliance::response(WriteByte w) const {
 text(w,TEXT("{\"profile\":\"mock-serial-v0\",\"ok\":true,\"durable\":false,\"sensors\":["));
 sample(w,0xFFFF1001UL,2550,7750); w(','); sample(w,0xFFFF1002UL,-1050,10000); w(',');
 sample(w,0xFFFF1005UL,2410,8010); w(','); sample(w,0xFFFF1006UL,2490,7900);
 text(w,TEXT("],\"actuators\":["));
 for(uint8_t i=0;i<MAX_TARGETS;++i) {
   if(i) w(',');
   text(w,TEXT("{\"id\":")); number(w,FIRST_ACTUATOR+i); text(w,TEXT(",\"on\":"));
   if(actuators_[i].on) text(w,TEXT("true")); else text(w,TEXT("false"));
   text(w,TEXT(",\"duration_ms\":")); number(w,actuators_[i].duration); w('}');
 }
 text(w,TEXT("]}\n"));
}
void SerialFrame::tick(uint32_t now,WriteByte w) {
 appliance_.tick(now);
 if(phase_ && static_cast<uint32_t>(now-last_)>=TIMEOUT_MS) {
   if(phase_!=5) appliance_.error(Error::timeout,w);
   reset();
 }
}
void SerialFrame::feed(uint8_t b,uint32_t now,WriteByte w) {
 tick(now,w); last_=now;
 switch(phase_) {
 case 0: if(b==0x53) phase_=1; break;
 case 1: if(b==0x34) phase_=2; else phase_=b==0x53?1:0; break;
 case 2: length_=static_cast<uint16_t>(b)<<8; phase_=3; break;
 case 3: length_|=b; used_=0; if(!length_ || length_>MAX_REQUEST) { appliance_.error(Error::length,w); phase_=5; } else phase_=4; break;
 case 4: bytes_[used_++]=b; if(used_==length_) { appliance_.request(bytes_,length_,now,w); reset(); } break;
 case 5: break;
 default: reset(); break;
 }
}
}
