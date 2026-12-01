// SPDX-License-Identifier: Apache-2.0
// Host-only oracle adapter; no device, UART or production firmware changes.
#include "stufas/protocol.hpp"
#include <iostream>
#include <string>
#include <vector>
#include <stdexcept>
int main() {
    stufas::Intent intent;
    std::string hex;
    while (std::getline(std::cin, hex)) {
        if (hex.size()%2) return 2;
        std::vector<uint8_t> b;
        for (size_t i=0;i<hex.size();i+=2) b.push_back(static_cast<uint8_t>(std::stoul(hex.substr(i,2),nullptr,16)));
        auto error=stufas::decode(b.data(),b.size(),intent);
        std::cout<<static_cast<unsigned>(error)<<' '<<intent.command()<<' '<<static_cast<unsigned>(intent.count());
        for (uint8_t j=0;j<intent.count();++j) {
            stufas::Operation op{};
            if (!intent.operation(j,op)) return 3;
            std::cout<<' '<<static_cast<unsigned>(op.slot)<<','<<op.on<<','<<op.duration_ms;
        }
        std::cout<<'\n';
    }
}
