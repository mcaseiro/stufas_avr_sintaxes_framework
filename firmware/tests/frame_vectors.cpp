// SPDX-License-Identifier: Apache-2.0
// Host-only actual firmware framing and serializer oracle.
#include "stufas/mock.hpp"
#include <iostream>
#include <sstream>
#include <string>
#include <stdexcept>
#include <memory>
static unsigned step;
static std::string output;
static void writer(uint8_t b) {
    if(b=='\n') { std::cout<<step<<'\t'<<output<<'\n'; output.clear(); }
    else { if(output.size()>=1024) throw std::runtime_error("response bound"); output.push_back(static_cast<char>(b)); }
}
int main() {
    std::string line;
    stufas::MockAppliance appliance;
    std::unique_ptr<stufas::SerialFrame> frame(new stufas::SerialFrame(appliance));
    unsigned next=0;
    while(std::getline(std::cin,line)) {
        std::istringstream in(line); std::string op, hex; uint32_t now;
        in>>op;
        if(op=="reset") { appliance=stufas::MockAppliance{}; frame.reset(new stufas::SerialFrame(appliance)); next=0; std::cout<<"RESET\n"; continue; }
        if(!(in>>now)) return 2;
        step=next++;
        if(op=="feed") { in>>hex; if(hex.size()%2) return 2; for(size_t i=0;i<hex.size();i+=2) frame->feed(static_cast<uint8_t>(std::stoul(hex.substr(i,2),nullptr,16)),now,writer); }
        else if(op=="tick") frame->tick(now,writer);
        else if(op=="abort") frame->abort(now,writer);
        else return 2;
        if(!output.empty()) return 3;
    }
}
