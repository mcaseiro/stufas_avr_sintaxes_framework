# SPDX-License-Identifier: Apache-2.0
# Diagnostic only. No upload target. Do not invoke included historical upload recipes.
include Makefile
AVR_OBJDUMP ?= avr-objdump
WM := $(OUT)/watermark
.PHONY: watermark-image
watermark-image:
	mkdir -p $(WM)
	$(AVR_CXX) $(COMMON) $(DEBUG) $(AVR) -c src/protocol.cpp -o $(WM)/protocol.o
	$(AVR_CXX) $(COMMON) $(DEBUG) $(AVR) -c src/protected_appliance.cpp -o $(WM)/protected_appliance.o
	$(AVR_CXX) $(COMMON) $(DEBUG) $(AVR) -c src/scheduled_mock.cpp -o $(WM)/scheduled_mock.o
	$(AVR_CXX) $(COMMON) $(DEBUG) $(AVR) -c src/mega_watermark.cpp -o $(WM)/mega_watermark.o
	$(AVR_CXX) -mmcu=atmega2560 $(DEBUG) -x assembler-with-cpp -c src/watermark.S -o $(WM)/watermark.o
	$(AVR_CXX) $(AVR) -Wl,--gc-sections,-Map,$(WM)/firmware.map $(WM)/protocol.o $(WM)/protected_appliance.o $(WM)/scheduled_mock.o $(WM)/mega_watermark.o $(WM)/watermark.o -o $(WM)/firmware.elf
	$(AVR_OBJCOPY) -O ihex -R .eeprom $(WM)/firmware.elf $(WM)/firmware.hex
	$(AVR_SIZE) -A $(WM)/firmware.elf > $(WM)/sections.txt
	$(AVR_NM) -n -S -C $(WM)/firmware.elf > $(WM)/symbols.txt
	$(AVR_OBJDUMP) -h -d -C $(WM)/firmware.elf > $(WM)/disassembly.txt
	python3 ../scripts/avr_memory_gate.py $(WM)/firmware.elf --size-tool $(AVR_SIZE)
	python3 ../scripts/scheduled_symbol_check.py --nm $(AVR_NM) $(WM)/firmware.elf
	cat $(WM)/sections.txt $(WM)/*.su
