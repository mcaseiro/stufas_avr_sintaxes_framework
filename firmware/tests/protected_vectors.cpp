// SPDX-License-Identifier: Apache-2.0
// Host witness only. Never linked to target firmware.
#include "stufas/protected_appliance.hpp"
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
#include <type_traits>
using namespace stufas;
static_assert(!std::is_copy_constructible<ProtectedAppliance>::value,"no copies");
static_assert(!std::is_move_constructible<ProtectedAppliance>::value,"no moves");
static ActuatorSnapshot read(const ProtectedAppliance& a,uint8_t i) {
 ActuatorSnapshot s{}; assert(a.snapshot(FIRST_ACTUATOR+i,s)); return s;
}
static bool equal(const ActuatorSnapshot& a,const ActuatorSnapshot& b) {
 return a.id==b.id && a.started_ms==b.started_ms && a.duration_ms==b.duration_ms && a.on==b.on;
}
int main() {
 ProtectedAppliance a,b; Intent empty;
 assert(a.apply(empty,0)==Error::unsupported);
 for(uint8_t i=0;i<3;++i) { auto s=read(a,i); assert(!s.on && !s.duration_ms && !s.started_ms); }
 ActuatorSnapshot invalid{}; assert(!a.snapshot(0xFFFF2004UL,invalid) && invalid.id==0);
 assert(!a.snapshot(0xFFFFFFFFUL,invalid)); assert(!a.snapshot(0,invalid));
 for(unsigned i=0;i<256;++i) { SensorDescriptor s{}; bool ok=ProtectedAppliance::sensor(static_cast<uint8_t>(i),s); assert(ok==(i<4)); if(ok) std::cout<<"S "<<s.id<<'\n'; else assert(!s.id); }
 // Reject malformed requests while a simulated output is active, not only when idle.
 const uint8_t on[]={0x83,0xce,0xff,0xff,0x00,0x01,0xce,0xff,0xff,0x08,0x01,0xce,0xff,0xff,0x20,0x01,0x82,0xce,0xff,0xff,0xf0,0x01,0xc3,0xce,0xff,0xff,0xf0,0x02,0xcc,0x20,0xce,0xff,0xff,0x00,0x13,0xc3};
 assert(a.ingest(on,sizeof(on),0xfffffff0UL)==Error::ok);
 auto active=read(a,0);assert(active.on && active.duration_ms==32);
 for(size_t n=0;n<sizeof(on);++n) { assert(a.ingest(on,n,0xfffffff1UL)!=Error::ok);assert(equal(read(a,0),active)); }
 assert(!read(b,0).on);assert(b.ingest(on,sizeof(on),17)==Error::ok);assert(equal(read(a,0),active));
 b.tick(49);assert(!read(b,0).on && read(a,0).on);a.tick(15);assert(read(a,0).on);a.tick(16);assert(!read(a,0).on);
 // Fresh independently owned instances for the corpus.
 std::string hex; uint32_t t=0xfffffff0UL;
 while(std::getline(std::cin,hex)) {
  std::vector<uint8_t> data; assert(hex.size()%2==0);
  for(size_t j=0;j<hex.size();j+=2) data.push_back(static_cast<uint8_t>(std::stoul(hex.substr(j,2),nullptr,16)));
  ActuatorSnapshot before[3]={read(a,0),read(a,1),read(a,2)};
  Intent intent; Error expected=decode(data.data(),data.size(),intent);
  Error actual=a.ingest(data.data(),data.size(),t); assert(actual==expected);
  if(expected==Error::ok) for(uint8_t i=0;i<intent.count();++i) { Operation o{};assert(intent.operation(i,o));before[o.slot].on=o.on;before[o.slot].duration_ms=o.duration_ms;before[o.slot].started_ms=t; }
  for(uint8_t i=0;i<3;++i) { assert(equal(read(a,i),before[i])); assert(!read(b,i).on && read(b,i).duration_ms==(i==0?32:0)); auto copy=read(a,i);copy.on=!copy.on;assert(copy.on!=read(a,i).on); }
  std::cout<<"R "<<static_cast<unsigned>(actual)<<'\n';
  // Verify expiry at exactly duration across wrap; no premature expiry.
  for(uint8_t step=0;step<3;++step) { uint32_t earliest=MOCK_MAX_DURATION_MS+1; for(uint8_t i=0;i<3;++i) { auto s=read(a,i);if(s.on && s.duration_ms<earliest) earliest=s.duration_ms; } if(earliest>MOCK_MAX_DURATION_MS) break; a.tick(t+earliest-1); for(uint8_t i=0;i<3;++i) if(before[i].on && before[i].duration_ms>=earliest) assert(read(a,i).on); a.tick(t+earliest);for(uint8_t i=0;i<3;++i) if(before[i].on) assert(read(a,i).on==(before[i].duration_ms>earliest)); }
  t+=17;
 }
 // Null ingress and invalid snapshot cannot mutate state or expose addresses.
 auto before=read(a,0);assert(a.ingest(nullptr,17,0)==Error::length);assert(equal(before,read(a,0)));
}
