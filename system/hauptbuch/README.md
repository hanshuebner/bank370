# The general ledger under OS/360

Plan: `papers/1976-07-09-general-ledger.md` (decision 77). In charge from 3 January 1977 if November and December agree with the paper.

| Program | What it does | State |
|---|---|---|
| `hsumme` | After the evening: totals of current accounts, loans and savings by ledger account and branch, as cards on `HAUPT.SUMMEN` | Runs; 31 August 1976 equal to the books |
| `hbuch` | Posts these totals and the vouchers of Accounting, refuses a voucher without its other side, prints the balance sheet | Runs; 30 September 1976 equal to the books in all 25 accounts, eight wrong vouchers refused |

Ledger accounts so far: 100 current accounts with money, 200 savings, 310 overdrafts, 320 personal loans, 330 mortgages, 340 business loans, **345 loans granted, not yet on the machine** (new loans of a month come with the next month's run: 9,059,303.00 DM on 31 August).

Jobs: `jobs.py hueb` compiles, `jobs.py hsum YYMMDD` runs. The savings come from the counters' tape of the morning, on drive 581.

The ledger of a day is `HAUPT.B<YYMMDD>` on BANK04 and is never written twice. Accounting's side comes from `vouchers.py` (opening, vouchers of a month, expected), from the books and not from the machine: then clearing account 900 shows whatever a run has left out. First day: `jobs.py hlad`; then `jobs.py hbuch DAY OLD FILE`, with a last word `copy` for a trial that keeps nothing. `compare.py LISTING YYYY-MM` compares every ledger account with the books.

Not yet done: result accounts at the change of the year (`vouchers.py` stops in January), one evening instead of a month at a time.
