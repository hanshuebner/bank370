# The general ledger under OS/360

Plan: `papers/1976-07-09-general-ledger.md` (decision 77). In charge from 3 January 1977 if November and December agree with the paper.

| Program | What it does | State |
|---|---|---|
| `hsumme` | After the evening: totals of current accounts, loans and savings by ledger account and branch, as cards on `HAUPT.SUMMEN` | Runs; 31 August 1976 equal to the books |
| `hbuch` | Posts these totals and the vouchers of Accounting, refuses a voucher without its other side, prints the balance sheet | September, October |

Ledger accounts so far: 100 current accounts with money, 200 savings, 310 overdrafts, 320 personal loans, 330 mortgages, 340 business loans, **345 loans granted, not yet on the machine** (new loans of a month come with the next month's run: 9,059,303.00 DM on 31 August).

Jobs: `jobs.py hueb` compiles, `jobs.py hsum YYMMDD` runs. The savings come from the counters' tape of the morning, on drive 581.
