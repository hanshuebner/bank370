#!/usr/bin/env python3
"""A tape without labels as the document reader writes it: tape.py OUT.aws FILE... Every text file becomes one file on the tape, 80 characters a record, 100 records a block."""
import struct, sys
from pathlib import Path
prev, out = 0, bytearray()
def block(data, mark=False):
    global prev
    out.extend(struct.pack('<HHBB', len(data), prev, 0x40 if mark else 0xA0, 0)); out.extend(data); prev = len(data)
for f in sys.argv[2:]:
    r = b''.join(f'{l:80}'.encode('cp037') for l in Path(f).read_text().splitlines())
    for i in range(0, len(r), 8000): block(r[i:i + 8000])
    block(b'', True)
block(b'', True); Path(sys.argv[1]).write_bytes(out)
