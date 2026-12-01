# SPDX-License-Identifier: Apache-2.0
"""Replay the exact A2-B reviewed evidence, offline; not a general stack prover."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import zipfile
from avr_resource_report import sections, relocatable_sections, stack_rows, compare

ARCHIVE_SHA = '48e675c1d4e464e63372abcd8f3b2890eb5faa91049ab6df942663ff142f1957'
HEX_SHA = 'cb045ad40e45369c7f71a2b88a8b04e95a14f0a34dccc9df1644424522517332'
SOURCE_PATHS = ('firmware/Makefile', 'firmware/include/stufas/mock.hpp',
                'firmware/include/stufas/protocol.hpp', 'firmware/src/mega_mock.cpp',
                'firmware/src/mock.cpp', 'firmware/src/protocol.cpp',
                'scripts/avr_memory_gate.py', 'scripts/avr_release_symbols.py',
                'scripts/avr_resource_report.py')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def hex_image(data):
    """Strict contiguous zero-based, data/EOF-only Intel HEX for this bench image."""
    image = bytearray()
    ended = False
    for line in data.decode('ascii').splitlines():
        require(not ended and line.startswith(':'), 'invalid HEX framing')
        row = bytes.fromhex(line[1:])
        require(len(row) >= 5 and len(row) == row[0] + 5 and sum(row) % 256 == 0,
                'HEX length/checksum')
        addr, kind = int.from_bytes(row[1:3], 'big'), row[3]
        if kind == 0:
            require(addr == len(image) and row[0] > 0, 'HEX gap/overlap')
            image.extend(row[4:-1])
        elif kind == 1:
            require(addr == 0 and row[0] == 0, 'HEX EOF')
            ended = True
        else:
            raise ValueError('unsupported HEX record for reviewed image')
    require(ended and image, 'HEX missing EOF/data')
    return bytes(image)


def elf_sections(data):
    """Read section headers of this ELF32 little-endian AVR executable/object."""
    require(len(data) >= 52 and data[:7] == b'\x7fELF\x01\x01\x01', 'not ELF32 LE')
    h = struct.unpack_from('<16sHHIIIIIHHHHHH', data)
    require(h[2] == 83 and h[1] in (1, 2) and h[11] == 40 and h[12] > 0,
            'unsupported AVR ELF header')
    off, count, strindex = h[6], h[12], h[13]
    require(strindex < count and off + count * 40 <= len(data), 'ELF section table bounds')
    rows = [struct.unpack_from('<10I', data, off + i * 40) for i in range(count)]
    names = rows[strindex]
    require(names[1] == 3 and names[4] + names[5] <= len(data), 'ELF names bounds')
    table = data[names[4]:names[4] + names[5]]
    result = {}
    for row in rows[1:]:
        start, end = row[0], table.find(b'\0', row[0])
        require(0 <= start < len(table) and end >= start, 'ELF section name bounds')
        name = table[start:end].decode('ascii')
        require(name not in result, 'duplicate ELF section')
        size, offset = row[5], row[4]
        require(row[1] == 8 or offset + size <= len(data), 'ELF section data bounds')
        result[name] = (size, row[3], None if row[1] == 8 else data[offset:offset + size])
    return result


def replay(root, archive):
    require(archive.stat().st_size < 2_000_000, 'archive exceeds reviewed scope')
    raw = archive.read_bytes()
    require(sha(raw) == ARCHIVE_SHA, 'not the exact reviewed A2 archive')
    # No extraction: paths in the report are never used to access arbitrary host files.
    import io
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(z.testzip() is None and len(z.namelist()) == len(set(z.namelist())), 'ZIP integrity')
        r = json.loads(z.read('report.json'))
        require(r['format'] == 'STUFAS-AVR-RESOURCE-1' and r['profile'] == 'mock-serial-v0'
                and r['mcu'] == 'atmega2560' and r['cpu_hz'] == 16000000, 'profile mismatch')
        require(r['git_head_at_collection'] == 'f1192de1fc9030fff7a4be37378413211096b093'
                and r['git_state_at_collection'] == 'dirty', 'collection provenance mismatch')
        require(set(r['source_sha256']) == set(SOURCE_PATHS), 'source inventory mismatch')
        for name in SOURCE_PATHS:
            require(sha((root / name).read_bytes()) == r['source_sha256'][name], 'source mismatch: ' + name)
        require(set(z.namelist()) == set(r['artifact_sha256']) | {'report.json'}, 'artifact inventory mismatch')
        for name, expected in r['artifact_sha256'].items():
            require(sha(z.read(name)) == expected, 'artifact mismatch: ' + name)
        require(len(r['builds']) == 2 and compare(*r['builds']), 'repeat mismatch')
        disassembly = []
        for i, b in enumerate(r['builds'], 1):
            pre = f'build-{i}/'
            for field, name in [('elf_sha256','mock/firmware.elf'), ('hex_sha256','mock/firmware.hex'),
                                ('map_sha256','mock/firmware.map'), ('release_object_sha256','release/protocol.o')]:
                require(sha(z.read(pre+name)) == b[field], 'reported artifact hash mismatch')
            sec = elf_sections(z.read(pre+'mock/firmware.elf'))
            require(sec['.text'][:2] == (3582, 0) and sec['.data'][:2] == (0, 0x800200)
                    and sec['.bss'] == (262, 0x800200, None) and '.noinit' not in sec, 'linked section mismatch')
            require(hex_image(z.read(pre+'mock/firmware.hex')) == sec['.text'][2]
                    and b['hex_sha256'] == HEX_SHA, 'ELF/HEX mismatch')
            s = sections(z.read(pre+'sections.txt').decode())
            require({k:s.get(k,0) for k in b['sections']} == b['sections'], 'size report mismatch')
            for name, rows in b['stack_frames'].items():
                require(stack_rows(z.read(pre+'mock/'+name).decode()) == rows, 'stack report mismatch')
            require(stack_rows(z.read(pre+'release/protocol.su').decode()) == b['release_stack_frames'], 'release stack mismatch')
            rel = elf_sections(z.read(pre+'release/protocol.o'))
            require(all(rel[k][0] == v for k,v in b['release_sections'].items()) and
                    relocatable_sections(z.read(pre+'release-sections.txt').decode()) == b['release_sections'], 'release object mismatch')
            require(sum(v for k,v in b['release_sections'].items() if k.startswith('.text')) == 1128, 'release text mismatch')
            disassembly.append(z.read(pre+'disassembly.txt').decode().splitlines()[2:])
        require(disassembly[0] == disassembly[1], 'disassembly difference beyond filename')
        require(r['h01_reference_match'] is True and r['repeat_build_match'] is True
                and r['stack_peak_measured'] is False and r['hardware_executed'] is False, 'review flags mismatch')
    return {'archive_sha256': ARCHIVE_SHA, 'hex_sha256': HEX_SHA, 'flash_bytes':3582,
            'static_sram_bytes':262, 'release_decoder_text_bytes':1128,
            'reviewed_foreground_decode_bytes':147, 'conservative_timer_allowance_bytes':10,
            'reviewed_decode_with_timer_subtotal_bytes':157,
            'stack_peak_measured':False, 'qualified_global_bound':False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive', required=True, type=Path)
    a = p.parse_args()
    try:
        print(json.dumps(replay(Path(__file__).resolve().parents[1], a.archive), indent=2))
        print('PASS exact reviewed A2-B evidence; no board access or new build')
    except (OSError, ValueError, KeyError, TypeError, struct.error, zipfile.BadZipFile) as exc:
        raise SystemExit('FAIL evidence review: '+str(exc))


if __name__ == '__main__':
    main()
