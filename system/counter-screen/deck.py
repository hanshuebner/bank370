#!/usr/bin/env python3
"""Card deck for the counter screen: programs and every open account as of the last month-end.
deck.py data gives only the staff numbers and the two files of accounts, for the change of the month.
deck.py admin [data] is the deck for the user VERWALT, the entry for administration: no accounts, and only the people who may use it."""
import collections, datetime as dt, os, secrets, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent.parent / 'tools'), str(HERE.parent / 'demo')]
from books import *
from deck_text import text, punch, KIND
from staff import roster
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
# number, file on the machine (0 = account inquiry), name, groups. First the counter (dial schalter), then administration (dial verwalt)
RIGHTS = [(1, 0, 'PRIVATKUNDEN      KONTOAUSKUNFT', 'VLBKDORIG'), (2, 0, 'GESCHAEFTSKUNDEN  KONTOAUSKUNFT', 'VLBKDAORIG'), (3, 9, 'GESCHAEFTSKUNDEN  NACH BRANCHEN', 'VLDRI'),
          (4, 6, 'GESCHAEFTSKUNDEN  UEBERZIEHUNGEN 50.000+', 'VDI'), (5, 4, 'BANK              NACH GESCHAEFTSSTELLEN', 'VLRI'), (6, 5, 'BANK              NACH KONTOARTEN', 'VRI')]
ADMIN = [(1, 4, 'BERECHTIGUNGEN', 'VIE'), (2, 11, 'AUSKUNFTSPROTOKOLL DIESES MONATS', 'I'), (3, 8, 'PROTOKOLL DER VERWALTUNG', 'I')]
GROUPS = [('V', 'VORSTAND'), ('L', 'GESCHAEFTSSTELLENLEITER'), ('B', 'BERATER'), ('K', 'KASSE'), ('D', 'KREDITABTEILUNG'), ('A', 'AUSLANDSABTEILUNG'), ('O', 'BETRIEB'),
          ('R', 'RECHNUNGSWESEN'), ('I', 'REVISION'), ('P', 'PERSONAL UND HAUS'), ('S', 'SEKRETARIAT'), ('E', 'EDV'), ('G', 'BESUCHER')]
def functions(table): return ['NR DD FUNKTION                                GRUPPEN'] + [f'{a:02d} {b:02d} {c:40} {d}' for a, b, c, d in table]
def rights():
    n = collections.Counter(today_groups().values()); n['G'] = 0
    out = ['BEREICH UND FUNKTION                                GRUPPEN']
    for name, table in (('SCHALTER', RIGHTS), ('VERWALTUNG', ADMIN)): out += [name] + [f'  {a:2d} {c:46} {d}' for a, b, c, d in table] + ['']
    return out + [f"     {g} = {name:26}{str(n[g]) + ' MITARBEITER' if g != 'G' else 'EINE NUMMER FUER ALLE'}" for g, name in GROUPS]
# the trades in groups; the letter stands behind the kind of account, a blank there is a private customer
TRADES = [(g, t) for g, l in (('NAHRUNG, GASTST', 'Bäckerei Metzgerei Gasthof'), ('HANDEL', 'Drogerie Textilhaus Schuhhaus Landhandel Gärtnerei'), ('KFZ UND VERKEHR', 'Autohaus Spedition'),
          ('HANDWERK', 'Baugeschäft Dachdeckerei Malerbetrieb Sanitär Elektro Tischlerei Schlosserei'), ('INDUSTRIE', 'Holzwerk Druckerei Maschinenbau')) for t in l.split()]
CODE = {t: chr(65 + i) for i, (g, t) in enumerate(TRADES)}
def trade_code(c):
    if c['kind'] != 'F': return ' '
    return CODE[next((t for g, t in TRADES if text(t, 20).strip() in text(c['name'], 60)), 'Elektro')]
def cards(name, lines): print(f':READ {name} DATEN A1'); print('\n'.join(l.ljust(80) for l in lines))
def programs(*names):
    for f in names: print(':READ', f.replace('.', ' ').upper(), 'A1'); print((HERE / f).read_text(), end='')
ONLY = sys.argv[-1:] == ['data']
if sys.argv[1:2] == ['admin']:
    g = today_groups(); may = set(''.join(d for *_, d in ADMIN)); y, m, _ = clock()['date'].split('-')
    if not ONLY: programs('bild.assemble', 'schalter.cobol', 'profile.exec')
    cards('PERSONAL', [l[:10] + g[int(l[:4])] for l in codes() if g.get(int(l[:4])) in may]); cards('RECHTE', functions(ADMIN)); cards('STELLEN', rights())
    cards('KONTEN1', ['0' * 8 + f'{m}.{y}'.ljust(10) + '000001000000' + '0' * 8 + 'VERWALTUNG'.ljust(20)]); sys.exit()
rows = []
for x in read(BANK / 'new-numbers.csv'):
    k = x['account']
    if k in gone or k not in bal: continue
    a = acc[k]
    rows.append(x['new_number'] + text(cust[a['customer']]['name'], 23) + a['customer'][:6].ljust(6) + text(KIND[a['product']], 10) + trade_code(cust[a['customer']])
                + text(off[a['office']], 14) + text(x['old_number'], 7) + punch(bal[k]))
rows.sort()
half = len(rows) // 2; y, m = map(int, last.stem.split('-'))
end = (dt.date(y + m // 12, m % 12 + 1, 1) - dt.timedelta(1)).strftime('%d.%m.%Y')
head = f"{'0' * 8}{end}{half + 1:06d}{len(rows) - half:06d}{rows[half - 1][:8]}AUSWAHL".ljust(80)
if not ONLY: programs('bild.assemble', 'schalter.cobol', 'profile.exec', 'bericht.cobol', 'bericht.exec')
print(':READ PERSONAL DATEN A1'); g = today_groups(); print('\n'.join([l[:10] + g[int(l[:4])] for l in codes() if int(l[:4]) in g] + [no + code + group for no, group, code in roster().values()] + [VISITOR]))     # 8001 and up: imitated staff (staff.py)
cards('RECHTE', functions(RIGHTS)); cards('ZWEIGE', [CODE[t] + text(t, 14) + text(g, 15) for g, t in TRADES])
print(':READ KONTEN1 DATEN A1'); print(head); print('\n'.join(rows[:half]))
print(':READ KONTEN2 DATEN A1'); print('\n'.join(rows[half:]))
print(len(rows), 'accounts as of', end, file=sys.stderr)
