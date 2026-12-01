// SPDX-License-Identifier: Apache-2.0
#include "stufas/scheduled_mock.hpp"
#include "stufas/mock.hpp"
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace stufas;
static std::string oracle;
static void writer(uint8_t b) { oracle.push_back(static_cast<char>(b)); }
static void frame(ScheduledMock& s,const std::vector<uint8_t>& p,uint32_t now) {
 s.feed(0x53,now);s.feed(0x34,now);s.feed(static_cast<uint8_t>(p.size()>>8),now);s.feed(static_cast<uint8_t>(p.size()),now);
 for(uint8_t b:p) s.feed(b,now);
}
static std::string drain(ScheduledMock& s,uint32_t now) {
 std::string out; unsigned turns=0; uint8_t b=0;
 while(s.busy()) { assert(++turns<=1024); s.tick(now); if(s.next_byte(b)) out.push_back(static_cast<char>(b)); }
 assert(!out.empty() && out.back()=='\n'); return out;
}
static std::vector<uint8_t> parse(const std::string& h) {
 assert(h.size()%2==0); std::vector<uint8_t> p;
 for(size_t i=0;i<h.size();i+=2) p.push_back(static_cast<uint8_t>(std::stoul(h.substr(i,2),nullptr,16)));
 return p;
}
static bool on(const ScheduledMock& s) { ActuatorSnapshot v{}; assert(s.snapshot(FIRST_ACTUATOR,v)); return v.on; }
int main() {
 std::string h; unsigned count=0;
 while(std::getline(std::cin,h)) {
  auto p=parse(h); ScheduledMock s; MockAppliance m; SerialFrame f(m); oracle.clear();
  frame(s,p,100); f.feed(0x53,100,writer);f.feed(0x34,100,writer);f.feed(static_cast<uint8_t>(p.size()>>8),100,writer);f.feed(static_cast<uint8_t>(p.size()),100,writer);
  // For an oversize packet the old framer emits exactly one error then discards.
  for(uint8_t b:p) f.feed(b,100,writer);
  assert(drain(s,100)==oracle);++count;
 }
 const auto get=parse("82ceffff0001ceffff0021ceffff0013c3");
 const auto set=parse("83ceffff0001ceffff0801ceffff200182cefffff001c3cefffff00201ceffff0013c3");
 ScheduledMock s; const uint32_t start=0xffffffffUL;
 frame(s,set,start); assert(s.busy() && on(s));
 // Full TX stall: expiry must proceed even though no next_byte is called.
 s.tick(0); assert(!on(s) && s.busy());
 // Busy input cannot mutate state or replace the already frozen response.
 frame(s,set,1); assert(!on(s));
 const auto first=drain(s,1); assert(first.find("4294909953,\"on\":true,\"duration_ms\":1")!=std::string::npos);
 frame(s,get,499);assert(!s.busy()); // each byte extends quarantine
 s.tick(998);frame(s,get,998);assert(!s.busy());
 s.tick(1498);frame(s,get,1498); assert(drain(s,1498).find("4294909953,\"on\":false,\"duration_ms\":1")!=std::string::npos);
 // A partial timeout generates exactly one response and drops the colliding byte.
 s.feed(0x53,2000);s.feed(0x53,2500);assert(drain(s,2500).find("\"error\":7")!=std::string::npos);
 frame(s,get,2501);assert(!s.busy());s.tick(3001);
 s.abort(3002);assert(s.busy());s.abort(3003);assert(drain(s,3003).find("\"error\":2")!=std::string::npos);
 frame(s,get,3503);assert(drain(s,3503).find("\"ok\":true")!=std::string::npos);
 // Fragmentation and overlapping magic with no partial expiry.
 s.feed(0x53,4000);s.feed(0x53,4001);s.feed(0x34,4002);s.feed(0,4003);s.feed(static_cast<uint8_t>(get.size()),4004);
 for(uint8_t b:get)s.feed(b,4005);
 assert(drain(s,4005).find("\"ok\":true")!=std::string::npos);
 std::cout<<"PASS scheduled mock: "<<count<<" exact legacy response comparisons; frozen snapshot, blocked TX expiry, quarantine, timeout, rollover and abort\n";
}
