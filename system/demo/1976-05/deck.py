#!/usr/bin/env python3
"""Card deck of the demonstration of 1 May 1976: two reports for CMSUSER: what was not paid in April, and how the counters will post from June. Usage: deck.py [LOADTEST] > DECK; LOADTEST is the summary of the load program, if it has run.
No customer is named."""
import collections, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools'))
from books import *
z = lambda v: f'{v:,}'.replace(',', '.'); u = read(BANK / 'unpaid.csv')[-1]; g = lambda k: int(u[k]); dm = lambda v: f'{v / 100:,.2f}'.translate(str.maketrans(',.', '.,'))
out = [':READ SPERREN BERICHT A1', 'NICHT BEZAHLT IM APRIL 1976', '', f"{'WARUM':44}{'ANZAHL':>10}", '-' * 54]
out += [f'{t:44}{z(g(k)):>10}' for t, k in (('KEINE DECKUNG AM ABEND', 'no_cover'), ('KONTO GESPERRT (PFAENDUNG, KONKURS)', 'blocked'), ('EMPFAENGER GESPERRT', 'receiver_blocked'), ('SCHECK VOM KUNDEN GESPERRT', 'stopped_checks'))]
out += ['-' * 54, f"{'AM NAECHSTEN MORGEN DOCH BEZAHLT':44}{z(g('paid_after_decision')):>10}", f"{'SCHECKS ZURUECKGEGEBEN':44}{z(g('returned_checks')):>10}", f"{'GEBUEHR DAFUER, 5 DM JE STUECK':44}{z(g('fees')):>10}", f"{'GEBUEHREN IN DM':44}{dm(g('fees_pf')):>10}"]
out += [':READ KASSE BERICHT A1'] + ([l[:79] for l in Path(sys.argv[1]).read_text().upper().splitlines()] if len(sys.argv) > 1 else ['NOCH KEIN ERGEBNIS'])
print('\n'.join(out))
