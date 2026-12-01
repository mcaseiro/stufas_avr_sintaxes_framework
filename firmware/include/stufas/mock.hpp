// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "stufas/protocol.hpp"
#if SERIAL_DEBUG != 1 || DEBUG_WITH_MOCK_OBJECTS != 1
#error Mock appliance requires both debug flags; not a release component.
#endif
namespace stufas {
using WriteByte = void (*)(uint8_t);
// No physical drivers. Volatile bench-only state, never a durable acknowledgement.
class MockAppliance {
 public:
  void request(const uint8_t*, size_t, uint32_t, WriteByte);
  void tick(uint32_t now);
  void error(Error, WriteByte) const;
 private:
  struct State { uint32_t started=0, duration=0; bool on=false; };
  State actuators_[MAX_TARGETS];
  void response(WriteByte) const;
};
class SerialFrame {
 public:
  explicit SerialFrame(MockAppliance& appliance): appliance_(appliance) {}
  void feed(uint8_t b, uint32_t now, WriteByte writer);
  void tick(uint32_t now, WriteByte writer);
  void abort(uint32_t now, WriteByte writer) { reset(); phase_=5; last_=now; appliance_.error(Error::grammar,writer); }
  static constexpr uint32_t TIMEOUT_MS = 500;
 private:
  MockAppliance& appliance_; // trusted fixed binding
  uint8_t bytes_[MAX_REQUEST] = {};
  uint16_t length_=0, used_=0;
  uint8_t phase_=0; // magic, second magic, high, low, payload, discard-until-idle
  uint32_t last_=0;
  void reset() { phase_=0; length_=0; used_=0; }
};
}
