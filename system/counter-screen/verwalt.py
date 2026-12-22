#!/usr/bin/env python3
"""The VM user VERWALT, the entry for administration: verwalt.py PUNCHED DECK

PUNCHED and DECK as for vm-passwords.py. Its disk is on BANK02 behind SPAREN's; it reads the record on SCHALTER's disk, and AUTOLOG1 starts it."""
import importlib.util, os, sys
from pathlib import Path
SYS = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('p', SYS / 'vm-passwords.py'); p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
f = p.files(Path(sys.argv[1]).read_text('latin-1')); direct, prof = f['SIXPACK DIRECT'], f['PROFILE EXEC']
known = dict(l.split()[-2:] for l in p.LIST.read_text().splitlines()); pw = ' '.join(known[k] for k in ('READ', 'WRITE', 'MULT'))
assert 'VERWALT' not in known and not any(l.startswith('USER VERWALT') for l in direct); new = p.word()
at = next(i for i, l in enumerate(direct) if l.startswith('USER SCHALTER'))
direct[at:at] = [f'USER VERWALT {new} 2M 2M G', ' IPL CMS PARM AUTOCR', ' CONSOLE 009 3215', ' SPECIAL 0C0 3270', ' SPOOL 00C 2540 READ *', ' SPOOL 00D 2540 PUNCH A', ' SPOOL 00E 1403 A', ' LINK MAINT 190 190 RR',
                 ' LINK MAINT 19D 19D RR', ' LINK MAINT 19E 19E RR', ' LINK SCHALTER 191 192 RR', f' MDISK    191 3330 247 100 BANK02 MR {pw}', '*']
at = next(i for i, l in enumerate(prof) if l.startswith('CP AUTOLOG SCHALTER')); prof.insert(at + 1, f'CP AUTOLOG VERWALT {new}')
with open(os.open(sys.argv[2], os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), 'w') as g: g.write('\n'.join([':READ NEWPASS DIRECT A1', *direct, ':READ AUTOPROF EXEC A1', *prof]) + '\n')
with open(p.LIST, 'a') as g: g.write(f'VERWALT {new}\n')
print('VERWALT added:', len(direct), 'directory cards,', len(prof), 'for AUTOLOG1')
