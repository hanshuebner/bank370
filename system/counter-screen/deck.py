#!/usr/bin/env python3
"""Card deck for the counter screen: programs and every open account as of the last month-end.
deck.py data gives only the staff numbers and the two files of accounts, for the change of the month."""
import collections, datetime as dt, os, secrets, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent.parent / 'tools'), str(HERE.parent / 'demo')]
from books import *
from deck_text import text, punch, KIND
acc, cust, gone = accounts(), customers(), closed()
last = months()[-1]; bal = {x['account']: int(x['closing_pf']) for x in read(last)}
off = {o['office']: o['name'] for o in read(BANK / 'offices.csv')}
VISITOR = '9999197300G'                         # guests of the page; public on purpose, see system/terminal.html
def codes():
    """Staff number and secret number of everybody who works here. The list is not in git; new people are added."""
    f = HERE.parent / 'work/counter-codes'; old = f.read_text().splitlines() if f.exists() else []
    seen = {l[:4] for l in old}; staff = read(ROOT / 'sim/people/staff.csv') + read(ROOT / 'sim/people/changes.csv')
    for x in staff:
        if x['no'] and f"{int(x['no']):04d}" not in seen: seen.add(f"{int(x['no']):04d}"); old.append(f"{int(x['no']):04d}{secrets.randbelow(900000) + 100000} {x['name']}")
    with open(os.open(f, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), 'w') as g: g.write('\n'.join(sorted(old)) + '\n')
    return sorted(old)
def today_groups():
    """Group of every member of staff who works here today; it decides what the menu offers. See papers/1973-11-16-rights.md."""
    day = clock()['date']; people = ROOT / 'sim/people'
    by_dept = {'Management': 'V', 'Lending': 'D', 'Operations': 'O', 'Accounting': 'R', 'Internal Audit': 'I', 'Personnel and Buildings': 'P'}
    by_role = {'Teller': 'K', 'Adviser': 'B', 'Office manager': 'L'}
    g = {int(x['no']): 'S' if x['role'] == 'Secretary' else by_role.get(x['role']) or by_dept.get(x['department'], 'L') for x in read(people / 'staff.csv')}
    for x in read(people / 'assignments.csv'):
        if x['from'] <= day: g[int(x['no'])] = x['group']
    for x in read(people / 'changes.csv'):
        if x['change'] == 'leaves' and x['date'] <= day: g.pop(int(x['no']), None)
    return g
# number, file on the machine (0 = none), name, groups
RIGHTS = [(1, 0, 'KONTOAUSKUNFT', 'VLBKDAORIG'), (2, 4, 'BESTAENDE NACH GESCHAEFTSSTELLEN', 'VLRI'), (3, 5, 'BESTAENDE NACH KONTOARTEN', 'VRI'),
          (4, 6, 'UEBERZIEHUNGEN AB 50.000 DM', 'VDI'), (5, 7, 'BERECHTIGUNGEN', 'VIE'), (6, 8, 'AUSKUNFTSPROTOKOLL DIESES MONATS', 'I')]
GROUPS = [('V', 'VORSTAND'), ('L', 'GESCHAEFTSSTELLENLEITER'), ('B', 'BERATER'), ('K', 'KASSE'), ('D', 'KREDITABTEILUNG'), ('A', 'AUSLANDSABTEILUNG'), ('O', 'BETRIEB'),
          ('R', 'RECHNUNGSWESEN'), ('I', 'REVISION'), ('P', 'PERSONAL UND HAUS'), ('S', 'SEKRETARIAT'), ('E', 'EDV'), ('G', 'BESUCHER')]
def rights():
    n = collections.Counter(today_groups().values()); n['G'] = 0
    out = ['NR D FUNKTION                                 GRUPPEN'] + [f'{a:02d} {b} {c:40} {d}' for a, b, c, d in RIGHTS] + ['']
    return out + [f"     {g} = {name:26}{str(n[g]) + ' MITARBEITER' if g != 'G' else 'EINE NUMMER FUER ALLE'}" for g, name in GROUPS]
rows = []
for x in read(BANK / 'new-numbers.csv'):
    k = x['account']
    if k in gone or k not in bal: continue
    a = acc[k]
    rows.append(x['new_number'] + text(cust[a['customer']]['name'], 23) + a['customer'][:6].ljust(6) + text(KIND[a['product']], 11)
                + text(off[a['office']], 14) + text(x['old_number'], 7) + punch(bal[k]))
rows.sort()
half = len(rows) // 2; y, m = map(int, last.stem.split('-'))
end = (dt.date(y + m // 12, m % 12 + 1, 1) - dt.timedelta(1)).strftime('%d.%m.%Y')
head = f"{'0' * 8}{end}{half + 1:06d}{len(rows) - half:06d}{rows[half - 1][:8]}".ljust(80)
if sys.argv[1:] != ['data']:
    for name, f in (('BILD ASSEMBLE', 'bild.assemble'), ('SCHALTER COBOL', 'schalter.cobol'), ('PROFILE EXEC', 'profile.exec'), ('BERICHT COBOL', 'bericht.cobol'), ('BERICHT EXEC', 'bericht.exec')):
        print(f':READ {name} A1'); print((HERE / f).read_text(), end='')
print(':READ PERSONAL DATEN A1'); g = today_groups(); print('\n'.join([l[:10] + g[int(l[:4])] for l in codes() if int(l[:4]) in g] + [VISITOR]))
print(':READ RECHTE DATEN A1'); print('\n'.join(l.ljust(80) for l in rights()))
print(':READ KONTEN1 DATEN A1'); print(head); print('\n'.join(rows[:half]))
print(':READ KONTEN2 DATEN A1'); print('\n'.join(rows[half:]))
print(len(rows), 'accounts as of', end, file=sys.stderr)
