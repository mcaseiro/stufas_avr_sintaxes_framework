// SPDX-License-Identifier: Apache-2.0
#pragma once
#include <stdint.h>
#include <stddef.h>
namespace stufas {
constexpr uint16_t MAX_REQUEST = 220;
constexpr uint8_t MAX_TARGETS = 3;
constexpr uint32_t COMMAND = 0xFFFF0001UL, EXECUTE = 0xFFFF0013UL;
constexpr uint32_t GET_DATA = 0xFFFF0021UL, SET_ACTUATOR = 0xFFFF0801UL;
constexpr uint32_t ARG_STATE = 0xFFFFF001UL, ARG_DURATION = 0xFFFFF002UL;
constexpr uint32_t FIRST_ACTUATOR = 0xFFFF2001UL;
// Bench profile only; original duration unit was not consistently specified.
constexpr uint32_t MOCK_MAX_DURATION_MS = 600000UL;
enum class Error : uint8_t { ok=0, length=1, grammar=2, unsupported=3, device=4, duplicate=5, range=6, timeout=7 };
struct Operation { uint32_t duration_ms; uint8_t slot; bool on; };
class Intent {
 public:
  uint32_t command() const { return command_; }
  uint8_t count() const { return count_; }
  bool operation(uint8_t i, Operation& out) const {
    if (i >= count_) return false;
    out = operations_[i]; return true;
  }
 private:
  uint32_t command_ = 0;
  uint8_t count_ = 0;
  Operation operations_[MAX_TARGETS] = {};
  friend Error decode(const uint8_t*, size_t, Intent&);
};
// No device references, heap or output operations. Failure clears prior intent.
Error decode(const uint8_t* bytes, size_t length, Intent& out);
static_assert(sizeof(Intent) <= 40, "intent storage budget");
}
