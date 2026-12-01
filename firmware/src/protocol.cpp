// SPDX-License-Identifier: Apache-2.0
#include "stufas/protocol.hpp"
namespace stufas {
namespace {
class Reader {
 const uint8_t* data_; size_t size_, pos_ = 0;
 public:
 Reader(const uint8_t* data, size_t size): data_(data), size_(size) {}
 bool byte(uint8_t& b) { if (pos_ >= size_) return false; b=data_[pos_++]; return true; }
 bool exact(uint8_t expected) { uint8_t b; return byte(b) && b==expected; }
 bool number(uint8_t n, uint32_t& v) {
   v=0; for (uint8_t i=0; i<n; ++i) { uint8_t b; if (!byte(b)) return false; v=(v<<8)|b; } return true;
 }
 bool id(uint32_t& v) { return exact(0xce) && number(4,v); }
 bool uint_value(uint32_t& v) {
   uint8_t b; if (!byte(b)) return false;
   if (b<=0x7f) { v=b; return true; }
   if (b==0xcc) return number(1,v);
   if (b==0xcd) return number(2,v);
   if (b==0xce) return number(4,v);
   return false;
 }
 bool boolean(bool& v) { uint8_t b; if (!byte(b) || (b!=0xc2 && b!=0xc3)) return false; v=b==0xc3; return true; }
 bool map(uint8_t& n) { uint8_t b; if (!byte(b) || (b&0xf0)!=0x80) return false; n=b&15; return true; }
 bool end() const { return pos_==size_; }
};
}
Error decode(const uint8_t* bytes, size_t length, Intent& out) {
 out=Intent{};
 if (!bytes || !length || length>MAX_REQUEST) return Error::length;
 Reader r(bytes,length); Intent candidate; uint8_t count; uint32_t key, cmd;
 if (!r.map(count) || count<2 || !r.id(key) || key!=COMMAND || !r.id(cmd)) return Error::grammar;
 if (cmd!=GET_DATA && cmd!=SET_ACTUATOR) return Error::unsupported;
 candidate.command_=cmd;
 if (cmd==GET_DATA && count!=2) return Error::grammar;
 if (cmd==SET_ACTUATOR) {
   if (count<3 || count>MAX_TARGETS+2) return Error::grammar;
   uint8_t seen=0;
   for (uint8_t i=0; i<count-2; ++i) {
     uint8_t args; Operation op{};
     if (!r.id(key)) return Error::grammar;
     if (key<FIRST_ACTUATOR || key>=FIRST_ACTUATOR+MAX_TARGETS) return Error::device;
     op.slot=static_cast<uint8_t>(key-FIRST_ACTUATOR);
     uint8_t mask=static_cast<uint8_t>(1U<<op.slot);
     if (seen&mask) return Error::duplicate;
     seen|=mask;
     if (!r.map(args) || args!=2) return Error::grammar;
     uint8_t fields=0;
     for (uint8_t a=0; a<args; ++a) {
       if (!r.id(key)) return Error::grammar;
       if (key==ARG_STATE) { if (fields&1) return Error::duplicate; if (!r.boolean(op.on)) return Error::grammar; fields|=1; }
       else if (key==ARG_DURATION) { if (fields&2) return Error::duplicate; if (!r.uint_value(op.duration_ms)) return Error::grammar; fields|=2; }
       else return Error::grammar;
     }
     if (fields!=3) return Error::grammar;
     if (op.duration_ms>MOCK_MAX_DURATION_MS || (op.on && !op.duration_ms)) return Error::range;
     candidate.operations_[candidate.count_++]=op;
   }
 }
 if (!r.id(key) || key!=EXECUTE || !r.exact(0xc3) || !r.end()) return Error::grammar;
 out=candidate; return Error::ok;
}
}
