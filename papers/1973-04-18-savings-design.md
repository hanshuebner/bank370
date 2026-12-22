# Savings system: first design

**From:** Renate Falk and the chief engineer  **Date:** 18 April 1973  **Status:** draft for Hassel,
Brenneke and Amsel. No program has been written yet.

**The system takes over 52,200 savings accounts with 236.2 million DM. The passbook stays as it is.**

## Files

| File | One record per | Records | Where |
|---|---|---:|---|
| Savings accounts | Account: number, customer, branch, notice period, balance, interest so far, status | 52,200 | Disk |
| Customers | Customer | about 73,000 | Disk |
| Postings | Deposit, withdrawal or interest | about 130,000 a quarter | Disk, then tape |
| Old and new numbers | Account | all | Disk |

## Runs

| Run | When | Result |
|---|---|---|
| Check | Every evening | Rejects wrong check digits, unknown or closed accounts, overdrawn balances |
| Posting | Every evening | New balances; postings list by branch |
| Control | After posting | Old balance plus deposits less withdrawals equals new balance, to the pfennig |
| Balance list | Every morning, by branch | What the teller needs while nothing is online |
| Interest | 31 December | Interest for every account, and a list for the passbooks |

About 2,000 cards a day must be punched. Two keypunch operators can do that.

## Rules to be confirmed before programming

- How days are counted for interest, and from which day a deposit earns it.
- How much may be withdrawn without notice, and what early withdrawal costs.
- Bonus savings and employee savings plans. Our books do not mark these accounts yet.
- The three former banks may do each of these differently. Thole collects the rules by 31 May.

## Dates

Programs are tested from August on rented machine time. The system runs beside the paper cards
from May 1974 and takes over in October 1974.
