# Historical AVR inventory — STF-00-A2-A

Accepted source commit `f1192de1fc9030fff7a4be37378413211096b093`; 792 tracked legacy paths. Read-only source inspection; no dependency resolution, build or application execution. Hashes below bind inspected inputs, not license clearance.

## PlatformIO and archived libraries

Historical board megaatmega2560 / Arduino / atmelavr; no pinned platform or toolchain version in platformio.ini; LTO and BOARD_HAS_PSRAM flags. Monitor/upload 112500 vs firmware 115200. `extra_script.py` and library extra scripts must be reviewed before any execution. Archived .pio dependencies are evidence, not automatically approved executables. Reproduction in a disposable offline copy only after selecting verified toolchain/library versions and disabling upload/network. No pio or avr compiler in Web environment; no historical build claimed. Compare only matched capabilities, not the historical full network/sensor image against the tiny mock.
- `legacy/platformio.ini` — `228bede488514dcc1b0032024a0ead8a179ac44eb828ba7c1b402162bf745ae9`
- `legacy/extra_script.py` — `04b32697370397f6918439fc49d9ab22ec2e731028a133bbd435590daf766dcd`
- `legacy/.pio/libdeps/mega/Adafruit BME280 Library_ID166/library.properties` — `171c4be741a114e949d33de180602c437cca9bd51c8cd3a0c7b7d604763240d6` — Adafruit BME280 Library 1.1.0
- `legacy/.pio/libdeps/mega/Adafruit BMP280 Library_ID528/library.properties` — `e05aea36194c9117182e53e6281ba74232ca5f6a3c9b916d998b9402e872a159` — Adafruit BMP280 Library 1.0.6
- `legacy/.pio/libdeps/mega/Adafruit Unified Sensor_ID31/library.properties` — `6ff81ca2bf8b90fb62bd8ccde25c4f7c6552cd8e2da236e487b684be6e4b065d` — Adafruit Unified Sensor 1.0.3
- `legacy/.pio/libdeps/mega/DHT sensor library_ID19/library.properties` — `2852bf82041dc3ee2673c4e62c9743bdaeefd43d1dd93c6e851bb417ca395c00` — DHT sensor library 1.3.8
- `legacy/.pio/libdeps/mega/Embedded Template Library_ID930/library.properties` — `6aa9d157ef8f9dfcf48454a1d8c4971b903c51ab67ba517ad78644635a116985` — Embedded Template Library 15.1.0
- `legacy/.pio/libdeps/mega/UIPEthernet_ID1484/library.properties` — `7cae8bd84185a3f91d1ed8e691c0dbc9fa6895813b93e7fece0149ad3e4557e0` — UIPEthernet 2.0.7
