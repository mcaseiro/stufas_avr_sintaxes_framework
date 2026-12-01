# SPDX-License-Identifier: Apache-2.0
# Separate build recipe preserves the source-bound A2 evidence.
include Makefile

# Relocatable candidate objects only; no firmware link, HEX or upload.
.PHONY: protected-core
protected-core:
	mkdir -p $(OUT)/protected
	$(AVR_CXX) $(COMMON) $(RELEASE) $(AVR) -c src/protocol.cpp -o $(OUT)/protected/protocol.o
	$(AVR_CXX) $(COMMON) $(RELEASE) $(AVR) -c src/protected_appliance.cpp -o $(OUT)/protected/protected_appliance.o
	$(AVR_SIZE) -A $(OUT)/protected/protocol.o $(OUT)/protected/protected_appliance.o
	python3 ../scripts/protected_symbol_check.py --nm $(AVR_NM) $(OUT)/protected/protocol.o $(OUT)/protected/protected_appliance.o
	cat $(OUT)/protected/*.su
