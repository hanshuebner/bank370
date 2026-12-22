#!/usr/bin/env python3
"""VM users for the savings system on the bank's own packs: directory.py PUNCHED DECK

PUNCHED and DECK as for vm-passwords.py. SPAREN is production: 191 programs and accounts on BANK01, 192 postings on BANK02, 193 work space
on WORK01. SPTEST is the test: 191 on TEST01. A CMS disk has at most 246 cylinders; the rest of each pack is still free.
Their passwords go to the end of the list."""
import importlib.util, os, sys
from pathlib import Path
SYS = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('p', SYS / 'vm-passwords.py'); p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
f = p.files(Path(sys.argv[1]).read_text('latin-1')); direct = f['SIXPACK DIRECT']
known = dict(l.split()[-2:] for l in p.LIST.read_text().splitlines()); pw = ' '.join(known[k] for k in ('READ', 'WRITE', 'MULT'))
USERS = {'SPAREN': [('191', 'BANK01'), ('192', 'BANK02'), ('193', 'WORK01')], 'SPTEST': [('191', 'TEST01')]}
at = next(i for i, l in enumerate(direct) if l.startswith('USER SCHALTER')); cards = []; new = []
for u, disks in USERS.items():
    assert not any(l.split()[:2] == ['USER', u] for l in direct), u + ' exists'
    w = known.get(u) or p.word()
    if u not in known: new.append(f'{u} {w}\n')
    cards += [f'USER {u} {w} 2M 16M G', ' IPL CMS', ' CONSOLE 009 3215', ' SPOOL 00C 2540 READ *', ' SPOOL 00D 2540 PUNCH A', ' SPOOL 00E 1403 B', ' LINK MAINT 190 190 RR', ' LINK MAINT 19D 19D RR',
              ' LINK MAINT 19E 19E RR', *(f' MDISK    {a} 3330 001 246 {v} MR {pw}' for a, v in disks), '*']
direct[at:at] = cards
with open(os.open(sys.argv[2], os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), 'w') as g: g.write('\n'.join([':READ NEWPASS DIRECT A1', *direct]) + '\n')
with open(p.LIST, 'a') as g: g.writelines(new)
print('added:', ', '.join(USERS), '-', len(direct), 'directory cards')
