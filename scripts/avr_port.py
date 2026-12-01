# SPDX-License-Identifier: Apache-2.0
"""USB serial selection and approved mock upload; discovery never opens a port."""
import argparse
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

USB_TTY = re.compile(r'/dev/tty(?:USB|ACM)[0-9]+\Z')


def device_path(path):
    """Resolve a USB serial node; never accept an arbitrary character device."""
    resolved = Path(path).resolve(strict=True)
    if not USB_TTY.fullmatch(str(resolved)) or not stat.S_ISCHR(resolved.stat().st_mode):
        raise ValueError(f'Not a USB serial character device: {path}')
    return resolved


def discover():
    """Prefer by-id, then by-path, then numbered nodes; deduplicate aliases."""
    candidates = []
    seen = set()
    for pattern in ('serial/by-id/*', 'serial/by-path/*', 'ttyUSB*', 'ttyACM*'):
        for path in sorted(Path('/dev').glob(pattern)):
            try:
                resolved = device_path(path)
            except (OSError, ValueError, RuntimeError):
                continue
            if resolved not in seen:
                seen.add(resolved)
                candidates.append((str(path), str(resolved)))
    return candidates


def select_port(explicit='', *, input_fn=input, output=print):
    if explicit:
        selected = explicit
        expected = device_path(selected)
    else:
        choices = discover()
        if not choices:
            raise ValueError('No USB serial device detected. Connect the isolated board and retry.')
        output('Select the isolated ATmega2560 USB serial port (no automatic selection):')
        for i, (path, resolved) in enumerate(choices, 1):
            output(f'  {i}: {path} -> {resolved}')
        output('  q: cancel')
        while True:
            answer = input_fn('Port number: ').strip()
            if answer.lower() == 'q':
                raise ValueError('Port selection cancelled')
            if answer.isascii() and answer.isdecimal() and len(answer) <= 6 and 1 <= int(answer) <= len(choices):
                selected, resolved = choices[int(answer)-1]
                expected = Path(resolved)
                break
            output('Invalid selection; enter a listed number or q.')
    if device_path(selected) != expected:
        raise ValueError('USB device changed during selection; select again.')
    if not os.access(selected, os.R_OK | os.W_OK):
        raise PermissionError(f'No read/write access to {selected}; check dialout membership and re-login.')
    output(f'Selected: {selected} -> {expected}')
    return selected


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--port', default='')
    p.add_argument('--list', action='store_true')
    p.add_argument('--upload', action='store_true')
    p.add_argument('--approve', default='NO', choices=['YES','NO'])
    p.add_argument('--avrdude', default='avrdude')
    p.add_argument('--programmer', default='wiring')
    p.add_argument('--baud', type=int, default=115200)
    p.add_argument('--hex-file', type=Path)
    a = p.parse_args()
    try:
        if a.list:
            choices = discover()
            for path, resolved in choices:
                print(f'{path} -> {resolved}')
            if not choices:
                raise ValueError('No USB serial device detected')
            return
        if not a.upload or a.approve != 'YES' or not a.hex_file or not a.hex_file.is_file():
            raise ValueError('Approved mock upload and existing HEX required')
        if not a.port and not sys.stdin.isatty():
            raise ValueError('Interactive terminal required; otherwise supply PORT explicitly')
        port = select_port(a.port)
        subprocess.run([a.avrdude, '-p', 'm2560', '-c', a.programmer, '-P', port,
                        '-b', str(a.baud), '-D', '-U', f'flash:w:{a.hex_file}:i'], check=True)
    except (OSError, ValueError, RuntimeError, EOFError, KeyboardInterrupt, subprocess.CalledProcessError) as exc:
        p.exit(1, f'FAIL USB serial: {exc}\n')


if __name__ == '__main__':
    main()
