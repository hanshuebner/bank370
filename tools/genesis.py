#!/usr/bin/env python3
"""Create the merged bank as of 1 January 1973: customers, accounts, staff.

Deterministic: the same seed gives the same bank. Money is in pfennigs;
credit balances (we owe the customer) are positive, debit balances negative.
"""
import csv, json, random, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SEED = 19730102
R = random.Random(SEED)
DM = 100
BANKS = ('E', 'G', 'R')   # Ebeling & Cie., Gewerbebank, Rodenauer Bank
OFFICES = {
    'E': ['Marktplatz', 'Bahnhofstraße', 'Villenviertel'],
    'G': ['Handwerkerhof', 'Mühlenstraße', 'Neustadt', 'Nordring', 'Papierfabrik', 'Schlachthof'],
    'R': ['Rodenau', 'Kaltenborn', 'Wiesbach', 'Oberlinden', 'Tannroda', 'Eschenhain']}
COUNT = {  # product: accounts per former bank
    'GP': (9000, 14000, 11000),   # private current accounts
    'GB': (2300, 1900, 800),      # business current accounts
    'SP': (11000, 21000, 20000),  # savings
    'TD': (1100, 900, 600),       # term deposits
    'PL': (2000, 5000, 4000),     # personal loans
    'BL': (600, 380, 220),        # business loans
    'ML': (700, 800, 1000)}       # mortgages
SUR = '''Müller Schmidt Schneider Fischer Weber Meyer Wagner Becker Schulz Hoffmann Schäfer Koch Bauer Richter
Klein Wolf Schröder Neumann Schwarz Zimmermann Braun Krüger Hofmann Hartmann Lange Schmitt Werner Krause Meier Lehmann
Schmid Schulze Maier Köhler Herrmann König Walter Mayer Huber Kaiser Fuchs Peters Lang Scholz Möller Weiß Jung Hahn
Schubert Vogel Friedrich Keller Günther Frank Berger Winkler Roth Beck Lorenz Baumann Franke Albrecht Schuster Simon
Ludwig Böhm Winter Kraus Martin Schumacher Krämer Vogt Stein Jäger Otto Sommer Groß Seidel Heinrich Brandt Haas Schreiber
Graf Schulte Dietrich Ziegler Kuhn Kühn Pohl Engel Horn Busch Bergmann Thomas Voigt Sauer Arnold Wolff Pfeiffer Heinemann
Knoche Schomberg Viehmeier Dingel Rehbein Zinn Umbach Ledderhose Siebert Hupfeld Wicke Bachmann Emde Göbel Trott Kepper'''.split()
MALE = '''Hans Karl Heinz Werner Günter Horst Helmut Wilhelm Walter Friedrich Georg Heinrich Otto Kurt Gerhard Klaus Peter
Jürgen Wolfgang Dieter Manfred Rolf Bernd Ernst Hermann Paul Josef Franz Alfred Willi Erich Rudolf Uwe Michael Thomas Reinhard'''.split()
FEMALE = '''Ursula Ingrid Helga Renate Gisela Elisabeth Maria Anna Gerda Erika Hildegard Ilse Christa Karin Monika Brigitte
Martha Frieda Emma Irmgard Edith Ruth Elfriede Margarete Lieselotte Waltraud Petra Sabine Gudrun Hannelore Marianne Käthe'''.split()
STREETS = '''Hauptstraße Bahnhofstraße Mühlenstraße Gartenstraße Schulstraße Kirchgasse Lindenweg Bergstraße Ringstraße
Goethestraße Schillerstraße Am-Hang Wiesenweg Kasseler-Straße Birkenweg Fabrikstraße Feldstraße Marktgasse Brunnenweg
Friedhofstraße Mozartstraße Waldstraße Tulpenweg Obertor Untergasse Steinweg Eichendorffstraße Nordring'''.split()
TOWNS = {'E': ['Ebersbrück'] * 9 + ['Lauterhagen'], 'G': ['Ebersbrück'] * 7 + ['Lauterhagen', 'Steinhausen', 'Dörnfeld'],
         'R': ['Rodenau', 'Rodenau', 'Kaltenborn', 'Wiesbach', 'Oberlinden', 'Tannroda', 'Eschenhain', 'Dörnfeld']}
