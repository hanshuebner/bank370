# Report for June 1977

**From:** Chief engineer  **To:** The director  **Date:** 1 July 1977

**June and the quarterly closing are right on every account. The savings programs have passed their trial under OS/360. An error in the yearly interest program was found and corrected before it could affect anybody.**

## On the machine

| | Savings | Current accounts | Loans |
|---|---:|---:|---:|
| Evenings | 20 | 20 | one run |
| Cards, orders or instalments, the counters' postings included | 43,612 | 655,417 | 20,758 |
| Accounts compared at the end | 57,160 | 46,110 | 20,758 |
| Different | none | none | none |

- **Quarterly closing:** credit interest 198,745.24 DM, debit interest 986,241.12 DM, charges 568,714.80 DM.
- **General ledger:** 20 evenings and 25 accounts equal the books.
- **Restore test:** current accounts from the tape of 30 June, 46,110 accounts, none different.
- Movements for the counter: 38,770 private and 5,477 business accounts, none different.
- Loans: 6.96 million DM instalments, 471 new, 312.9 million DM at the end.
- Not paid: 5,165 items for lack of cover, 1,172 on blocked accounts, 193 with a blocked receiver, 15 stopped checks. 1,081 paid after a decision, 348 checks returned.

## Savings under OS/360

Trial passed: details in [the paper of 1 July](1977-07-01-savings-trial.md). In July and August both systems post every evening. OS/360 takes charge on 3 October if both months are equal.

The error: from January 1978 a few customers could have been charged for an early withdrawal by mistake. Nobody is affected.

## Not done

- **New places for the files on the packs** did not happen, for the second time. It was not needed: the check before the closing found enough room on all packs, the tightest is WORK02 with 304 of 404 cylinders used at the end. The check runs every month and stops the run in time. I take the job off the list until a pack has fewer than 30 cylinders more than an evening needs (today the smallest reserve is 50, on BANK03).
- **Why OS/360 sometimes stands still** is still not known. It did not happen in June.

## Money

| | 31 May | 30 June |
|---|---:|---:|
| Current accounts (million DM) | 170.8 | 171.2 |
| Savings (million DM) | 332.5 | 333.3 |
| Term deposits (million DM) | 141.1 | 142.0 |
| Total assets (million DM) | 791.5 | 794.3 |
| Result of the year before loan losses and tax (million DM) | 3.0 | 3.7 |

## Next: July

Savings side by side under CMS and OS/360. One day played at the terminals in July or August. Next demonstration for the Management Board by 1 September.
