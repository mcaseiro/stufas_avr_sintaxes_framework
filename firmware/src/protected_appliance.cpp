// SPDX-License-Identifier: Apache-2.0
#include "stufas/protected_appliance.hpp"
namespace stufas {
ProtectedAppliance::State* ProtectedAppliance::resolve(uint8_t slot) {
 switch(slot) { case 0:return &first_; case 1:return &second_; case 2:return &third_; default:return nullptr; }
}
const ProtectedAppliance::State* ProtectedAppliance::resolve(uint8_t slot) const {
 switch(slot) { case 0:return &first_; case 1:return &second_; case 2:return &third_; default:return nullptr; }
}
Error ProtectedAppliance::ingest(const uint8_t* bytes,size_t length,uint32_t now) {
 Intent intent; const Error e=decode(bytes,length,intent);
 return e==Error::ok?apply(intent,now):e;
}
Error ProtectedAppliance::apply(const Intent& intent,uint32_t now) {
 if(intent.command()==GET_DATA) return intent.count()==0?Error::ok:Error::grammar;
 if(intent.command()!=SET_ACTUATOR) return Error::unsupported;
 const uint8_t n=intent.count(); if(n==0 || n>MAX_TARGETS) return Error::grammar;
 // All checks precede the first mutation. Only the private resolver supplies addresses.
 uint8_t seen=0;
 for(uint8_t i=0;i<n;++i) {
  Operation op{}; if(!intent.operation(i,op) || !resolve(op.slot)) return Error::device;
  const uint8_t bit=static_cast<uint8_t>(1U<<op.slot);
  if(seen&bit) return Error::duplicate;
  seen|=bit;
  if(op.duration_ms>MOCK_MAX_DURATION_MS || (op.on && !op.duration_ms)) return Error::range;
 }
 for(uint8_t i=0;i<n;++i) {
  Operation op{}; (void)intent.operation(i,op);
  State& s=*resolve(op.slot); s.started=now; s.duration=op.duration_ms; s.on=op.on;
 }
 return Error::ok;
}
void ProtectedAppliance::tick(uint32_t now) {
 for(uint8_t i=0;i<MAX_TARGETS;++i) {
  State& s=*resolve(i); if(s.on && static_cast<uint32_t>(now-s.started)>=s.duration) s.on=false;
 }
}
bool ProtectedAppliance::snapshot(uint32_t id,ActuatorSnapshot& out) const {
 out=ActuatorSnapshot{};
 if(id<FIRST_ACTUATOR || id>=FIRST_ACTUATOR+MAX_TARGETS) return false;
 const State& s=*resolve(static_cast<uint8_t>(id-FIRST_ACTUATOR));
 out=ActuatorSnapshot{id,s.started,s.duration,s.on}; return true;
}
bool ProtectedAppliance::sensor(uint8_t ordinal,SensorDescriptor& out) {
 out=SensorDescriptor{};
 switch(ordinal) { case 0:out.id=0xFFFF1001UL;break; case 1:out.id=0xFFFF1002UL;break;
 case 2:out.id=0xFFFF1005UL;break; case 3:out.id=0xFFFF1006UL;break; default:return false; }
 return true;
}
}
