# SPDX-License-Identifier: Apache-2.0
CXX ?= g++
AVR_CXX ?= avr-g++
AVR_AR ?= avr-ar
AVR_OBJCOPY ?= avr-objcopy
AVR_SIZE ?= avr-size
AVR_NM ?= avr-nm
AVRDUDE ?= avrdude
OUT := ../runtime/firmware
PORT ?=
PROGRAMMER ?= wiring
UPLOAD_BAUD ?= 115200
COMMON := -std=gnu++11 -Wall -Wextra -Werror -Iinclude -fno-exceptions -fno-rtti
DEBUG := -DSERIAL_DEBUG=1 -DDEBUG_WITH_MOCK_OBJECTS=1
RELEASE := -DSERIAL_DEBUG=0 -DDEBUG_WITH_MOCK_OBJECTS=0
AVR := -mmcu=atmega2560 -DF_CPU=16000000UL -Os -ffunction-sections -fdata-sections -fstack-usage
.PHONY: native mock release-core upload-mock size doctor
native:
	mkdir -p $(OUT)/native
	$(CXX) $(COMMON) $(DEBUG) -g -O1 -fsanitize=address,undefined -fno-omit-frame-pointer -no-pie src/protocol.cpp src/mock.cpp tests/native.cpp -o $(OUT)/native/tests
	$(OUT)/native/tests
	$(CXX) $(COMMON) $(RELEASE) -Os -c src/protocol.cpp -o $(OUT)/native/release.o
	python3 ../scripts/avr_release_symbols.py $(OUT)/native/release.o --nm nm
	@if $(CXX) $(COMMON) $(RELEASE) -fsyntax-only src/mock.cpp >$(OUT)/native/release-reject.log 2>&1; then echo "FAIL mock accepted in release"; exit 1; else grep -q 'Mock appliance requires both debug flags' $(OUT)/native/release-reject.log; fi
mock:
	mkdir -p $(OUT)/mock
	$(AVR_CXX) $(COMMON) $(DEBUG) $(AVR) -c src/protocol.cpp -o $(OUT)/mock/protocol.o
	$(AVR_CXX) $(COMMON) $(DEBUG) $(AVR) -c src/mock.cpp -o $(OUT)/mock/mock.o
	$(AVR_CXX) $(COMMON) $(DEBUG) $(AVR) -c src/mega_mock.cpp -o $(OUT)/mock/mega_mock.o
	$(AVR_CXX) $(AVR) -Wl,--gc-sections,-Map,$(OUT)/mock/firmware.map $(OUT)/mock/protocol.o $(OUT)/mock/mock.o $(OUT)/mock/mega_mock.o -o $(OUT)/mock/firmware.elf
	$(AVR_OBJCOPY) -O ihex -R .eeprom $(OUT)/mock/firmware.elf $(OUT)/mock/firmware.hex
	$(MAKE) size
release-core:
	mkdir -p $(OUT)/release
	$(AVR_CXX) $(COMMON) $(RELEASE) $(AVR) -c src/protocol.cpp -o $(OUT)/release/protocol.o
	$(AVR_AR) rcs $(OUT)/release/libstufas_protocol.a $(OUT)/release/protocol.o
	$(AVR_SIZE) $(OUT)/release/protocol.o
	$(AVR_NM) -S --size-sort $(OUT)/release/protocol.o
	python3 ../scripts/avr_release_symbols.py $(OUT)/release/protocol.o --nm $(AVR_NM)
size:
	$(AVR_SIZE) -A $(OUT)/mock/firmware.elf
	$(AVR_NM) -S --size-sort $(OUT)/mock/firmware.elf
	python3 ../scripts/avr_memory_gate.py $(OUT)/mock/firmware.elf --size-tool $(AVR_SIZE)
upload-mock:
	test "$(APPROVE)" = YES
	$(MAKE) mock
	python3 ../scripts/avr_port.py --upload --approve "$(APPROVE)" --port "$(PORT)" --avrdude "$(AVRDUDE)" --programmer "$(PROGRAMMER)" --baud "$(UPLOAD_BAUD)" --hex-file "$(OUT)/mock/firmware.hex"
doctor:
	$(AVR_CXX) --version
	$(AVR_SIZE) --version
	command -v $(AVRDUDE)
	command -v $(AVR_AR)
	command -v $(AVR_NM)
	command -v $(AVR_OBJCOPY)
