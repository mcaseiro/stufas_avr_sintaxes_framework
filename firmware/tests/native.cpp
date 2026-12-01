// SPDX-License-Identifier: Apache-2.0
#include "stufas/mock.hpp"
#include <cassert>
#include <string>
#include <vector>
#include <random>
#include <iostream>
using namespace stufas;
using Bytes=std::vector<uint8_t>;
static std::string reply;
static void write(uint8_t b){ reply+=static_cast<char>(b); }
static void id(Bytes& b,uint32_t n){ b.push_back(0xce); for(int i=24;i>=0;i-=8)b.push_back(static_cast<uint8_t>(n>>i)); }
static Bytes get(){ Bytes b{0x82};id(b,COMMAND);id(b,GET_DATA);id(b,EXECUTE);b.push_back(0xc3);return b; }
static Bytes set(uint32_t duration, uint32_t target=FIRST_ACTUATOR,bool on=true,bool duplicate=false){
 Bytes b{static_cast<uint8_t>(duplicate?0x84:0x83)};id(b,COMMAND);id(b,SET_ACTUATOR);
 for(int i=0;i<(duplicate?2:1);++i){ id(b,target);b.push_back(0x82);id(b,ARG_STATE);b.push_back(on?0xc3:0xc2);id(b,ARG_DURATION);id(b,duration); }
 id(b,EXECUTE);b.push_back(0xc3);return b;
}
static void feed(SerialFrame& f,const Bytes& b,uint32_t now){ f.feed(0x53,now,write);f.feed(0x34,now,write);f.feed(static_cast<uint8_t>(b.size()>>8),now,write);f.feed(static_cast<uint8_t>(b.size()),now,write);for(auto v:b) f.feed(v,now,write); }
static bool ok(){return reply.find("\"ok\":true")!=std::string::npos;}
static bool on(){return reply.find("\"on\":true")!=std::string::npos;}
int main(){
 Intent i; auto g=get();auto s=set(100); assert(g.size()==17); assert(decode(g.data(),g.size(),i)==Error::ok && i.command()==GET_DATA && i.count()==0);
 assert(decode(s.data(),s.size(),i)==Error::ok && i.count()==1); Operation op;assert(i.operation(0,op)&&op.duration_ms==100&&op.on&&op.slot==0);assert(!i.operation(1,op));
 for(auto b:{g,s}) for(size_t n=0;n<b.size();++n){assert(decode(b.data(),n,i)!=Error::ok);assert(i.command()==0&&i.count()==0);}
 for(auto b:{set(0),set(600001),set(100,FIRST_ACTUATOR+3),set(100,FIRST_ACTUATOR,true,true)})assert(decode(b.data(),b.size(),i)!=Error::ok);
 auto invalid=s;invalid.back()=0xc2; assert(decode(invalid.data(),invalid.size(),i)!=Error::ok);invalid=s;invalid.push_back(0);assert(decode(invalid.data(),invalid.size(),i)!=Error::ok);
 // Three distinct targets; validate every operation before applying any.
 Bytes multi{0x85};id(multi,COMMAND);id(multi,SET_ACTUATOR);
 for(uint32_t d=0;d<3;++d){id(multi,FIRST_ACTUATOR+d);multi.push_back(0x82);id(multi,ARG_DURATION);multi.push_back(100);id(multi,ARG_STATE);multi.push_back(d==1?0xc2:0xc3);}
 id(multi,EXECUTE);multi.push_back(0xc3);
 assert(decode(multi.data(),multi.size(),i)==Error::ok&&i.count()==3);
 for(uint8_t j=0;j<3;++j){assert(i.operation(j,op)&&op.slot==j&&op.duration_ms==100&&op.on==(j!=1));}
 auto bad_multi=multi;bad_multi.back()=0xc2;
 {MockAppliance a;SerialFrame x(a);reply.clear();feed(x,bad_multi,0);assert(!ok());reply.clear();feed(x,g,1);assert(ok()&&!on());reply.clear();feed(x,multi,2);assert(ok());assert(reply.find("\"on\":true")!=std::string::npos);}
 // All single-byte mutations of the valid request: accepted mutations may change a permitted value, never access outside the profile.
 for(size_t p=0;p<s.size();++p) for(unsigned v=0;v<256;++v){auto b=s;b[p]=static_cast<uint8_t>(v);if(decode(b.data(),b.size(),i)==Error::ok){assert(i.count()<=MAX_TARGETS);for(uint8_t j=0;j<i.count();++j){assert(i.operation(j,op)&&op.slot<MAX_TARGETS&&op.duration_ms<=MOCK_MAX_DURATION_MS);}}}
 std::mt19937 rng(12345);for(unsigned k=0;k<20000;++k){Bytes b(rng()%256);for(auto& v:b)v=static_cast<uint8_t>(rng());(void)decode(b.data(),b.size(),i);}
 MockAppliance app;SerialFrame f(app); reply.clear();feed(f,g,0);assert(ok()&&!on()&&reply.find("10000")!=std::string::npos);
 reply.clear();feed(f,s,10);assert(ok()&&on());reply.clear();feed(f,invalid,11);assert(!ok());reply.clear();feed(f,g,12);assert(ok()&&on());
 reply.clear();feed(f,g,110);assert(ok()&&!on());
 reply.clear();f.feed(0x53,111,write);f.feed(0x34,111,write);f.tick(611,write);assert(!ok()&&reply.find("\"error\":7")!=std::string::npos);
 reply.clear();f.feed(0x53,612,write);f.feed(0x34,612,write);f.feed(0xff,612,write);f.feed(0xff,612,write);assert(!ok());reply.clear();feed(f,s,613);assert(reply.empty());f.tick(1113,write);feed(f,g,1114);assert(ok()&&!on());
 reply.clear();feed(f,s,0xfffffff0UL);assert(ok()&&on());reply.clear();feed(f,g,0x54);assert(ok()&&!on());
 // Every split point with partial frames within deadline.
 Bytes frame{0x53,0x34,0,static_cast<uint8_t>(g.size())};frame.insert(frame.end(),g.begin(),g.end());
 for(size_t n=1;n<frame.size();++n){MockAppliance a;SerialFrame x(a);reply.clear();for(size_t j=0;j<n;++j)x.feed(frame[j],1,write);assert(reply.empty());for(size_t j=n;j<frame.size();++j)x.feed(frame[j],20,write);assert(ok());}
 std::cout<<"PASS native parser, mock dispatcher, framing, timeout, wraparound, exhaustive byte mutations and 20000 random inputs\n";
}
