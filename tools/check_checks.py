#!/usr/bin/env python3
"""How the checks went into the evening run: check_checks.py EVENINGS-DIR ... (directories with w*/auftragN, plan, w1/dauer). Eurochecks (kind 11) must carry J up to 300 DM and
not above; checks for account only (12) and cash checks (13) must not, except on an account that is closed that evening (card S)."""
import collections, sys
from pathlib import Path
GUARANTEE, C = 30000, collections.Counter(); PF = collections.Counter(); odd = []
for d in sys.argv[1:]:
    for w in sorted(Path(d).glob('w*')):
        for f in sorted(w.glob('auftrag*')):
            i = f.name[7:]; closing = {l[:8] for l in open(w / f'aender{i}') if l[8] == 'S'}
            for l in open(f):
                a, s, h, pf, must = int(l[8:10]), l[10:18].strip(), l[18:26].strip(), int(l[26:37]), l[37] == 'J'
                if a in (11, 12, 13, 20) or (a == 5 and s): k = a, 'up to 300' if pf <= GUARANTEE else 'above 300', 'must' if must else 'cover', 'closing' if s in closing else ''; C[k] += 1; PF[k] += pf
                if s not in closing and (a == 11 and must != (pf <= GUARANTEE) or a in (12, 13) and must): odd.append((str(f), l.strip()))
for k in sorted(C): print({11: 'eurocheck', 12: 'account only', 13: 'cash check', 20: 'returned', 5: 'handed in'}[k[0]], *k[1:], C[k], f'{PF[k] / 100:,.2f} DM')
print('not as the rule says:', len(odd), odd[:3]); sys.exit(bool(odd))
