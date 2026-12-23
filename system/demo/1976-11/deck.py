#!/usr/bin/env python3
"""Card deck of the demonstration of 1 November 1976 for CMSUSER: the balance sheet of the last evening of October, and the posting program itself on a copy with one wrong voucher.
Usage: deck.py LISTING DIR > DECK (listing of job hwoche, DIR of hauptbuch/vouchers.py evenings). The wrong voucher is invented."""
import re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / 'system/hauptbuch'))
from vouchers import CHART, ledger, zoned
pages, day = {}, None
for l in open(sys.argv[1], encoding='latin-1'):
    m = re.search(r'HAUPTBUCH   ABEND VOM +(\d{6})', l)
    if m: day = m[1]; pages[day] = {}
    m = re.match(r' (\d{3}) .{30} +(?:[\d.,]+-? +){3}([\d.]+,\d\d)(-?) *$', l.rstrip('\n'))
    if m and day: pages[day][m[1]] = int(re.sub(r'\D', '', m[2])) * (-1 if m[3] else 1)
last, prev = max(pages), '760930'; a, b = ledger('1976-09'), pages[last]      # October was posted as one day
dm = lambda v: f'{abs(v) / 100:,.2f}'.translate(str.maketrans(',.', '.,')) + ('-' if v < 0 else ' ')
out = [':READ BILANZ BERICHT A1', f'EBERSBRUECKER BANK AG   HAUPTBUCH   ABEND VOM {last[4:]}.{last[2:4]}.19{last[:2]}', '', f"{'KONTO':35}{'STAND, HABEN MINUS':>20}", '-' * 55]
out += [f'{k} {CHART[k][1]:30.30} {dm(b[k]):>20}' for k in CHART if b[k] or k == '900']
res = sum(v for k, v in b.items() if '600' <= k < '900'); act = sum(v for k, v in b.items() if v > 0 and not '600' <= k < '900')
out += ['-' * 55, f"{'BILANZSUMME':35}{dm(act):>20}", f"{'GEWINN SEIT JANUAR':35}{dm(-res):>20}"]
out += [':READ HBUCH COBOL A1', (R / 'system/hauptbuch/hbuch.cobol').read_text().rstrip(), ':READ HBALT DATEN A1'] + [f'{k}{CHART[k][0]}{CHART[k][1]:30.30}{zoned(a[k], 15)}{prev}'.ljust(80) for k in CHART]
out += [':READ HBSUM DATEN A1'] + [f"{k}01{last}0000001{zoned(-b[k] if k < '320' else b[k], 15)}".ljust(80) for k in CHART if CHART[k][0] == 'N'] + [':READ HBTAG DATEN A1', last]
good = (Path(sys.argv[2]) / f'{last}.belege').read_text().splitlines(); d = last[4:]
card = lambda k, s, v, t: f'699001{k}{s}{v:015d}{t:30}BUHABULE'.ljust(80)
out += [':READ BELEGE FALSCH A1'] + good + [card('030', 'S', 1234500, 'VORFUEHRUNG'), card('710', 'H', 1235400, 'VORFUEHRUNG')] + [':READ BELEGE RICHTIG A1'] + good + [card('030', 'S', 1234500, 'VORFUEHRUNG'), card('710', 'H', 1234500, 'VORFUEHRUNG')]
out += [':READ VORBEL BERICHT A1', 'EIN BELEG DER BUCHHALTUNG, ZWEI KARTEN:', '', 'BELEG  KONTO                 SOLL           HABEN', f'699001 030 BANKEN      12.345,00', f'699001 710 SACHKOSTEN                  12.354,00']
out += [':READ BUCHEN EXEC A1', '&CONTROL OFF', 'GLOBAL TXTLIB COB360R', 'FILEDEF SYSOUT TERMINAL'] + [f'FILEDEF {n} DISK {f} A1 (RECFM F LRECL 80 BLOCK 80' for n, f in (('TAGK', 'HBTAG DATEN'), ('ALT', 'HBALT DATEN'), ('SUMMEN', 'HBSUM DATEN'), ('BELEGE', 'BELEGE &1'), ('NEU', 'HBNEU DATEN'))] + ['FILEDEF LISTE DISK HBLIST DATEN A1 (RECFM F LRECL 121 BLOCK 121', 'LOAD HBUCH (CLEAR NOMAP', 'START', '&EXIT 0']
print('\n'.join(out))
