#!/usr/bin/env python3
"""Accounting's side of the general ledger, from the paper books. Usage: vouchers.py opening|vouchers|expected YYYY-MM > CARDS
opening   the ledger accounts at the end of that month, one card each (first day on the machine)
vouchers  Accounting's vouchers for the whole month, two sides each. What the customers' accounts moved comes from the books, not from the machine: if a run
          left something out, clearing account 900 is not zero
expected  what every ledger account must show at the end of the month
evenings YYYY-MM GDIR PDIR DIR   the same evening by evening from the plans of evenings.py and parallel.py: DIR/YYMMDD.belege and DIR/plan (day, week, current accounts, savings)
Debit is plus, credit is minus. The split of cash is invented: 9 million DM in the tills, 45 million at the Bundesbank, the rest at other banks."""
import collections, sys, calendar
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from books import *
from movements import LIVE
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
def closing(month, a, D):
    """The first evening of a year: the result accounts of the old year go to account 510. Changes D so that only the new year's business is left."""
    if month[5:] != '01': return []
    old = {k: a[k] for k in CHART if '600' <= k < '900' and a[k]}; s = sum(old.values())
    for k, x in old.items(): D[k] += x
    D['510'] -= s; return [(k, -x) for k, x in old.items()] + [('510', s)]
def zoned(v, n):
    s = f'{abs(v):0{n}d}'; assert len(s) == n; return s[:-1] + ('}JKLMNOPQR' if v < 0 else '{ABCDEFGHI')[int(s[-1])]
def last(month): return month[2:4] + month[5:] + f'{calendar.monthrange(int(month[:4]), int(month[5:]))[1]:02d}'
def before(month): y, m = int(month[:4]), int(month[5:]); return f'{y - (m == 1)}-{(m - 2) % 12 + 1:02d}'
def opening(month): return [f'{k}{a}{n:30.30}{zoned(ledger_[k], 15)}{last(month)}'.ljust(80) for ledger_ in [ledger(month)] for k, (a, n) in CHART.items()]
def expected(month): return [f'{k} {ledger_[k]}' for ledger_ in [ledger(month)] for k in CHART]
def vouchers(month):
    a, b = ledger(before(month)), ledger(month); d = {k: b[k] - a[k] for k in CHART}; out = []; m = month[2:4] + month[5:]
    def v(text, *sides):
        n = len({c[:6] for c in out}) + 1; sides = [(k, x) for k, x in sides if x]; assert not sum(x for _, x in sides), text
        for k, x in sides: out.append(f"{m[1:]}{n:03d}{k}{'S' if x > 0 else 'H'}{abs(x):015d}{text:30.30}BUHABULE".ljust(80))
    end = closing(month, a, d); end and v('ABSCHLUSS DES VORJAHRES', *end)
    n = sum(d[k] for k, (art, _) in CHART.items() if art == 'N')              # what the three ledgers moved together
    v('KUNDENGELDER UND KREDITE', ('900', n), ('030', -n)); v('NEUE DARLEHEN', ('345', d['345']), ('030', -d['345']))
    for k in ('040', '210', '220', '230', '400', '500', '510', '520', '530', '600', '700', '710', '720', '730'): v(CHART[k][1], (k, d[k]), ('030', -d[k]))
    return out
def evenings(month, g, p, out):
    import csv, datetime as dt, re
    pf = lambda x: int(x.replace('.', '').replace(',', '')); G = {}; S = {r['date']: int(r['machine_pf']) for r in csv.DictReader(open(Path(p) / 'plan.csv'))}; week = {}; out = Path(out); out.mkdir(exist_ok=True)
    for f in sorted(Path(g).glob('w*/plan'), key=lambda f: int(f.parent.name[1:])):
        for l in open(f):
            w = l.split()
            if w[0] in ('evening', 'closing'): G[w[2] if w[0] == 'evening' else w[1]] = pf(w[w.index('new') + 1])
    days = sorted(G); assert days == sorted(S), 'the plans have different days'
    for d in days: week[d] = max(x for x in days if dt.date.fromisoformat(x).isocalendar()[:2] == dt.date.fromisoformat(d).isocalendar()[:2]) if d not in LIVE else d      # a day played at the counters hands over its own totals
    a, b = ledger(before(month)), ledger(month)
    interest = -b['200'] - S[days[-1]] if month[5:] == '12' else 0; S[days[-1]] += interest      # the year's interest is credited after the last evening; the savings hand over their totals once more (HAUPT.S<day>J)
    D = {k: b[k] - a[k] for k in CHART}; short = lambda d: d[2:].replace('-', '')
    end = closing(month, a, D)
    have = a['100'] + a['200'] + a['310']; pay = [d for d in days if d[8:] <= '15'][-1]; plan = []; loans = sum(D[k] for k in ('320', '330', '340'))
    for d in days:
        rows = []; now = -(G[d] + S[d]); n = now - have + (loans if d == days[-1] else 0); have = now; no = 0
        def v(text, *sides):
            nonlocal no; no += 1
            for k, x in sides:
                if x: rows.append(f"{d[8:]}{no:04d}{k}{'S' if x > 0 else 'H'}{abs(x):015d}{text:30.30}BUHABULE".ljust(80))
        credited = -interest if d == days[-1] else 0; v('KUNDENGELDER UND KREDITE', ('900', n - credited), ('030', credited - n)); v('ZINSGUTSCHRIFT SPAREINLAGEN', ('900', credited), ('030', -credited))
        if d == days[0] and end: v('ABSCHLUSS DES VORJAHRES', *end)
        if d == pay: v(CHART['700'][1], ('700', D['700']), ('030', -D['700']))
        if d == days[-1]:
            v('NEUE DARLEHEN', ('345', D['345']), ('030', -D['345']))
            for k in ('040', '210', '220', '230', '400', '500', '510', '520', '530', '600', '710', '720', '730'): v(CHART[k][1], (k, D[k]), ('030', -D[k]))
        (out / f'{short(d)}.belege').write_text('\n'.join(rows) + '\n'); plan.append(f'{short(d)} {short(week[d])} {G[d]} {S[d]}')
    assert have == b['100'] + b['200'] + b['310'], 'the last evening is not the end of the month in the books'
    if interest: plan[-1] = plan[-1].replace(f'{short(days[-1])} {short(week[days[-1]])}', f'{short(days[-1])} {short(days[-1])}J')
    (out / 'plan').write_text('\n'.join(plan) + '\n'); return [f'{len(days)} evenings']
if __name__ == '__main__': print('\n'.join(globals()[sys.argv[1]](*sys.argv[2:])))
