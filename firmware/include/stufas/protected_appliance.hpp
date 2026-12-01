// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "stufas/protocol.hpp"
namespace stufas {
// Candidate logical state only; no GPIO, transport, SD or production authority.
struct ActuatorSnapshot { uint32_t id, started_ms, duration_ms; bool on; };
struct SensorDescriptor { uint32_t id; };
class ProtectedAppliance final {
 public:
  ProtectedAppliance() = default;
  ProtectedAppliance(const ProtectedAppliance&) = delete;
  ProtectedAppliance& operator=(const ProtectedAppliance&) = delete;
  ProtectedAppliance(ProtectedAppliance&&) = delete;
  ProtectedAppliance& operator=(ProtectedAppliance&&) = delete;
  Error ingest(const uint8_t* bytes, size_t length, uint32_t now);
  // Typed intentions are not authorization for real hardware.
  Error apply(const Intent& intent, uint32_t now);
  void tick(uint32_t now);
  bool snapshot(uint32_t id, ActuatorSnapshot& out) const;
  static bool sensor(uint8_t ordinal, SensorDescriptor& out);
 private:
  struct State { uint32_t started=0, duration=0; bool on=false; };
  State first_, second_, third_;
  // Trusted fixed bindings; no pointer table in RAM, no externally supplied addresses.
  State* resolve(uint8_t slot);
  const State* resolve(uint8_t slot) const;
};
static_assert(sizeof(ProtectedAppliance)<=40,"candidate private state budget");
}
