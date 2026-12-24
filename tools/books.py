"""Shared access to the bank's books. Money is in pfennigs, credit positive."""
import csv, datetime as dt, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / 'sim/bank'
DM = 100
HOLIDAYS = set('''1973-01-01 1973-04-20 1973-04-23 1973-05-01 1973-05-31 1973-06-11 1973-06-21 1973-11-21
1973-12-25 1973-12-26
1974-01-01 1974-04-12 1974-04-15 1974-05-01 1974-05-23 1974-06-03 1974-06-13 1974-06-17 1974-11-20 1974-12-25 1974-12-26
1975-01-01 1975-03-28 1975-03-31 1975-05-01 1975-05-08 1975-05-19 1975-05-29 1975-06-17 1975-11-19 1975-12-25 1975-12-26
1976-01-01 1976-04-16 1976-04-19 1976-05-27 1976-06-07 1976-06-17 1976-11-17
1977-04-08 1977-04-11 1977-05-19 1977-05-30 1977-06-09 1977-06-17 1977-11-16 1977-12-26'''.split())   # Hesse; extend when a new year begins
ACC = ['account', 'bank', 'product', 'number', 'customer', 'office', 'opened', 'balance_pf', 'limit_pf', 'original_pf']
CUST = ['customer', 'bank', 'kind', 'name', 'born', 'street', 'town']
TXN = ['voucher', 'date', 'time', 'office', 'teller', 'kind', 'account', 'credit_pf', 'debit_pf', 'cash_pf', 'text']
PRODUCT = {'GP': 'Privatgirokonto', 'GB': 'Geschäftsgirokonto', 'SP': 'Sparkonto', 'TD': 'Festgeld',
           'PL': 'Privatdarlehen', 'BL': 'Geschäftsdarlehen', 'ML': 'Hypothek'}

def read(path):
    path = Path(path)
    if not path.exists(): return []
    with open(path, encoding='utf-8', newline='') as f: return list(csv.DictReader(f))

def append(path, head, rows):
    new = not Path(path).exists()
    with open(path, 'a', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, head, lineterminator='\n')
        if new: w.writeheader()
        w.writerows(rows)

def accounts():
    """All accounts ever, by key: the founding stock and those opened since."""
    return {a['account']: a for p in ('accounts.csv', 'new-accounts.csv') for a in read(BANK / p)}

def customers():
    return {c['customer']: c for p in ('customers.csv', 'new-customers.csv') for c in read(BANK / p)}

def closed(): return {c['account'] for c in read(BANK / 'closures.csv')}
def months(): return sorted((BANK / 'months').glob('*.csv'))
def last_closed_month(): return months()[-1].stem if months() else ''

def counter_txns(after=''):
    return [t for f in sorted((BANK / 'counter').glob('*.csv')) if f.stem > after for t in read(f)]

def balances():
    """Current balances: last month-end plus everything done at the counter since."""
    acc = accounts()
    bal = {k: int(a['balance_pf']) for k, a in acc.items()}
    if months(): bal.update({x['account']: int(x['closing_pf']) for x in read(months()[-1])})
    for t in counter_txns(last_closed_month()): bal[t['account']] += int(t['credit_pf']) - int(t['debit_pf'])
    return bal

def clock(): return json.loads((ROOT / 'sim/clock.json').read_text())
def set_date(d):
    c = clock(); c['date'] = str(d)
    (ROOT / 'sim/clock.json').write_text(json.dumps(c, indent=1) + '\n')

def business_day(d):
    if d.year > 1978 or d.year == 1978 and d.month > 1: raise SystemExit(f'No holidays known for {d.year}: extend HOLIDAYS in tools/books.py')
    return d.weekday() < 5 and str(d) not in HOLIDAYS
def next_business_day(d):
    d += dt.timedelta(1)
    while not business_day(d): d += dt.timedelta(1)
    return d

class Numbers:
    """Hands out account and customer numbers the way each former bank does."""
    def __init__(self, acc, cust):
        self.top = {}
        for a in acc.values():
            k, v = self._key(a['bank'], a['product'], a['office'], a['number'])
            self.top[k] = max(self.top.get(k, 0), v)
        self.cust = {}
        for c in cust: self.cust[c[0]] = max(self.cust.get(c[0], 0), int(c[1:]))
    @staticmethod
    def _key(bank, product, office, number=None):
        k = {'E': ('E', product), 'G': ('G',), 'R': ('R', office)}[bank]
        return k, int(number.split('/')[-1]) if number else None
    def account(self, bank, product, office):
        k, _ = self._key(bank, product, office)
        self.top[k] = v = self.top.get(k, 10000 if bank != 'R' else 0) + 1
        return f'{office[1:]}/{v:05d}' if bank == 'R' else str(v)
    def customer(self, bank):
        self.cust[bank] += 1
        return f'{bank}{self.cust[bank]:05d}'

def dm(pf):
    """German notation: 1.234,56"""
    s = f'{abs(pf) / 100:,.2f}'.replace(',', 'x').replace('.', ',').replace('x', '.')
    return ('-' if pf < 0 else '') + s
