#!/usr/bin/env python3
"""One day of the current accounts for the machine, and what must come out. Usage: data.py YYYY-MM-DD DIRECTORY
Writes stamm (master file, 120 characters), auftrag (orders, 80), soll (balance of every account afterwards) and plan (totals).
The orders are those of tools/movements.py. The rule of the evening run (papers/1974-10-21-current-accounts.md): per account first the money from outside,
then what must be paid, then everything else in the order of the vouchers; money from another customer of ours counts for the cover from the next day on."""
import collections, datetime as dt, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from books import *
from movements import month_items, settle
KINDS = 'EINZAHLUNG,GUTSCHRIFT,LOHN,RENTE,SCHECKEINREICHUNG,AUSLAND EINGANG,AUSZAHLUNG,UEBERWEISUNG,DAUERAUFTRAG,LASTSCHRIFT,EC-SCHECK,V-SCHECK,BARSCHECK,LOHN SAMMEL,FINANZAMT,KRANKENKASSE,RATE,AUSLAND ZAHLUNG,REISEZAHLUNG,RUECKSCHECK,ABSCHLUSS,GEBUEHR'.split(',')
def signed(v, n):
    s = f'{abs(v):0{n}d}'; return s if v >= 0 else s[:-1] + '}JKLMNOPQR'[int(s[-1])]
def ascii_(s): return s.upper().translate({ord('Ä'): 'AE', ord('Ö'): 'OE', ord('Ü'): 'UE', ord('ß'): 'SS', ord('ẞ'): 'SS'}).encode('ascii', 'replace').decode()
def evening(bal, lim, orders):
    """The rule above. orders: (voucher, kind, debit, credit, pf, must). Returns the unpaid ones."""
    now, back, late = dict(bal), [], []
    for i in orders:
        if not i[2]: now[i[3]] += i[4]
    for must in (True, False):
        for i in orders:
            if i[2] and i[5] == must:
                if not must and now[i[2]] - i[4] < -lim[i[2]]: back.append(i); continue
                now[i[2]] -= i[4]
                if i[3]: late.append(i)
    for i in late: now[i[3]] += i[4]
    return now, back
if __name__ == '__main__':
    day, out = dt.date.fromisoformat(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); month = f'{day:%Y-%m}'
    acc, cust, gone = accounts(), customers(), closed(); num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}
    prev = [m for m in months() if m.stem < month][-1]; base = {x['account']: int(x['closing_pf']) for x in read(prev)}; loans = collections.defaultdict(dict)
    for k, a in acc.items():
        if a['product'] in ('PL', 'BL', 'ML') and k in base and base[k] < 0: loans[a['customer']][k] = min(-base[k], round(int(a['original_pf']) * {'PL': 1 / 36, 'BL': 1 / 90, 'ML': 1 / 400}[a['product']] / 100) * 100)
    items, _ = month_items(month, base, acc, cust, gone, loans, clock()['seed'])
    bal = {k: v for k, v in base.items() if k in acc and acc[k]['product'] in ('GP', 'GB') and k not in gone and k in num}
    before = [i for i in items if i.day < day]; bal = {**bal, **{k: v for k, v in settle(before, bal, acc)[2].items() if k in bal}} if before else bal
    lim = {k: int(acc[k]['limit_pf'] or 0) for k in bal}
    orders = [(n, i.kind, i.debit, i.credit, i.pf, i.must) for n, i in enumerate((i for i in items if i.day == day and i.pf > 0), 1)]
    after, back = evening(bal, lim, orders); off = [o['office'] for o in read(BANK / 'offices.csv')]
    tag = day.year % 100 * 360 + (day.month - 1) * 30 + min(day.day, 30)
    rows = sorted(bal, key=num.get)
    with open(out / 'stamm', 'w') as f:
        for k in rows: a = acc[k]; f.write(f"{num[k]}{off.index(a['office']) + 1:02d}{a['product'][1]}O{ascii_(cust[a['customer']]['name'])[:30]:30}{signed(bal[k], 13)}{signed(lim[k], 11)}{tag - 1:05d}\n")
    with open(out / 'auftrag', 'w') as f:
        for n, kind, d, c, v, must in orders: f.write(f"{n:08d}{KINDS.index(kind) + 1:02d}{num.get(d, ''):8}{num.get(c, ''):8}{v:011d}{'J' if must else 'N'}\n")
    (out / 'soll').write_text(''.join(f'{num[k]}{signed(after[k], 13)}\n' for k in rows))
    (out / 'plan').write_text(f"day {day}\naccounts {len(rows)}\nold {dm(sum(bal.values()))}\norders {len(orders)} {dm(sum(o[4] for o in orders))}\nunpaid {len(back)} {dm(sum(o[4] for o in back))}\nnew {dm(sum(after.values()))}\n")
    print((out / 'plan').read_text())