TRADES = '''Bäckerei Metzgerei Tischlerei Autohaus Baugeschäft Gasthof Elektro Malerbetrieb Druckerei Spedition Textilhaus
Drogerie Landhandel Schlosserei Maschinenbau Holzwerk Sanitär Dachdeckerei Gärtnerei Schuhhaus'''.split()

def scaled(raw, total):
    """Whole pfennigs in proportion to raw, adding up exactly to total."""
    f = total / sum(raw)
    out = [max(1, round(x * f)) for x in raw]
    out[out.index(max(out))] += total - sum(out)
    return out

def date(y0, y1):
    return f'{R.randint(y0, y1)}-{R.randint(1, 12):02d}-{R.randint(1, 28):02d}'

def person(home):
    female = R.random() < .48
    return dict(name=f"{R.choice(SUR)}, {R.choice(FEMALE if female else MALE)}", born=date(1888, 1964),
                street=f'{R.choice(STREETS)} {R.randint(1, 140)}'.replace('-', ' '), town=R.choice(TOWNS[home]))

def firm(home):
    s = R.choice(SUR)
    n = R.choice([f'{R.choice(TRADES)} {s}', f'{R.choice(TRADES)} {R.choice(MALE)} {s}', f'{s} & Sohn, {R.choice(TRADES)}', f'{s} {R.choice(TRADES)} GmbH'])
    return dict(name=n, born='', street=f'{R.choice(STREETS)} {R.randint(1, 140)}'.replace('-', ' '), town=R.choice(TOWNS[home]))

def variant(p):
    """The same customer as another bank's clerk wrote it down."""
    q = dict(p)
    if R.random() < .35:
        for a, b in ('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue'), ('ß', 'ss'):
            q['name'] = q['name'].replace(a, b)
    if R.random() < .5: q['street'] = q['street'].replace('straße', 'str.')
    if R.random() < .12: q['street'] = f'{R.choice(STREETS)} {R.randint(1, 140)}'.replace('-', ' ')
    if R.random() < .10 and q['born']: q['born'] = ''
    return q

def population(need, overlap, make, prefix):
    """Fill each bank's customer list; some customers belong to several banks."""
    lists, truth, serial = {b: [] for b in BANKS}, [], 0
    left = dict(zip(BANKS, need))
    def add(banks):
        nonlocal serial
        serial += 1
        p = make(banks[0])
        for i, b in enumerate(banks):
            lists[b].append((f'{prefix}{serial:06d}', p if i == 0 else variant(p)))
            left[b] -= 1
        truth.append((f'{prefix}{serial:06d}', len(banks)))
    for banks, n in overlap:
        for _ in range(n): add(banks)
    for b in BANKS:
        for _ in range(left[b]): add(b)
        R.shuffle(lists[b])
    return lists, truth

