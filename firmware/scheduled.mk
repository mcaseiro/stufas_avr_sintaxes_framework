# SPDX-License-Identifier: Apache-2.0
# New candidate; never modifies the historical evidence-bound Makefile or uploads.
include Makefile
AVR_OBJDUMP ?= avr-objdump
SCHED := $(OUT)/scheduled
.PHONY: scheduled-mock
scheduled-mock:
	mkdir -p $(SCHED)
	$(AVR_CXX) --version
	$(AVR_CXX) $(COMMON) $(DEBUG) $(AVR) -c src/protocol.cpp -o $(SCHED)/protocol.o
	$(AVR_CXX) $(COMMON) $(DEBUG) $(AVR) -c src/protected_appliance.cpp -o $(SCHED)/protected_appliance.o
	$(AVR_CXX) $(COMMON) $(DEBUG) $(AVR) -c src/scheduled_mock.cpp -o $(SCHED)/scheduled_mock.o
	$(AVR_CXX) $(COMMON) $(DEBUG) $(AVR) -c src/mega_scheduled_mock.cpp -o $(SCHED)/mega_scheduled_mock.o
	$(AVR_CXX) $(AVR) -Wl,--gc-sections,-Map,$(SCHED)/firmware.map $(SCHED)/protocol.o $(SCHED)/protected_appliance.o $(SCHED)/scheduled_mock.o $(SCHED)/mega_scheduled_mock.o -o $(SCHED)/firmware.elf
	$(AVR_OBJCOPY) -O ihex -R .eeprom $(SCHED)/firmware.elf $(SCHED)/firmware.hex
	$(AVR_SIZE) -A $(SCHED)/firmware.elf > $(SCHED)/sections.txt
	cat $(SCHED)/sections.txt
	$(AVR_NM) -S --size-sort -C $(SCHED)/firmware.elf > $(SCHED)/symbols.txt
	$(AVR_OBJDUMP) -h -d -C $(SCHED)/firmware.elf > $(SCHED)/disassembly.txt
	python3 ../scripts/avr_memory_gate.py $(SCHED)/firmware.elf --size-tool $(AVR_SIZE)
	python3 ../scripts/scheduled_symbol_check.py --nm $(AVR_NM) $(SCHED)/firmware.elf
	cat $(SCHED)/*.su
	sha256sum $(SCHED)/firmware.elf $(SCHED)/firmware.hex
