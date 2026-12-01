// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "stufas/protected_appliance.hpp"
#if SERIAL_DEBUG != 1 || DEBUG_WITH_MOCK_OBJECTS != 1
#error Scheduled mock requires both debug flags
#endif
namespace stufas {
// Foreground-owned isolated bench candidate. No physical control or persistence.
class ScheduledMock final {
 public:
  ScheduledMock() = default;
  ScheduledMock(const ScheduledMock&) = delete;
  ScheduledMock& operator=(const ScheduledMock&) = delete;
  void tick(uint32_t now);
  void feed(uint8_t byte, uint32_t now);
  void abort(uint32_t now);
  // Call only when the transmitter can accept one byte. False means no byte this turn.
  bool next_byte(uint8_t& out);
  bool busy() const { return active_; }
  bool snapshot(uint32_t id, ActuatorSnapshot& out) const { return appliance_.snapshot(id,out); }
 private:
  ProtectedAppliance appliance_;
  uint8_t bytes_[MAX_REQUEST] = {};
  uint16_t length_=0, used_=0, offset_=0;
  uint32_t last_=0, duration_[MAX_TARGETS]={};
  bool on_[MAX_TARGETS]={}, active_=false;
  uint8_t phase_=0, segment_=0;
  Error error_=Error::ok;
  char digits_[11]={};
  void reset() { phase_=0; length_=0; used_=0; }
  void discard(uint32_t now) { reset(); phase_=5; last_=now; }
  void begin(Error e);
  void format(uint32_t n);
  const char* literal() const;
};
static_assert(sizeof(ScheduledMock)<=384,"scheduler object budget (not total SRAM)");
}
