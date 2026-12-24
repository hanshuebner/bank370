#!/usr/bin/env python3
"""What the new rate and the year's interest must give for every savings account, reckoned here and not by the COBOL programs: for the trial under OS/360 (decision 84).
mvs_expect.py ACCOUNTS rate TTMM NEW OLD OUT.aws       a new rate (hundredths of a percent) from that day
mvs_expect.py ACCOUNTS interest RATE OUT.aws           the year's interest, new year at RATE
ACCOUNTS: 80-character records in EBCDIC (hetget -n -u TAPE FILE 1 FB 80 8000). OUT.aws is a tape without labels, blocks of 8,000, for job svgl; the total is printed."""
import sys
def num(b): s = b.decode('cp037'); c = '{ABCDEFGHI'.find(s[-1]); d = '}JKLMNOPQR'.find(s[-1]); return int(s) if s[-1].isdigit() else int(s[:-1] + str(c)) if c >= 0 else -int(s[:-1] + str(d))
def zon(v, n): s = f'{abs(v):0{n}d}'; assert len(s) == n; return (s[:-1] + ('{ABCDEFGHI' if v >= 0 else '}JKLMNOPQR')[int(s[-1])]).encode('cp037')
SALDO, ABTAG, ZAHL, FAELLIG, STATUS = slice(16, 27), slice(42, 45), slice(45, 60), slice(69, 72), 72
data = open(sys.argv[1], 'rb').read(); assert len(data) % 80 == 0; out = []; paid = total = 0
for i in range(0, len(data), 80):
    r = bytearray(data[i:i + 80]); saldo, zahl = num(r[SALDO]), num(r[ZAHL])
    if sys.argv[2] == 'rate': t, new, old = sys.argv[3], int(sys.argv[4]), int(sys.argv[5]); r[ZAHL] = zon(zahl + saldo * (new - old) * (361 - int(t[:2]) - (int(t[2:]) - 1) * 30), 15)
    else:
        if r[STATUS:STATUS + 1].decode('cp037') == 'G': continue
        z = max(0, (2 * zahl + 3600000) // 7200000) if zahl >= 0 else 0; saldo += z; paid += z
        r[SALDO] = zon(saldo, 11); r[ZAHL] = zon(saldo * int(sys.argv[3]) * 360, 15); r[ABTAG] = zon(max(num(r[ABTAG]), -360) - 360, 3); r[FAELLIG] = zon(max(num(r[FAELLIG]), -360) - 360, 3)
    out.append(bytes(r)); total += saldo
raw = b''.join(out); blocks = [raw[i:i + 8000] for i in range(0, len(raw), 8000)]; last = 0
with open(sys.argv[-1], 'wb') as f:
    for b in blocks: f.write(len(b).to_bytes(2, 'little') + last.to_bytes(2, 'little') + b'\xa0\x00' + b); last = len(b)
    for _ in range(2): f.write((0).to_bytes(2, 'little') + last.to_bytes(2, 'little') + b'\x40\x00'); last = 0
print(f'{len(out)} accounts, interest {paid / 100:.2f}, new total {total / 100:.2f}')
