// SPDX-License-Identifier: Apache-2.0
#include "stufas/watermark_workload.hpp"
#include <cassert>
#include <iostream>
int main() {
 stufas::ScheduledMock s;
 for(uint32_t i=0;i<128;++i) assert(stufas::diagnostic::cycle(s,0xffff0000UL+i*700000UL));
 std::cout<<"PASS diagnostic workload: 128 cycles, 83-byte SET, frozen drain, expiry, malformed, timeout, abort; synthetic time only\n";
}