def write(path, head, rows):
    with open(ROOT / path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(head); w.writerows(rows)

def main():
    # half of the private current-account customers also have a passbook
    need = [g + s - g // 2 for g, s in zip(COUNT['GP'], COUNT['SP'])]
    priv, t1 = population(need, [('EG', 3000), ('GR', 2200), ('ER', 600), ('EGR', 100)], person, 'P')
    firms, t2 = population(COUNT['GB'], [('EG', 280), ('GR', 90), ('ER', 30)], firm, 'F')
    customers, truth, accounts = [], [], []
    for bi, b in enumerate(BANKS):
        ids = {}
        for kind, lst in (('P', priv[b]), ('F', firms[b])):
            ids[kind] = []
            for true_id, p in lst:
                cid = f'{b}{len(ids["P"]) + (len(ids["F"]) if "F" in ids else 0) + 1:05d}'
                ids[kind].append(cid)
                customers.append((cid, b, kind, p['name'], p['born'], p['street'], p['town']))
                truth.append((cid, true_id))
        P, F = ids['P'], ids['F']
        g = COUNT['GP'][bi]
        td = COUNT['TD'][bi]
        owners = {'GP': P[:g], 'GB': F, 'SP': P[g - g // 2:], 'PL': R.sample(P[:g], COUNT['PL'][bi]),
                  'ML': R.sample(P[:g], COUNT['ML'][bi]), 'BL': R.sample(F, COUNT['BL'][bi]),
                  'TD': R.sample(P, td - td // 2) + R.sample(F, td // 2)}
        home = {c: R.randint(1, len(OFFICES[b])) for c in P + F}
        running, serials = 10000, {}
        for prod in COUNT:
            assert len(owners[prod]) == COUNT[prod][bi], (b, prod)
            for i, c in enumerate(owners[prod], 1):
                off = home[c]
                running += 1
                serials[off] = serials.get(off, 0) + 1
                number = {'E': str(10000 + i), 'G': str(running), 'R': f'{off}/{serials[off]:05d}'}[b]
                accounts.append([f'{b}-{prod}-{number}', b, prod, number, c, f'{b}{off}',
                                 date(1966, 1972) if prod in ('GP', 'PL', 'TD') else date(1950, 1972), 0, 0, 0])
    by = {p: [a for a in accounts if a[2] == p] for p in COUNT}
    ln = R.lognormvariate
    def fill(rows, total, sigma, sign=1):
        for a, v in zip(rows, scaled([ln(0, sigma) for _ in rows], total)): a[7] = sign * v
    for prod, share, minus, plus, sigma in (('GP', .10, 2_000_000, 42_500_000, 1.0), ('GB', .30, 44_000_000, 67_500_000, 1.3)):
        rows = by[prod][:]; R.shuffle(rows); k = round(len(rows) * share)
        fill(rows[:k], minus * DM, sigma * .7, -1); fill(rows[k:], plus * DM, sigma)
        for a in rows:
            base = R.choice([0, 500, 1000, 2000]) if prod == 'GP' else R.choice([0, 5000, 10000, 30000])
            need_l = -(-max(0, -a[7]) // (500 * DM)) * 500 * DM
            a[8] = max(base * DM, need_l)
    fill(by['SP'], 234_000_000 * DM, 1.3)
    fill(by['TD'], 130_000_000 * DM, .9)
    for prod, total, sigma in (('PL', 44_000_000, .6), ('BL', 200_000_000, 1.1), ('ML', 95_000_000, .5)):
        fill(by[prod], total * DM, sigma, -1)
        for a in by[prod]: a[9] = round(-a[7] * R.uniform(1.05, 2.2) / 10000) * 10000 or 10000
        for a in by[prod]: a[9] = max(a[9], -a[7])
    # Nobody under 21 had a loan, an overdraft or a term deposit. A separate random
    # source keeps every other generated figure unchanged.
    grown = {a[4] for a in accounts if a[2] in ('PL', 'ML', 'TD') or a[2] == 'GP' and (a[8] or a[7] < 0)}
    who = dict(truth)
    grown_people = {who[c] for c in grown}
    for i, c in enumerate(customers):
        if c[4] > '1951-12-31' and who[c[0]] in grown_people:
            q = random.Random(f'{SEED}/{who[c[0]]}')
            customers[i] = c[:4] + (f'{q.randint(1912, 1950)}-{q.randint(1, 12):02d}-{q.randint(1, 28):02d}',) + c[5:]
    write('sim/bank/customers.csv', ['customer', 'bank', 'kind', 'name', 'born', 'street', 'town'], customers)
    write('sim/bank/accounts.csv', ['account', 'bank', 'product', 'number', 'customer', 'office', 'opened', 'balance_pf', 'limit_pf', 'original_pf'], accounts)
    write('sim/world/true_identity.csv', ['customer', 'true_identity'], truth)
    write('sim/bank/offices.csv', ['office', 'bank', 'name'], [(f'{b}{i}', b, n) for b in BANKS for i, n in enumerate(OFFICES[b], 1)])
    staff()
    if not (ROOT / 'sim/clock.json').exists():
        (ROOT / 'sim/clock.json').write_text(json.dumps({'date': '1973-01-01', 'seed': SEED}, indent=1) + '\n')

def staff():
    plan = [('Management', 'Secretary', (0, 0, 0, 2), 1900), ('Retail', 'Teller', (18, 25, 22), 1650), ('Retail', 'Adviser', (9, 11, 10), 1950),
            ('Retail', 'Office manager', (3, 6, 6), 2700), ('Lending', 'Loan officer', (10, 7, 5), 2600), ('Lending', 'Loan clerk', (6, 4, 4), 1750),
            ('Operations', 'Bookkeeper', (13, 14, 13), 1550), ('Operations', 'Payments clerk', (9, 7, 6), 1500),
            ('Operations', 'Savings ledger clerk', (4, 5, 5), 1550), ('Operations', 'Supervisor or senior clerk', (4, 2, 3), 2300),
            ('Operations', 'Acting head', (0, 1, 0), 3600), ('Accounting', 'Accountant', (4, 3, 3), 2000), ('Internal Audit', 'Auditor', (2, 1, 1), 2700),
            ('Personnel and Buildings', 'Clerk or caretaker', (4, 3, 3), 1550)]
    named = {('Retail', 'Office manager', 'G'): ['Brenneke, Walter'], ('Lending', 'Loan officer', 'E'): ['Prior, Eugen'],
             ('Operations', 'Acting head', 'G'): ['Hassel, Dorothea'], ('Operations', 'Supervisor or senior clerk', 'E'): ['Kessler, Rudolf'],
             ('Operations', 'Supervisor or senior clerk', 'R'): ['Thole, Irmgard'], ('Operations', 'Payments clerk', 'E'): ['Rahn, Günter'],
             ('Accounting', 'Accountant', 'E'): ['Lohse, Karin'], ('Internal Audit', 'Auditor', 'G'): ['Amsel, Ruth'],
             ('Personnel and Buildings', 'Clerk or caretaker', 'R'): ['Dellinger, Franz']}
    rows = [[1, 'The Director', 'new', 'Management', 'Chairman of the Management Board', 7500, 1922],
            [2, 'Voss, Dr. Leonhard', 'E', 'Management', 'Management Board, finance', 6500, 1914]]
    for dept, role, counts, pay in plan:
        for b, n in zip(('E', 'G', 'R', 'new'), counts):
            names = named.get((dept, role, b), [])
            for i in range(n):
                nm = names[i] if i < len(names) else person('E')['name']
                pay_i = pay * R.uniform(.88, 1.12) if i >= len(names) else max(pay, 3300)
                rows.append([len(rows) + 1, nm, b, dept, role, pay_i, R.randint(1911, 1953)])
    # total cost to the bank 7.0 million DM a year: 12 salaries plus 18% on top
    f = 7_000_000 / (12 * 1.18) / sum(r[5] for r in rows)
    for r in rows: r[5] = round(r[5] * f / 10) * 10
    assert len(rows) == 260, len(rows)
    seen = {}
    for r in rows:   # retail staff are spread over the offices of their former bank
        k = (r[2], r[4]); i = seen[k] = seen.get(k, 0) + 1
        r.append(f'{r[2]}{(i - 1) % len(OFFICES[r[2]]) + 1}' if r[3] == 'Retail' else 'E1')
    write('sim/people/staff.csv', ['no', 'name', 'from_bank', 'department', 'role', 'monthly_salary_dm', 'born', 'office'], rows)

if __name__ == '__main__':
    if list((ROOT / 'sim/bank').glob('new-*.csv')) and '--rebuild' not in sys.argv: sys.exit('the bank already exists; --rebuild recreates the founding files')
    main()
