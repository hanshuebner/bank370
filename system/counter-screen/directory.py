#!/usr/bin/env python3
"""Give the counter screen a virtual machine of its own: directory.py PUNCHED DECK

PUNCHED and DECK as for vm-passwords.py. User SCHALTER gets the disk that was CMSUSER's empty 195, and AUTOLOG1 starts it.
Its password goes to the end of system/work/vm-passwords."""
import importlib.util, os, sys
from pathlib import Path
SYS = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('p', SYS / 'vm-passwords.py'); p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
f = p.files(Path(sys.argv[1]).read_text('latin-1')); direct, prof = f['SIXPACK DIRECT'], f['PROFILE EXEC']
known = dict(l.split()[-2:] for l in p.LIST.read_text().splitlines()); assert 'SCHALTER' not in known and not any(l.startswith('USER SCHALTER') for l in direct)
u = next(i for i, l in enumerate(direct) if l.startswith('USER CMSUSER')); d = next(i for i in range(u, u + 20) if 'MDISK    195 3350 461 094 VM50-6' in direct[i])
extent = direct.pop(d)[:38]; new = p.word(); pw = [known[k] for k in ('READ', 'WRITE', 'MULT')]
end = next(i for i in range(u, u + 25) if direct[i].startswith('USER COBOL'))
direct[end:end] = [f'USER SCHALTER {new} 1M 2M G', ' IPL CMS PARM AUTOCR', ' CONSOLE 009 3215', ' SPECIAL 0C0 3270', ' SPOOL 00C 2540 READ *', ' SPOOL 00D 2540 PUNCH A', ' SPOOL 00E 1403 A',
                   ' LINK MAINT 190 190 RR', ' LINK MAINT 19D 19D RR', ' LINK MAINT 19E 19E RR', f"{extent.replace('195', '191', 1)}  {pw[0]} {pw[1]} {pw[2]}", '*']
at = next(i for i, l in enumerate(prof) if l.startswith('CP AUTOLOG CMSBATCH')); prof.insert(at, f'CP AUTOLOG SCHALTER {new}')
with open(os.open(sys.argv[2], os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), 'w') as g: g.write('\n'.join([':READ NEWPASS DIRECT A1', *direct, ':READ AUTOPROF EXEC A1', *prof]) + '\n')
with open(p.LIST, 'a') as g: g.write(f'SCHALTER {new}\n')
print('SCHALTER added:', len(direct), 'directory cards,', len(prof), 'for AUTOLOG1')
