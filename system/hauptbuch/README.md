# The general ledger under OS/360

Plan: `papers/1976-07-09-general-ledger.md` (decision 77). In charge since 3 January 1977 (decision 82).

| Program | What it does | State |
|---|---|---|
| `hsumme` | After the evening: totals of current accounts, loans and savings by ledger account and branch, as cards on `HAUPT.SUMMEN` | Runs; 31 August 1976 equal to the books |
| `hbuch` | Posts these totals and the vouchers of Accounting, refuses a voucher without its other side, prints the balance sheet | Runs; 30 September 1976 equal to the books in all 25 accounts, eight wrong vouchers refused |

Ledger accounts so far: 100 current accounts with money, 200 savings, 310 overdrafts, 320 personal loans, 330 mortgages, 340 business loans, **345 loans granted, not yet on the machine** (new loans of a month come with the next month's run: 9,059,303.00 DM on 31 August).

Jobs: `jobs.py hueb` compiles, `jobs.py hsum YYMMDD` runs. The savings come from the counters' tape of the morning, on drive 581.

The ledger of a day is `HAUPT.B<YYMMDD>` on BANK04 and is never written twice. Accounting's side comes from `vouchers.py` (opening, vouchers of a month, expected), from the books and not from the machine: then clearing account 900 shows whatever a run has left out. First day: `jobs.py hlad`; then `jobs.py hbuch DAY OLD FILE`, with a last word `copy` for a trial that keeps nothing. `compare.py LISTING YYYY-MM` compares every ledger account with the books.

## Every evening (from November 1976)

- Current accounts: last step `HAUPT` of the evening job writes `HAUPT.G<YYMMDD>`.
- Savings: `hspar` after `taglauf` in `savings/parallel.sh`; at the end of a week `hauptaus` punches the cards as a job for user MVS. The file waits on hold in class S until the evenings are over; `mvsup.sh` clears only class A, and `evenings.sh` gives it class A when it is its turn (the reader of OS/360 takes no other).
- Loans: `hdarl` after the month's run.
- `evenings.sh before|after YYYY-MM` (called by `system/after-evenings.sh`) posts all evenings and compares: every evening current accounts, savings and clearing account, at the end every ledger account. `system/work/ledger.day` is the last day posted. `ONEDAY=1` takes the month as one day (October 1976).

- December: first `savings/yearend.sh` with the guest up, then `hspar` once more and `hauptaus` with `hkopf 761231 761231J`, then `evenings.sh after`: the last evening takes the savings with the year's interest.

The first evening of a year closes the result accounts of the old one to account 510 (`closing` in `vouchers.py`; run for the first time on 3 January 1977, 25 accounts equal the books).
