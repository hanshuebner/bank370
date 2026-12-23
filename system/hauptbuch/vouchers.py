#!/usr/bin/env python3
"""Accounting's side of the general ledger, from the paper books. Usage: vouchers.py opening|vouchers|expected YYYY-MM > CARDS
opening   the ledger accounts at the end of that month, one card each (first day on the machine)
vouchers  Accounting's vouchers for the whole month, two sides each. What the customers' accounts moved comes from the books, not from the machine: if a run
          left something out, clearing account 900 is not zero
expected  what every ledger account must show at the end of the month
Debit is plus, credit is minus. The split of cash is invented: 9 million DM in the tills, 45 million at the Bundesbank, the rest at other banks."""
import collections, sys, calendar
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from books import *
CHART = {'010': ('H', 'KASSENBESTAND'), '020': ('H', 'GUTHABEN BEI DER LZB'), '030': ('H', 'GUTHABEN BEI BANKEN'), '040': ('H', 'WERTPAPIERE'), '100': ('N', 'GIROKONTEN, GUTHABEN'), '200': ('N', 'SPAREINLAGEN'),
  '210': ('H', 'TERMINEINLAGEN'), '220': ('H', 'VERBINDLICHKEITEN BEI BANKEN'), '230': ('H', 'SONSTIGE VERBINDLICHKEITEN'), '310': ('N', 'UEBERZIEHUNGEN'), '320': ('N', 'PRIVATDARLEHEN'), '330': ('N', 'HYPOTHEKEN'),
  '340': ('N', 'GESCHAEFTSDARLEHEN'), '345': ('H', 'DARLEHEN, NOCH NICHT IM BESTAND'), '400': ('H', 'GRUNDSTUECKE, ANLAGEN, SONSTIGE'), '500': ('H', 'GRUNDKAPITAL UND RUECKLAGEN'), '510': ('H', 'ERGEBNIS DER VORJAHRE'),
  '520': ('H', 'RUECKSTELLUNG KREDITAUSFAELLE'), '530': ('H', 'RUECKSTELLUNG STEUERN'), '600': ('H', 'ERTRAEGE, NETTO'), '700': ('H', 'PERSONALKOSTEN'), '710': ('H', 'SACHKOSTEN'), '720': ('H', 'KOSTEN DER UMSTELLUNG'), '730': ('H', 'BESONDERE BUCHUNGEN'), '900': ('V', 'VERRECHNUNG NEBENBUECHER')}
ITEMS = {'040': 'Securities', '210': 'Term deposits', '220': 'Due to banks', '230': 'Other liabilities', '400': 'Premises and other', '500': 'Share capital and reserves', '510': 'Result of the last year', '520': 'Provision for loan losses', '530': 'Provision for tax'}
def ledger(month):
    acc = accounts(); t = collections.Counter(); shut = {c['account'] for c in read(BANK / 'closures.csv') if c['month'] <= month}
    for x in read(BANK / f'months/{month}.csv'):
        a = acc[x['account']]; v = int(x['closing_pf']); p = a['product']
        if p in ('GP', 'GB'): t['100' if v >= 0 else '310'] -= v
        elif p == 'SP': t['200'] -= v
        elif p in ('PL', 'BL', 'ML'): t['345' if a['opened'][:7] == month else {'PL': '320', 'ML': '330', 'BL': '340'}[p]] -= v      # a month's new loans come to the machine with the next run
    b = {r['item']: int(r['amount_pf']) * (1 if r['side'] == 'A' else -1) for r in read(ROOT / f'sim/finance/balance-{month}.csv')}
    for k, item in ITEMS.items(): t[k] = b.get(item, 0)
    for r in read(ROOT / 'sim/finance/result.csv'):
        if month[:4] + '-01' <= r['month'] <= month:
            t['600'] -= int(r['income_pf'])
            for k, c in (('700', 'staff_pf'), ('710', 'other_pf'), ('720', 'project_pf')): t[k] += int(r[c])
    t['730'] = -sum(int(e['amount_pf']) for e in read(ROOT / 'sim/finance/entries.csv') if month[:4] + '-01' <= e['month'] <= month and e['item'] == 'Result')
    t['010'], t['020'] = 9 * 10**8, 45 * 10**8; t['900'] = 0
    t['030'] = -sum(t.values()); assert t['010'] + t['020'] + t['030'] == b['Cash, Bundesbank and other banks'], 'not the balance sheet of the books'
    return t
def zoned(v, n):
    s = f'{abs(v):0{n}d}'; assert len(s) == n; return s[:-1] + ('}JKLMNOPQR' if v < 0 else '{ABCDEFGHI')[int(s[-1])]
def last(month): return month[2:4] + month[5:] + f'{calendar.monthrange(int(month[:4]), int(month[5:]))[1]:02d}'
def before(month): y, m = int(month[:4]), int(month[5:]); return f'{y - (m == 1)}-{(m - 2) % 12 + 1:02d}'
def opening(month): return [f'{k}{a}{n:30.30}{zoned(ledger_[k], 15)}{last(month)}'.ljust(80) for ledger_ in [ledger(month)] for k, (a, n) in CHART.items()]
def expected(month): return [f'{k} {ledger_[k]}' for ledger_ in [ledger(month)] for k in CHART]
def vouchers(month):
    assert month[5:] != '01', 'the first month of a year needs the closing of the result accounts first'
    a, b = ledger(before(month)), ledger(month); d = {k: b[k] - a[k] for k in CHART}; out = []; m = month[2:4] + month[5:]
    def v(text, *sides):
        n = len({c[:6] for c in out}) + 1; sides = [(k, x) for k, x in sides if x]; assert not sum(x for _, x in sides), text
        for k, x in sides: out.append(f"{m[1:]}{n:03d}{k}{'S' if x > 0 else 'H'}{abs(x):015d}{text:30.30}BUHABULE".ljust(80))
    n = sum(d[k] for k, (art, _) in CHART.items() if art == 'N')              # what the three ledgers moved together
    v('KUNDENGELDER UND KREDITE', ('900', n), ('030', -n)); v('NEUE DARLEHEN', ('345', d['345']), ('030', -d['345']))
    for k in ('040', '210', '220', '230', '400', '500', '510', '520', '530', '600', '700', '710', '720', '730'): v(CHART[k][1], (k, d[k]), ('030', -d[k]))
    return out
if __name__ == '__main__': print('\n'.join(globals()[sys.argv[1]](sys.argv[2])))
