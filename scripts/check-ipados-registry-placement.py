#!/usr/bin/env python3
"""Check arm64e registry placement and preserve the exact embedded payload bytes."""
from pathlib import Path
import re
import struct
import subprocess
import tempfile

device = Path(__file__).resolve().parents[1]
header = (device / 'package/ShengSensorsRegistryData.h').read_text()
payloads = []
for name in ('kShengSensorRegBlob', 'kShengSensorRegPaths'):
    match = re.search(name + r'\[(\d+)\][^=]*=\s*\{(.*?)\};', header, re.S)
    assert match, name
    data = bytes(int(x, 16) for x in re.findall(r'0x([0-9a-fA-F]{2})', match[2]))
    assert len(data) == int(match[1]), name
    payloads.append(data)
resource = subprocess.check_output(['xcrun', 'clang', '-print-resource-dir'], text=True).strip()
with tempfile.TemporaryDirectory(prefix='ipados-registry-placement-') as directory:
    work = Path(directory)
    probe = work / 'probe.c'
    probe.write_text('#include "ShengSensorsRegistryData.h"\nconst void *registry_probe(void) { return kShengSensorRegFiles; }\n')
    for triple in ('arm64e-apple-ios27.0', 'arm64e-apple-macos27.0'):
        obj = work / (triple + '.o')
        sdk = 'iphoneos' if '-ios' in triple else 'macosx'
        sysroot = subprocess.check_output(['xcrun', '--sdk', sdk, '--show-sdk-path'], text=True).strip()
        subprocess.run(['xcrun', 'clang', '-target', triple, '-ffreestanding', '-nostdinc',
                        '-isysroot', sysroot,
                        '-isystem', resource + '/include', '-I', str(device / 'package'),
                        '-Os', '-Wall', '-Wextra', '-Werror', '-c', str(probe), '-o', str(obj)], check=True)
        raw = obj.read_bytes()
        assert struct.unpack_from('<I', raw)[0] == 0xfeedfacf
        count, = struct.unpack_from('<I', raw, 16)
        at, sections = 32, {}
        for _ in range(count):
            command, size = struct.unpack_from('<II', raw, at)
            if command == 0x19:
                nsects, = struct.unpack_from('<I', raw, at + 64)
                for i in range(nsects):
                    sec = at + 72 + 80 * i
                    name = raw[sec:sec + 16].rstrip(b'\0').decode()
                    seg = raw[sec + 16:sec + 32].rstrip(b'\0').decode()
                    length, offset = struct.unpack_from('<QI', raw, sec + 40)
                    sections[seg, name] = raw[offset:offset + length]
            at += size
        firmware = sections['__DATA', '__firmware']
        for payload in payloads:
            assert firmware.find(payload) >= 0, (triple, len(payload))
            assert not any(payload in data for (seg, _), data in sections.items() if seg in ('__TEXT', '__DATA_CONST'))
        print(triple, 'verified registry bytes in __DATA,__firmware:', sum(map(len, payloads)))
print('Sensor registry placement and byte preservation passed')
