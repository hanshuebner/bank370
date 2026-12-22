#!/usr/bin/env python3
"""New passwords for all VM users: vm-passwords.py PUNCHED DECK

PUNCHED holds SIXPACK DIRECT and AUTOLOG1's PROFILE EXEC as punched by MAINT. DECK gets both with new
passwords, ready for MAINT's reader. The list goes to system/work/vm-passwords, which is not in git.
The steps are in system/README.md.
"""
import os, re, secrets, sys
from pathlib import Path
LIST = Path(os.environ.get('VM_PASSWORDS') or Path(__file__).resolve().parent / 'work/vm-passwords')
def word():
    """Eight characters that can be read aloud."""
    c = secrets.choice
    return ''.join(c('BDFGHKLMNPRSTVWZ') + c('AEIU') for _ in range(3)) + c('23456789') + c('23456789')

def files(text):
    """Punched files by name; each begins with a :READ card."""
    out, name = {}, None
    for l in text.replace('\r', '').replace('\f', '').split('\n'):
        if m := re.match(r':READ\s+(\S+)\s+(\S+)', l): name = f'{m[1]} {m[2]}'; out[name] = []
        elif name and l.strip(): out[name].append(l.rstrip())
    return out

def put(line, start, old, new):
    """Replace one word and keep the columns behind it."""
    rest = line[start + len(old):]; gap = len(rest) - len(rest.lstrip())
    d = len(new) - len(old)
    if d > 0 and gap <= d:                    # take the blanks from further right
        m = re.search(r'\s{%d,}' % (d + 1), rest); assert m, line
        rest = rest[:m.start()] + rest[m.start() + d:]
    elif d > 0: rest = rest[d:]
    else: rest = ' ' * -d + rest
    out = line[:start] + new + rest; assert len(out) <= 80, out
    return out

def main(punched, deck):
    f = files(Path(punched).read_text('latin-1')); direct, auto = f['SIXPACK DIRECT'], f['PROFILE EXEC']
    pw, old, link = {}, {}, {k: word() for k in ('READ', 'WRITE', 'MULT')}; out, user = [], ''
    for l in direct:
        if m := re.match(r'USER\s+(\S+)\s+(\S+)', l):
            user = m[1]
            if m[2] != 'NOLOG': pw[user], old[user] = word(), m[2]; l = put(l, m.start(2), m[2], pw[user])
        elif m := re.match(r'(\s+MDISK\s+\S+\s+3350\s+\S+\s+\S+\s+\S+\s+[A-Z]+\s+)(\S+)\s+(\S+)\s+(\S+)', l):
            for k in (4, 3, 2):
                # Other users' disks stay open for reading, except those that hold passwords.
                if m[k] == 'ALL' and k == 2 and not (user in ('MAINT', 'AUTOLOG1', 'OPERATOR') and ' 191 ' in l[:16]): continue
                l = put(l, m.start(k), m[k], link[{2: 'READ', 3: 'WRITE', 4: 'MULT'}[k]])
        out.append(l)
    prof = []
    for l in auto:
        if m := re.match(r'(CP AUTOLOG (\S+) )(\S+)', l): l = m[1] + pw[m[2]] + l[m.end():]
        prof.append(l)
    assert len(pw) > 20 and sum('AUTOLOG' in l and not l.startswith('*') and l.split()[-1] != 'OFF' for l in prof) >= 2
    fd = os.open(LIST, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)      # never over an older list
    with open(fd, 'w') as g:
        for u in pw: g.write(f'{u:9}{pw[u]}\n')
        g.write(''.join(f'disk {k:6}{v}\n' for k, v in link.items()))
    with open(os.open(deck, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), 'w') as g:
        g.write('\n'.join([':READ NEWPASS DIRECT A1', *out, ':READ AUTOPROF EXEC A1', *prof]) + '\n')
    print(len(pw), 'users,', len(out), 'directory cards,', len(prof), 'cards for AUTOLOG1')
if __name__ == '__main__':
    if len(sys.argv) != 3: sys.exit(__doc__)
    main(*sys.argv[1:])
