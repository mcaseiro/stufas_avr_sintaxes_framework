# SPDX-License-Identifier: Apache-2.0
"""Repeatable, offline bench build evidence. Never opens a device or runs legacy code."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import zipfile


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sections(text):
    result = {}
    for line in text.splitlines():
        cells = line.split()
        if len(cells) == 3 and cells[0].startswith('.') and cells[1].isdigit() and cells[2].isdigit():
            if cells[0] in result:
                raise ValueError('duplicate ELF section: ' + cells[0])
            result[cells[0]] = int(cells[1])
    if not {'.text', '.data', '.bss'} <= result.keys() or not result['.text']:
        raise ValueError('incomplete linked ELF section report')
    return result


def relocatable_sections(text):
    result = {}
    for line in text.splitlines():
        cells = line.split()
        if len(cells) == 3 and cells[0].startswith('.') and cells[1].isdigit() and cells[2].isdigit():
            if cells[0] in result: raise ValueError('duplicate release section')
            result[cells[0]] = int(cells[1])
    if not any(k.startswith('.text') and v for k,v in result.items()):
        raise ValueError('missing release text section')
    return {k:v for k,v in result.items() if k.startswith(('.text','.data','.bss','.noinit','.rodata','.progmem'))}

def stack_rows(text):
    result = []
    for line in text.splitlines():
        if not line.strip():
            continue
        fields = line.split('\t')
        if len(fields) != 3 or not fields[0] or not fields[1].isdigit() or fields[2] not in ('static', 'dynamic', 'dynamic,bounded'):
            raise ValueError('unsupported stack usage row: ' + line)
        result.append({'location_function': fields[0], 'bytes': int(fields[1]), 'classification': fields[2]})
    if not result:
        raise ValueError('empty stack usage report')
    return result


def compare(first, second):
    for key in ('hex_sha256', 'flash_bytes', 'static_sram_bytes', 'sections', 'stack_frames', 'release_sections', 'release_stack_frames'):
        if first[key] != second[key]:
            raise ValueError('repeat build mismatch: ' + key)
    return True


def invoke(args, cwd, output):
    start = time.monotonic()
    proc = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False, env={**os.environ, 'LC_ALL': 'C'})
    output.write_bytes(proc.stdout)
    if proc.returncode:
        raise RuntimeError(f'command failed ({proc.returncode}): {args[0]}; see {output}')
    return round(time.monotonic() - start, 6)


def capture(root, run):
    firmware = root / 'firmware'
    sources = [firmware / 'Makefile', *sorted((firmware / 'src').glob('*.cpp')), *sorted((firmware / 'include').rglob('*.hpp')), root / 'scripts/avr_memory_gate.py', root / 'scripts/avr_release_symbols.py', root / 'scripts/avr_resource_report.py']
    source_hashes = {str(p.relative_to(root)): digest(p) for p in sources}
    report = {'format': 'STUFAS-AVR-RESOURCE-1', 'profile': 'mock-serial-v0', 'mcu': 'atmega2560', 'cpu_hz': 16000000, 'git_head_at_collection': subprocess.check_output(['git','rev-parse','HEAD'], cwd=root, text=True).strip(), 'git_state_at_collection': 'dirty' if subprocess.check_output(['git','status','--porcelain'], cwd=root) else 'clean', 'source_sha256': source_hashes, 'stack_peak_measured': False, 'hardware_executed': False, 'builds': []}
    for tool in ('avr-g++', 'avr-size', 'avr-nm', 'avr-objdump', 'avr-objcopy', 'avr-ar', 'avrdude', 'make'):
        if not shutil.which(tool):
            raise RuntimeError('missing tool: ' + tool)
        # avrdude 7.1 has no --version; package versions below are authoritative on Debian.
        if tool != 'avrdude':
            invoke([tool,'--version'], root, run / (tool + '.version.txt'))
    if shutil.which('dpkg-query'):
        invoke(['dpkg-query','-W','gcc-avr','avr-libc','binutils-avr','avrdude'], root, run / 'packages.txt')
    for i in (1,2):
        build = run / f'build-{i}'
        build.mkdir()
        elapsed = invoke(['make','-C',str(firmware),f'OUT={build}', 'AVR_CXX=avr-g++','AVR_AR=avr-ar','AVR_OBJCOPY=avr-objcopy','AVR_SIZE=avr-size','AVR_NM=avr-nm','mock','release-core'], root, build / 'build.log')
        mock = build / 'mock'
        release = build / 'release'
        elf = mock / 'firmware.elf'
        invoke(['avr-size','-A',str(elf)], root, build / 'sections.txt')
        invoke(['avr-nm','-S','--size-sort','-C',str(elf)], root, build / 'symbols.txt')
        invoke(['avr-objdump','-h','-d','-C',str(elf)], root, build / 'disassembly.txt')
        invoke(['avr-size','-A',str(release / 'protocol.o')], root, build / 'release-sections.txt')
        invoke(['avr-nm','-S','-C',str(release / 'protocol.o')], root, build / 'release-symbols.txt')
        sec = sections((build / 'sections.txt').read_text())
        flash = sec['.text'] + sec['.data']
        static = sec['.data'] + sec['.bss'] + sec.get('.noinit',0)
        if flash > 65536 or static > 2048:
            raise ValueError('provisional static bench budget exceeded')
        frames = {name: stack_rows((mock / name).read_text()) for name in ('mega_mock.su','mock.su','protocol.su')}
        release_frames = stack_rows((release / 'protocol.su').read_text())
        if any(row['classification'] != 'static' for group in [*frames.values(),release_frames] for row in group):
            raise ValueError('nonstatic frame needs explicit review')
        report['builds'].append({'elapsed_s': elapsed, 'sections': {k:sec.get(k,0) for k in ('.text','.data','.bss','.noinit')}, 'flash_bytes':flash, 'static_sram_bytes':static, 'hex_sha256':digest(mock / 'firmware.hex'), 'elf_sha256':digest(elf), 'map_sha256':digest(mock / 'firmware.map'), 'release_object_sha256':digest(release / 'protocol.o'), 'release_sections':relocatable_sections((build/'release-sections.txt').read_text()), 'stack_frames':frames, 'release_stack_frames':release_frames, 'max_reported_mock_frame_bytes':max(row['bytes'] for group in frames.values() for row in group)})
    if any(digest(root / name) != value for name,value in source_hashes.items()):
        raise ValueError('build inputs changed during capture')
    report['repeat_build_match'] = compare(*report['builds'])
    report['h01_reference'] = {'hex_sha256':'cb045ad40e45369c7f71a2b88a8b04e95a14f0a34dccc9df1644424522517332','flash_bytes':3582,'static_sram_bytes':262}
    report['h01_reference_match'] = all(report['builds'][0][k] == v for k,v in report['h01_reference'].items())
    report['limitations'] = ['No physical serial or upload performed.', 'No worst-case stack bound or watermark; frames are compiler estimates, not a peak.', 'Only the accepted bench profile and release decoder object; no production image.', 'Matching two local builds is not independent cross-host reproducibility.']
    report['artifact_sha256'] = {str(p.relative_to(run)):digest(p) for p in sorted(run.rglob('*')) if p.is_file()}
    (run / 'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    return report


def main():
    root = Path(__file__).resolve().parents[1]
    parent = root / 'runtime' / 'avr-resource'
    parent.mkdir(parents=True,exist_ok=True)
    run = Path(tempfile.mkdtemp(prefix='A2-',dir=parent))
    started = time.monotonic()
    try:
        report = capture(root,run)
        archive = run.with_suffix('.zip')
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
            for p in sorted(run.rglob('*')):
                if p.is_file(): z.write(p,p.relative_to(run))
        with zipfile.ZipFile(archive) as z:
            if z.testzip() is not None: raise ValueError('evidence ZIP CRC failure')
        print('PASS repeat build HEX, static sections and per-function stack evidence')
        print('Flash:',report['builds'][0]['flash_bytes'],'Static SRAM:',report['builds'][0]['static_sram_bytes'],'Max reported frame:',report['builds'][0]['max_reported_mock_frame_bytes'])
        print('H01 reference match:', report['h01_reference_match'], '(review differences before acceptance)')
        print('Stack/ISR peak NOT measured; no board access')
        print('Evidence:',archive,digest(archive))
    except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as exc:
        (run / 'failure.json').write_text(json.dumps({'error':str(exc),'elapsed_s':round(time.monotonic()-started,6),'hardware_executed':False},indent=2)+'\n')
        raise SystemExit(f'FAIL resource collection: {exc}; retained evidence: {run}')


if __name__ == '__main__':
    main()
